"""Repairable mission simulation with event-driven outages and maintenance."""
from dataclasses import dataclass
from heapq import heappop,heappush
from itertools import count
import random

from .graph import Graph

@dataclass
class Outage:
    begin: float
    end: float | None=None
    cause: str=''

class Mission:
    def __init__(self,model):
        self.model=model
        self.graph=Graph(model)
        self.specs={x.name:x for x in [*model.components,*model.common_causes]}
        self.states={name:item.initially_up for name,item in self.specs.items()}
        self.rng=random.Random(model.seed)
        self.maintenance_counts={name:0 for name in self.graph.components}
        self.queue=[]
        self.order=count()
        self.now=0.0
        self.total_up=0.0
        self.total_down=0.0
        self.outages=[]
        self.active_outage=None
        self.events=[]
        self.counter=0
        self.current=self.graph.evaluate(self.states)
        if not self.current:
            self.active_outage=Outage(0.0,cause='initial')

    def schedule(self,when,kind,name):
        heappush(self.queue,(when,next(self.order),kind,name))

    def transition_after(self,name):
        item=self.specs[name]
        up=self.states[name]
        rate=item.failure_rate if up else item.repair_rate
        if rate:
            self.schedule(self.now+self.rng.expovariate(rate),'failure' if up else 'repair',name)

    def setup(self):
        for name in self.specs:
            self.transition_after(name)
        for job in self.model.maintenance:
            self.schedule(job.begin_hours,'maintenance_begin',job.component)
            self.schedule(job.begin_hours+job.duration_hours,'maintenance_end',job.component)

    def update_time(self,when):
        duration=when-self.now
        if self.current:
            self.total_up+=duration
        else:
            self.total_down+=duration
        self.now=when

    def update_output(self,kind,name):
        disabled={key for key,count in self.maintenance_counts.items() if count}
        online=self.graph.evaluate(self.states,disabled)
        if online!=self.current:
            if online:
                self.active_outage.end=self.now
                self.outages.append(self.active_outage)
                self.active_outage=None
            else:
                self.active_outage=Outage(self.now,cause=f'{kind}:{name}')
            self.current=online

    def step(self,event):
        when,_,kind,name=event
        self.update_time(when)
        if kind=='failure':
            self.states[name]=False
            self.transition_after(name)
        elif kind=='repair':
            self.states[name]=True
            self.transition_after(name)
        elif kind=='maintenance_begin':
            self.maintenance_counts[name]+=1
        else:
            self.maintenance_counts[name]-=1
        self.update_output(kind,name)
        if len(self.events)<5000:
            self.events.append({
                'time_hours':round(when,6),'type':kind,'target':name,'system_up':self.current,
                'active_maintenance':[n for n,c in self.maintenance_counts.items() if c],
            })
        self.counter+=1
        if self.counter>150000:
            raise ValueError('Mission transition budget exceeded')

    def run(self):
        self.setup()
        while self.queue and self.queue[0][0]<=self.model.mission_hours:
            self.step(heappop(self.queue))
        self.update_time(self.model.mission_hours)
        outages=[
            {'begin_hours':o.begin,'end_hours':o.end,'duration_hours':o.end-o.begin,'cause':o.cause,'recovered':True}
            for o in self.outages
        ]
        if self.active_outage:
            outages.append({
                'begin_hours':self.active_outage.begin,'end_hours':self.model.mission_hours,
                'duration_hours':self.model.mission_hours-self.active_outage.begin,
                'cause':self.active_outage.cause,'recovered':False,
            })
        return {
            'mission_hours':self.model.mission_hours,
            'up_hours':self.total_up,
            'down_hours':self.total_down,
            'availability':self.total_up/self.model.mission_hours,
            'availability_target':self.model.availability_target,
            'unavailability_budget_hours':self.model.mission_hours*(1-self.model.availability_target),
            'outage_count':len(outages),
            'longest_outage_hours':max((x['duration_hours'] for x in outages),default=0),
            'events_processed':self.counter,
            'outages':outages,
            'events':self.events,
            'event_log_truncated':self.counter>len(self.events),
        }

def simulate_mission(model):
    return Mission(model).run()
