import unittest,tempfile
from pathlib import Path
from fastapi.testclient import TestClient
from app import create_app
class API(unittest.TestCase):
    def test_flow(self):
        with tempfile.TemporaryDirectory() as d:
            app=create_app(Path(d)/'db.sqlite3')
            with TestClient(app) as a, TestClient(app) as b:
                self.assertEqual(a.get('/').status_code,200)
                self.assertEqual(a.get('/static/app.js').status_code,200)
                self.assertEqual(a.post('/api/runs',json={'nodes':0}).status_code,422)
                self.assertEqual(a.post('/api/runs',json={'nodes':2,'quorum':3}).status_code,400)
                self.assertEqual(a.post('/api/runs',json={},headers={'Origin':'https://evil.invalid'}).status_code,403)
                r=a.post('/api/runs',json={});self.assertEqual(r.status_code,200)
                ident=r.json()['id'];url=f'/api/runs/{ident}'
                self.assertEqual(len(a.get('/api/runs').json()),1)
                self.assertEqual(b.get('/api/runs').json(),[])
                self.assertEqual(b.get(url).status_code,404)
                self.assertEqual(b.delete(url).status_code,404)
                self.assertEqual(a.get(url).status_code,200)
                self.assertEqual(a.delete(url).status_code,200)
                self.assertEqual(a.get(url).status_code,404)
                self.assertEqual(r.headers['x-frame-options'],'DENY')
