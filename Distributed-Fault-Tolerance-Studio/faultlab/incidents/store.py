"""Transactionally consistent owner-scoped incident response workspace."""
from contextlib import contextmanager
from datetime import datetime, timezone, timedelta
import sqlite3
import json
from statistics import mean
from collections import Counter

from .model import TRANSITIONS

class Conflict(ValueError):
    pass

def now():
    return datetime.now(timezone.utc)

def timestamp():
    return now().isoformat(timespec='seconds')

def interval(begin,end):
    if not begin or not end:
        return None
    return max(0,(datetime.fromisoformat(end)-datetime.fromisoformat(begin)).total_seconds())

class IncidentRepository:
    def __init__(self,path):
        self.path=path
        with self.transaction() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS incident_records(
                id INTEGER PRIMARY KEY, owner TEXT NOT NULL, title TEXT NOT NULL,
                service TEXT NOT NULL, severity TEXT NOT NULL,
                impact TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'detected',
                revision INTEGER NOT NULL DEFAULT 1, detected TEXT NOT NULL,
                acknowledged TEXT, resolved TEXT, reviewed TEXT,
                evidence TEXT, postmortem TEXT)""")
            db.execute("""CREATE TABLE IF NOT EXISTS incident_timeline(
                id INTEGER PRIMARY KEY, incident INTEGER NOT NULL REFERENCES incident_records(id) ON DELETE CASCADE,
                happened TEXT NOT NULL, category TEXT NOT NULL, message TEXT NOT NULL)""")
            db.execute("""CREATE TABLE IF NOT EXISTS incident_actions(
                id INTEGER PRIMARY KEY, incident INTEGER NOT NULL REFERENCES incident_records(id) ON DELETE CASCADE,
                title TEXT NOT NULL, assignee TEXT NOT NULL, due TEXT NOT NULL, completed TEXT)""")
            db.execute('CREATE INDEX IF NOT EXISTS incident_by_owner ON incident_records(owner,id DESC)')
            db.execute('CREATE INDEX IF NOT EXISTS timeline_incident ON incident_timeline(incident,id)')
            db.execute('CREATE INDEX IF NOT EXISTS actions_incident ON incident_actions(incident,id)')

    @contextmanager
    def transaction(self):
        db=sqlite3.connect(self.path,timeout=10)
        db.row_factory=sqlite3.Row
        try:
            db.execute('PRAGMA foreign_keys=ON')
            db.execute('BEGIN IMMEDIATE')
            with db:
                yield db
        finally:
            db.close()

    def row(self,db,owner,ident):
        item=db.execute('SELECT * FROM incident_records WHERE id=? AND owner=?',(ident,owner)).fetchone()
        if item is None:
            raise LookupError('Incident unavailable')
        return item

    def expect(self,db,owner,ident,revision):
        item=self.row(db,owner,ident)
        if item['revision']!=revision:
            raise Conflict('Incident changed; reload it before updating')
        return item

    def log(self,db,ident,category,message):
        count=db.execute('SELECT count(*) FROM incident_timeline WHERE incident=?',(ident,)).fetchone()[0]
        if count>=1000:
            raise ValueError('Incident timeline limit reached')
        db.execute('INSERT INTO incident_timeline(incident,happened,category,message) VALUES(?,?,?,?)',
                   (ident,timestamp(),category,message.strip()))

    def bump(self,db,ident):
        db.execute('UPDATE incident_records SET revision=revision+1 WHERE id=?',(ident,))

    def evidence(self,db,owner,ident):
        if ident is None:
            return None
        row=db.execute('SELECT id,digest,payload FROM event_results WHERE id=? AND owner=?',(ident,owner)).fetchone()
        if not row:
            raise LookupError('Simulation run unavailable')
        payload=json.loads(row['payload'])
        return json.dumps({'run_id':ident,'digest':row['digest'],'summary':payload['summary']})

    def create(self,owner,body):
        with self.transaction() as db:
            count=db.execute('SELECT count(*) FROM incident_records WHERE owner=?',(owner,)).fetchone()[0]
            if count>=150:
                raise ValueError('Incident limit reached')
            evidence=self.evidence(db,owner,body.result_id)
            ident=db.execute("""INSERT INTO incident_records(owner,title,service,severity,impact,detected,evidence)
                VALUES(?,?,?,?,?,?,?)""",(owner,body.title,body.service,body.severity,body.impact,timestamp(),evidence)).lastrowid
            self.log(db,ident,'status','Incident detected')
        return self.detail(owner,ident)

    def collection(self,owner):
        with self.transaction() as db:
            rows=db.execute("""SELECT id,title,service,severity,status,revision,detected,acknowledged,resolved,reviewed
                FROM incident_records WHERE owner=? ORDER BY id DESC""",(owner,)).fetchall()
        return [dict(row) for row in rows]

    def detail(self,owner,ident):
        with self.transaction() as db:
            item=dict(self.row(db,owner,ident))
            item.pop('owner')
            for key in ('evidence','postmortem'):
                item[key]=json.loads(item[key]) if item[key] else None
            item['timeline']=[dict(row) for row in db.execute(
                'SELECT id,happened,category,message FROM incident_timeline WHERE incident=? ORDER BY id',(ident,))]
            item['actions']=[dict(row) for row in db.execute(
                'SELECT id,title,assignee,due,completed FROM incident_actions WHERE incident=? ORDER BY id',(ident,))]
        item['seconds_to_acknowledge']=interval(item['detected'],item['acknowledged'])
        item['seconds_to_resolve']=interval(item['detected'],item['resolved'])
        return item

    def transition(self,owner,ident,body):
        with self.transaction() as db:
            item=self.expect(db,owner,ident,body.revision)
            if body.status not in TRANSITIONS[item['status']] or body.status=='reviewed':
                raise ValueError('Invalid incident transition; use review to complete a postmortem')
            acknowledged=item['acknowledged']
            resolved=item['resolved']
            if body.status=='acknowledged':
                acknowledged=timestamp()
            if body.status=='resolved':
                resolved=timestamp()
            elif body.status=='mitigating':
                resolved=None
            db.execute("""UPDATE incident_records SET status=?,acknowledged=?,resolved=?,revision=revision+1 WHERE id=?""",
                       (body.status,acknowledged,resolved,ident))
            self.log(db,ident,'status',f"{item['status']} → {body.status}: {body.note}")
        return self.detail(owner,ident)

    def note(self,owner,ident,body):
        with self.transaction() as db:
            self.expect(db,owner,ident,body.revision)
            self.log(db,ident,body.category,body.note)
            self.bump(db,ident)
        return self.detail(owner,ident)

    def add_action(self,owner,ident,body):
        with self.transaction() as db:
            self.expect(db,owner,ident,body.revision)
            total=db.execute('SELECT count(*) FROM incident_actions WHERE incident=?',(ident,)).fetchone()[0]
            if total>=100:
                raise ValueError('Action limit reached')
            due=(now()+timedelta(hours=body.due_hours)).isoformat(timespec='seconds')
            db.execute('INSERT INTO incident_actions(incident,title,assignee,due) VALUES(?,?,?,?)',
                       (ident,body.title.strip(),body.assignee.strip(),due))
            self.log(db,ident,'action',f'Assigned {body.title} to {body.assignee}')
            self.bump(db,ident)
        return self.detail(owner,ident)

    def update_action(self,owner,ident,action,body):
        with self.transaction() as db:
            self.expect(db,owner,ident,body.revision)
            row=db.execute('SELECT title,completed FROM incident_actions WHERE incident=? AND id=?',(ident,action)).fetchone()
            if row is None:
                raise LookupError('Action unavailable')
            if bool(row['completed'])==body.done:
                raise Conflict('Action is already in the requested state')
            db.execute('UPDATE incident_actions SET completed=? WHERE id=?',(timestamp() if body.done else None,action))
            message='Completed' if body.done else 'Reopened'
            self.log(db,ident,'action',f"{message}: {row['title']}")
            self.bump(db,ident)
        return self.detail(owner,ident)

    def review(self,owner,ident,body):
        with self.transaction() as db:
            item=self.expect(db,owner,ident,body.revision)
            if item['status']!='resolved':
                raise ValueError('Resolve the incident before reviewing it')
            if not db.execute('SELECT 1 FROM incident_actions WHERE incident=?',(ident,)).fetchone():
                raise ValueError('Record at least one corrective action before review')
            report=body.model_dump(exclude={'revision'})
            db.execute("""UPDATE incident_records SET postmortem=?,reviewed=?,status='reviewed',revision=revision+1
                WHERE id=?""",(json.dumps(report),timestamp(),ident))
            self.log(db,ident,'review','Postmortem published')
        return self.detail(owner,ident)

    def delete(self,owner,ident,revision):
        with self.transaction() as db:
            self.expect(db,owner,ident,revision)
            db.execute('DELETE FROM incident_records WHERE id=?',(ident,))

    def statistics(self,owner):
        items=self.collection(owner)
        status=Counter(row['status'] for row in items)
        severity=Counter(row['severity'] for row in items)
        ack=[interval(row['detected'],row['acknowledged']) for row in items if row['acknowledged']]
        resolved=[interval(row['detected'],row['resolved']) for row in items if row['resolved']]
        with self.transaction() as db:
            actions=db.execute("""SELECT a.due,a.completed FROM incident_actions a
                JOIN incident_records i ON a.incident=i.id WHERE i.owner=?""",(owner,)).fetchall()
        return {'total':len(items),'by_status':dict(status),'by_severity':dict(severity),
                'mean_ack_seconds':mean(ack) if ack else None,
                'mean_resolve_seconds':mean(resolved) if resolved else None,
                'open_actions':sum(not row['completed'] for row in actions),
                'overdue_actions':sum(not row['completed'] and datetime.fromisoformat(row['due'])<now() for row in actions)}
