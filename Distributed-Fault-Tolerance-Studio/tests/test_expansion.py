"""Behavioral tests for the newly integrated laboratories."""
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient
from pydantic import ValidationError

from app import create_app
from faultlab.eventlab.core import Clock, EventBudgetExceeded
from faultlab.eventlab.model import example as event_example
from faultlab.eventlab.simulator import simulate
from faultlab.reliability.model import ReliabilityModel, Component, Cause, Gate, Maintenance
from faultlab.reliability.graph import Graph
from faultlab.reliability.analytic import exact_probability, probability_table
from faultlab.reliability.mission import simulate_mission
from faultlab.planner.model import example as plan_example, Plan
from faultlab.planner.analysis import execute, configured_experiment

class EventTests(unittest.TestCase):
    def test_clock_order(self):
        clock=Clock()
        seen=[]
        clock.schedule(10,seen.append,'last',order=3)
        clock.schedule(10,seen.append,'first',order=1)
        clock.schedule(10,seen.append,'second',order=1)
        clock.run(10)
        self.assertEqual(seen,['first','second','last'])
        with self.assertRaises(ValueError):
            clock.schedule(9,seen.append,'past')

    def test_clock_budget(self):
        clock=Clock(limit=1)
        clock.schedule(0,lambda:None)
        clock.schedule(0,lambda:None)
        with self.assertRaises(EventBudgetExceeded):
            clock.run(1)

    def test_event_determinism_and_accounting(self):
        config=event_example()
        result=simulate(config)
        self.assertEqual(result,simulate(config))
        summary=result['summary']
        self.assertEqual(summary['arrived'],summary['completed']+summary['failed']+summary['pending'])
        self.assertLessEqual(summary['within_slo'],summary['completed'])
        self.assertGreater(summary['retry_attempts'],0)
        self.assertTrue(any(row['down_regions'] for row in result['timeline']))

    def test_scaling_bounds(self):
        config=event_example()
        limits={s.name:s.max_replicas for s in config.services}
        for sample in simulate(config)['timeline']:
            for service in sample['services']:
                self.assertLessEqual(service['replicas']+service['pending_replicas'],limits[service['service']])

class ReliabilityTests(unittest.TestCase):
    def model(self,kind='all',**kwargs):
        return ReliabilityModel(
            components=[Component(name='a',failure_rate=.1,repair_rate=.9),
                        Component(name='b',failure_rate=.1,repair_rate=.9)],
            gates=[Gate(name='system',kind=kind,inputs=['a','b'])],
            output='system',**kwargs)

    def test_series_probability(self):
        model=self.model()
        self.assertAlmostEqual(exact_probability(Graph(model),probability_table(model,'steady')),.81)

    def test_parallel_probability(self):
        model=self.model('any')
        self.assertAlmostEqual(exact_probability(Graph(model),probability_table(model,'steady')),.99)
        self.assertEqual(Graph(model).minimal_cuts()['cuts'],[['a','b']])

    def test_common_cause(self):
        model=self.model('any',common_causes=[Cause(name='power',members=['a','b'],failure_rate=.2,repair_rate=.8)])
        graph=Graph(model)
        self.assertAlmostEqual(exact_probability(graph,probability_table(model,'steady')),.792)
        self.assertIn(['power'],graph.minimal_cuts()['cuts'])

    def test_maintenance_interval(self):
        model=ReliabilityModel(
            components=[Component(name='a',failure_rate=0,repair_rate=0)],
            gates=[Gate(name='system',kind='all',inputs=['a'])],
            output='system',mission_hours=10,
            maintenance=[Maintenance(component='a',begin_hours=2,duration_hours=2)])
        result=simulate_mission(model)
        self.assertAlmostEqual(result['availability'],.8)
        self.assertEqual(result['outage_count'],1)
        self.assertEqual(result,simulate_mission(model))

class PlannerTests(unittest.TestCase):
    def test_capacity_search(self):
        plan=plan_example()
        result=execute(plan)
        self.assertEqual(result['runs'],16)
        self.assertEqual(result,execute(plan))
        self.assertIn(result['closest_candidate'],[item.name for item in plan.candidates])
        for candidate in result['candidates']:
            self.assertEqual(candidate['runs'],4)
            self.assertGreaterEqual(candidate['mean_cost'],0)
            self.assertTrue(candidate['service_pressure'])

    def test_config_preservation(self):
        plan=plan_example()
        original=plan.experiment.model_dump()
        changed=configured_experiment(plan,plan.candidates[1],1,19)
        self.assertEqual(plan.experiment.model_dump(),original)
        self.assertEqual(changed.services[0].workers,4)

    def test_duplicate_seed_rejected(self):
        data=plan_example().model_dump()
        data['seeds']=[7,7]
        with self.assertRaises(ValidationError):
            Plan.model_validate(data)

class ApiExpansionTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        app=create_app(Path(self.temp.name)/'db.sqlite')
        self.client=TestClient(app)
        self.other=TestClient(app)

    def test_pages_and_assets(self):
        for route in ('eventlab','reliability','incidents','planner'):
            with self.subTest(route=route):
                self.assertEqual(self.client.get('/'+route).status_code,200)
                self.assertEqual(self.client.get('/static/'+route+'.js').status_code,200)

    def test_event_save_and_isolation(self):
        configuration=self.client.get('/api/eventlab/example').json()
        response=self.client.post('/api/eventlab/experiments',json={'label':'Test','configuration':configuration})
        self.assertEqual(response.status_code,201,response.text)
        ident=response.json()['id']
        run=self.client.post(f'/api/eventlab/experiments/{ident}/execute',json={})
        self.assertEqual(run.status_code,200,run.text)
        run_id=run.json()['id']
        self.assertEqual(self.other.get(f'/api/eventlab/results/{run_id}').status_code,404)
        self.assertEqual(self.client.get(f'/api/eventlab/results/{run_id}').status_code,200)
        config={'title':'Outage','service':'orders','impact':'Test failure','result_id':run_id}
        self.assertEqual(self.other.post('/api/incidents',json=config).status_code,404)
        incident=self.client.post('/api/incidents',json=config)
        self.assertEqual(incident.status_code,201,incident.text)
        self.assertEqual(incident.json()['evidence']['run_id'],run_id)

    def test_incident_lifecycle(self):
        result=self.client.post('/api/incidents',json={'title':'Outage','service':'orders','impact':'Test'})
        self.assertEqual(result.status_code,201)
        incident=result.json()
        path='/api/incidents/'+str(incident['id'])
        self.assertEqual(self.other.get(path).status_code,404)
        impossible=self.client.post(path+'/transition',json={'revision':1,'status':'resolved','note':'Skip'})
        self.assertEqual(impossible.status_code,400)
        result=self.client.post(path+'/transition',json={'revision':1,'status':'acknowledged','note':'Investigating'})
        self.assertEqual(result.status_code,200,result.text)
        self.assertEqual(self.client.post(path+'/notes',json={'revision':1,'note':'Stale'}).status_code,409)
        resolved=self.client.post(path+'/transition',json={'revision':2,'status':'resolved','note':'Recovered'})
        self.assertEqual(resolved.status_code,200,resolved.text)
        action=self.client.post(path+'/actions',json={'revision':3,'title':'Improve redundancy','assignee':'Operator'})
        self.assertEqual(action.status_code,200,action.text)
        review=self.client.post(path+'/review',json={'revision':4,'cause':'Saturation','prevention':'Scale','lessons':'Monitor'})
        self.assertEqual(review.status_code,200,review.text)
        self.assertEqual(review.json()['status'],'reviewed')
        self.assertEqual(self.client.get('/api/incidents/stats').json()['total'],1)
        self.assertEqual(self.client.delete(path+'?revision=5').status_code,200)
        self.assertEqual(self.client.get(path).status_code,404)

    def test_planner_validation_and_execution(self):
        plan=self.client.get('/api/planner/example').json()
        validation=self.client.post('/api/planner/validate',json=plan)
        self.assertEqual(validation.status_code,200,validation.text)
        self.assertEqual(validation.json()['runs'],16)
        result=self.client.post('/api/planner/execute',json=plan)
        self.assertEqual(result.status_code,200,result.text)

    def test_reliability_api(self):
        config=self.client.get('/api/reliability/example').json()
        response=self.client.post('/api/reliability/analyze',json={'model':config})
        self.assertEqual(response.status_code,200,response.text)
        self.assertIn('cut_sets',response.json())
        self.assertEqual(self.client.post('/api/reliability/mission',json=config).status_code,200)

if __name__=='__main__':
    unittest.main()
