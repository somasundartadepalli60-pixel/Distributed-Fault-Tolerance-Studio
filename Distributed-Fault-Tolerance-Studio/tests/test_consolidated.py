"""Data-driven regression suite; original source identifiers are stored in the manifest."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from studio_shared.test_loader import register_cases
from app import create_app
from engine import simulate
from fastapi.testclient import TestClient
import unittest
import unittest, tempfile


def case_0000(self, _case_values):
    with tempfile.TemporaryDirectory() as d:
        app = create_app(Path(d) / 'db.sqlite3')
        with TestClient(app) as a, TestClient(app) as b:
            self.assertEqual(a.get('/').status_code, 200)
            self.assertEqual(a.get('/static/app.js').status_code, 200)
            self.assertEqual(a.post('/api/runs', json={'nodes': 0}).status_code, 422)
            self.assertEqual(a.post('/api/runs', json={'nodes': 2, 'quorum': 3}).status_code, 400)
            self.assertEqual(a.post('/api/runs', json={}, headers={'Origin': 'https://evil.invalid'}).status_code, 403)
            r = a.post('/api/runs', json={})
            self.assertEqual(r.status_code, 200)
            ident = r.json()['id']
            url = f'/api/runs/{ident}'
            self.assertEqual(len(a.get('/api/runs').json()), 1)
            self.assertEqual(b.get('/api/runs').json(), [])
            self.assertEqual(b.get(url).status_code, 404)
            self.assertEqual(b.delete(url).status_code, 404)
            self.assertEqual(a.get(url).status_code, 200)
            self.assertEqual(a.delete(url).status_code, 200)
            self.assertEqual(a.get(url).status_code, 404)
            self.assertEqual(r.headers['x-frame-options'], 'DENY')


def case_0001(self, _case_values):
    config = _case_values[0]
    result = simulate(**config)
    history = result['history']
    self.assertEqual(len(history), config['ticks'])
    self.assertEqual(result['nodes'], config['nodes'])
    self.assertEqual(result['quorum'], config['quorum'])
    self.assertGreaterEqual(result['availability'], 0)
    self.assertLessEqual(result['availability'], 1)
    available = 0
    for index, row in enumerate(history, 1):
        self.assertEqual(row['tick'], index)
        self.assertGreaterEqual(row['online'], 0)
        self.assertLessEqual(row['online'], config['nodes'])
        reachable = row['reachable']
        self.assertEqual(len(reachable), len(set(reachable)))
        self.assertLessEqual(len(reachable), row['online'])
        self.assertTrue(all((1 <= node <= config['nodes'] for node in reachable)))
        expected = len(reachable) >= config['quorum']
        self.assertEqual(row['available'], expected)
        available += expected
        if config['partition'] == 1:
            self.assertEqual(reachable, [])
    self.assertAlmostEqual(result['availability'], available / len(history))
    self.assertEqual(result, simulate(**config))


class ConsolidatedRegression(unittest.TestCase):
    """Original test cases, one independently reported result per scenario."""
    pass

register_cases(ConsolidatedRegression, globals(), Path(__file__).with_name("consolidated_cases.json"))
