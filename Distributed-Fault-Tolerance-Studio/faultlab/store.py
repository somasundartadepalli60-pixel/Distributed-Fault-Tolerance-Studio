"""Transactional, session-owned topology experiment persistence."""
from contextlib import contextmanager
from pathlib import Path
from hashlib import sha256
import json
import sqlite3

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)

class Repository:
    def __init__(self,path):
        self.path=Path(path)
        self.migrate()

    @contextmanager
    def db(self):
        db=sqlite3.connect(self.path,timeout=10)
        db.row_factory=sqlite3.Row
        try:
            db.execute('PRAGMA foreign_keys=ON')
            with db:
                yield db
        finally:
            db.close()

    def migrate(self):
        with self.db() as db:
            db.execute('CREATE TABLE IF NOT EXISTS faultlab_schema(version INTEGER NOT NULL)')
            version=db.execute('SELECT version FROM faultlab_schema').fetchone()
            if version is None:
                db.execute('INSERT INTO faultlab_schema VALUES(1)')
            elif version[0]!=1:
                raise RuntimeError('Unsupported faultlab schema')
            db.execute('''CREATE TABLE IF NOT EXISTS topology_scenarios(
                id INTEGER PRIMARY KEY, owner TEXT NOT NULL, label TEXT NOT NULL,
                configuration TEXT NOT NULL, revision INTEGER NOT NULL DEFAULT 1,
                created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)''')
            db.execute('''CREATE TABLE IF NOT EXISTS topology_runs(
                id INTEGER PRIMARY KEY, scenario_id INTEGER NOT NULL REFERENCES topology_scenarios(id) ON DELETE CASCADE,
                owner TEXT NOT NULL, revision INTEGER NOT NULL, digest TEXT NOT NULL,
                configuration TEXT NOT NULL, result TEXT NOT NULL,
                created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)''')
            db.execute('CREATE INDEX IF NOT EXISTS topology_scenarios_owner ON topology_scenarios(owner,id DESC)')
            db.execute('CREATE INDEX IF NOT EXISTS topology_runs_owner ON topology_runs(owner,id DESC)')
            db.execute('CREATE INDEX IF NOT EXISTS topology_runs_scenario ON topology_runs(scenario_id,id DESC)')

    @staticmethod
    def scenario_record(row):
        if row is None:
            raise LookupError('Scenario unavailable')
        value=dict(row)
        value['configuration']=json.loads(value['configuration'])
        value.pop('owner',None)
        return value

    def add(self,owner,label,configuration):
        payload=canonical(configuration)
        with self.db() as db:
            count=db.execute('SELECT count(*) FROM topology_scenarios WHERE owner=?',(owner,)).fetchone()[0]
            if count>=100:
                raise ValueError('Scenario limit reached; delete an unused scenario')
            ident=db.execute('INSERT INTO topology_scenarios(owner,label,configuration) VALUES(?,?,?)',
                             (owner,label,payload)).lastrowid
            row=db.execute('SELECT * FROM topology_scenarios WHERE id=? AND owner=?',(ident,owner)).fetchone()
        return self.scenario_record(row)

    def get(self,owner,ident):
        with self.db() as db:
            row=db.execute('SELECT * FROM topology_scenarios WHERE id=? AND owner=?',(ident,owner)).fetchone()
        return self.scenario_record(row)

    def list(self,owner):
        with self.db() as db:
            rows=db.execute('SELECT id,label,revision,created,updated FROM topology_scenarios WHERE owner=? ORDER BY id DESC',(owner,)).fetchall()
        return [dict(row) for row in rows]

    def update(self,owner,ident,revision,label,configuration):
        with self.db() as db:
            row=db.execute('SELECT revision FROM topology_scenarios WHERE owner=? AND id=?',(owner,ident)).fetchone()
            if row is None:
                raise LookupError('Scenario unavailable')
            if row['revision']!=revision:
                raise RevisionConflict('Scenario changed; reload before editing')
            changed=db.execute('''UPDATE topology_scenarios SET label=?,configuration=?,revision=revision+1,
                updated=CURRENT_TIMESTAMP WHERE owner=? AND id=? AND revision=?''',
                (label,canonical(configuration),owner,ident,revision)).rowcount
            if not changed:
                raise RevisionConflict('Scenario changed; reload before editing')
        return self.get(owner,ident)

    def delete(self,owner,ident):
        with self.db() as db:
            return bool(db.execute('DELETE FROM topology_scenarios WHERE owner=? AND id=?',(owner,ident)).rowcount)

    def save_run(self,owner,scenario,result):
        payload=canonical(result)
        digest=sha256(payload.encode()).hexdigest()
        with self.db() as db:
            row=db.execute('SELECT id FROM topology_scenarios WHERE id=? AND owner=?',(scenario['id'],owner)).fetchone()
            if row is None:
                raise LookupError('Scenario unavailable')
            ident=db.execute('''INSERT INTO topology_runs(owner,scenario_id,revision,digest,configuration,result)
                VALUES(?,?,?,?,?,?)''',(owner,scenario['id'],scenario['revision'],digest,canonical(scenario['configuration']),payload)).lastrowid
            db.execute('''DELETE FROM topology_runs WHERE owner=? AND id NOT IN
                (SELECT id FROM topology_runs WHERE owner=? ORDER BY id DESC LIMIT 100)''',(owner,owner))
        return self.run(owner,ident)

    def run(self,owner,ident):
        with self.db() as db:
            row=db.execute('SELECT * FROM topology_runs WHERE owner=? AND id=?',(owner,ident)).fetchone()
        if row is None:
            raise LookupError('Run unavailable')
        result=dict(row)
        result['configuration']=json.loads(result['configuration'])
        result['result']=json.loads(result['result'])
        result.pop('owner',None)
        return result

    def list_runs(self,owner):
        with self.db() as db:
            rows=db.execute('''SELECT r.id,r.scenario_id,r.revision,r.digest,r.created,s.label,
                json_extract(r.result,'$.summary.availability') AS availability
                FROM topology_runs r JOIN topology_scenarios s ON s.id=r.scenario_id
                WHERE r.owner=? ORDER BY r.id DESC LIMIT 100''',(owner,)).fetchall()
        return [dict(row) for row in rows]

    def remove_run(self,owner,ident):
        with self.db() as db:
            return bool(db.execute('DELETE FROM topology_runs WHERE owner=? AND id=?',(owner,ident)).rowcount)

class RevisionConflict(Exception):
    pass
