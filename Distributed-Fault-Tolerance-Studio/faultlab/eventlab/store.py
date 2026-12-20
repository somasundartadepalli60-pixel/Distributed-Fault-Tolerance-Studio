"""Versioned, session-owned event experiment storage."""
from contextlib import contextmanager
from pathlib import Path
from hashlib import sha256
import sqlite3
import json

def encode(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)

class EventRepository:
    def __init__(self,path):
        self.path=Path(path)
        with self.db() as db:
            db.execute('''CREATE TABLE IF NOT EXISTS event_experiments(
                id INTEGER PRIMARY KEY, owner TEXT NOT NULL, label TEXT NOT NULL,
                configuration TEXT NOT NULL, revision INTEGER NOT NULL DEFAULT 1,
                created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)''')
            db.execute('''CREATE TABLE IF NOT EXISTS event_results(
                id INTEGER PRIMARY KEY, owner TEXT NOT NULL,
                experiment INTEGER NOT NULL REFERENCES event_experiments(id) ON DELETE CASCADE,
                revision INTEGER NOT NULL, digest TEXT NOT NULL,
                payload TEXT NOT NULL, created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)''')
            db.execute('CREATE INDEX IF NOT EXISTS event_results_owner ON event_results(owner,id DESC)')
            db.execute('CREATE INDEX IF NOT EXISTS event_experiments_owner ON event_experiments(owner,id DESC)')

    @contextmanager
    def db(self):
        connection=sqlite3.connect(self.path,timeout=10)
        connection.row_factory=sqlite3.Row
        try:
            connection.execute('PRAGMA foreign_keys=ON')
            with connection:
                yield connection
        finally:
            connection.close()

    def save(self,owner,label,config):
        with self.db() as db:
            count=db.execute('SELECT count(*) FROM event_experiments WHERE owner=?',(owner,)).fetchone()[0]
            if count>=100:
                raise ValueError('Experiment limit reached')
            ident=db.execute('INSERT INTO event_experiments(owner,label,configuration) VALUES(?,?,?)',
                             (owner,label,encode(config))).lastrowid
        return self.load(owner,ident)

    def load(self,owner,ident):
        with self.db() as db:
            row=db.execute('SELECT id,label,configuration,revision,created FROM event_experiments WHERE id=? AND owner=?',(ident,owner)).fetchone()
        if not row:
            raise LookupError('Experiment unavailable')
        result=dict(row)
        result['configuration']=json.loads(result['configuration'])
        return result

    def list(self,owner):
        with self.db() as db:
            rows=db.execute('SELECT id,label,revision,created FROM event_experiments WHERE owner=? ORDER BY id DESC',(owner,)).fetchall()
        return [dict(row) for row in rows]

    def edit(self,owner,ident,revision,label,config):
        with self.db() as db:
            row=db.execute('SELECT revision FROM event_experiments WHERE owner=? AND id=?',(owner,ident)).fetchone()
            if row is None:
                raise LookupError('Experiment unavailable')
            if row['revision']!=revision:
                raise ValueError('Revision conflict; reload experiment')
            changed=db.execute('''UPDATE event_experiments SET configuration=?,label=?,revision=revision+1
                WHERE owner=? AND id=? AND revision=?''',(encode(config),label,owner,ident,revision)).rowcount
            if not changed:
                raise ValueError('Revision conflict; reload experiment')
        return self.load(owner,ident)

    def delete(self,owner,ident):
        with self.db() as db:
            changed=db.execute('DELETE FROM event_experiments WHERE owner=? AND id=?',(owner,ident)).rowcount
        if not changed:
            raise LookupError('Experiment unavailable')

    def append_result(self,owner,experiment,result):
        payload=encode(result)
        checksum=sha256(payload.encode()).hexdigest()
        with self.db() as db:
            if not db.execute('SELECT 1 FROM event_experiments WHERE id=? AND owner=?',(experiment['id'],owner)).fetchone():
                raise LookupError('Experiment unavailable')
            ident=db.execute('''INSERT INTO event_results(owner,experiment,revision,digest,payload)
                VALUES(?,?,?,?,?)''',(owner,experiment['id'],experiment['revision'],checksum,payload)).lastrowid
            db.execute('''DELETE FROM event_results WHERE owner=? AND id NOT IN
                (SELECT id FROM event_results WHERE owner=? ORDER BY id DESC LIMIT 60)''',(owner,owner))
        return self.result(owner,ident)

    def result(self,owner,ident):
        with self.db() as db:
            row=db.execute('SELECT id,experiment,revision,digest,payload,created FROM event_results WHERE id=? AND owner=?',(ident,owner)).fetchone()
        if row is None:
            raise LookupError('Result unavailable')
        result=dict(row)
        result['payload']=json.loads(result['payload'])
        return result

    def results(self,owner):
        with self.db() as db:
            rows=db.execute('''SELECT r.id,r.experiment,r.revision,r.digest,r.created,e.label,
                json_extract(r.payload,'$.summary.availability') AS availability
                FROM event_results r JOIN event_experiments e ON e.id=r.experiment
                WHERE r.owner=? ORDER BY r.id DESC''',(owner,)).fetchall()
        return [dict(row) for row in rows]

    def delete_result(self,owner,ident):
        with self.db() as db:
            changed=db.execute('DELETE FROM event_results WHERE owner=? AND id=?',(owner,ident)).rowcount
        if not changed:
            raise LookupError('Result unavailable')
