import tempfile
import unittest
from pathlib import Path
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app import create_app
from faultlab.model import Experiment, example
from faultlab.runner import run_topology
from faultlab.topology import Network
from faultlab.store import Repository, RevisionConflict

class TopologyTests(unittest.TestCase):
    def setUp(self):
        self.config=example()

    def test_partition_and_recovery(self):
        result=run_topology(self.config)
        self.assertEqual(result['summary']['incidents'][0]['start'],10)
        self.assertEqual(result['summary']['incidents'][0]['end'],19)
        self.assertEqual(result['timeline'][9]['components'],[['central','west'],['east']])
        self.assertEqual(result['timeline'][19]['components'],[['central','east','west']])

    def test_deterministic(self):
        self.assertEqual(run_topology(self.config),run_topology(self.config))

    def test_accounting(self):
        for routing in ('nearest','least_load','round_robin'):
            data=self.config.model_dump()
            data['routing']=routing
            result=run_topology(data)
            summary=result['summary']
            self.assertEqual(summary['requests'],summary['completed']+summary['failed'])
            self.assertEqual(sum(r['requests'] for r in result['timeline']),summary['requests'])
            for row in result['timeline']:
                self.assertLessEqual(row['within_slo'],row['completed'])
                for replica in self.config.replicas:
                    self.assertLessEqual(row['replica_load'][replica.name],replica.capacity)

    def test_dependency_cycle(self):
        data=self.config.model_dump()
        data['services'][-1]['dependencies']=['gateway']
        with self.assertRaises(ValidationError):
            Experiment.model_validate(data)

    def test_bad_fault_target(self):
        data=self.config.model_dump()
        data['faults'][0]['target']='missing'
        with self.assertRaises(ValidationError):
            Experiment.model_validate(data)

    def test_network_shortest_path(self):
        network=Network(self.config)
        self.assertEqual(network.distance('east','west'),18)
        network.up_links['east:west']=False
        network._paths.clear()
        self.assertEqual(network.distance('east','west'),21)

    def test_zero_traffic(self):
        data=self.config.model_dump()
        data['traffic'][0]['requests']=0
        result=run_topology(data)
        self.assertEqual(result['summary']['requests'],0)
        self.assertEqual(result['summary']['availability'],1)

class PersistenceTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'test.sqlite3'
        self.repo=Repository(self.path)

    def test_revisions_and_isolation(self):
        config=example().model_dump()
        scenario=self.repo.add('owner','Original',config)
        with self.assertRaises(LookupError):
            self.repo.get('other',scenario['id'])
        changed=self.repo.update('owner',scenario['id'],scenario['revision'],'Updated',config)
        self.assertEqual(changed['revision'],2)
        with self.assertRaises(RevisionConflict):
            self.repo.update('owner',scenario['id'],1,'Old',config)
        run=self.repo.save_run('owner',scenario,run_topology(config))
        self.assertEqual(run['revision'],1)
        with self.assertRaises(LookupError):
            self.repo.run('other',run['id'])
        self.assertTrue(self.repo.delete('owner',scenario['id']))
        self.assertFalse(self.repo.list_runs('owner'))

    def test_web_routes(self):
        app=create_app(self.path)
        with TestClient(app) as client, TestClient(app) as other:
            self.assertEqual(client.get('/').status_code,200)
            self.assertEqual(client.get('/topology').status_code,200)
            config=client.get('/api/topology/example').json()
            preview=client.post('/api/topology/preview',json=config)
            self.assertEqual(preview.status_code,200,preview.text)
            saved=client.post('/api/topology/scenarios',json={'label':'Drill','configuration':config})
            self.assertEqual(saved.status_code,201,saved.text)
            ident=saved.json()['id']
            self.assertEqual(other.get(f'/api/topology/scenarios/{ident}').status_code,404)
            run=client.post(f'/api/topology/scenarios/{ident}/runs',json={})
            self.assertEqual(run.status_code,200,run.text)
            second=client.post(f'/api/topology/scenarios/{ident}/runs',json={})
            self.assertEqual(run.json()['digest'],second.json()['digest'])
            compare=client.post('/api/topology/compare',json={'ids':[run.json()['id'],second.json()['id']]})
            self.assertEqual(compare.status_code,200,compare.text)
            self.assertTrue(all(m['delta_from_first']==[0,0] for m in compare.json()['metrics']))
            self.assertEqual(client.post('/api/topology/preview',json=config,headers={'Origin':'https://bad.example'}).status_code,403)
            self.assertEqual(other.get(f"/api/topology/runs/{run.json()['id']}").status_code,404)
