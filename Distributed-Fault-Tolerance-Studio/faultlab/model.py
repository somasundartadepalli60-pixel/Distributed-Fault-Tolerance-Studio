"""Validated configuration for a dependency-aware reliability simulation."""
from enum import Enum
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator

class StrictModel(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)

class Location(StrictModel):
    name: str = Field(min_length=1,max_length=40,pattern=r'^[a-zA-Z0-9_-]+$')
    region: str = Field(min_length=1,max_length=40)
    failure: float = Field(default=0.0,ge=0,le=1)
    recovery: float = Field(default=0.5,ge=0,le=1)

class Link(StrictModel):
    source: str
    destination: str
    latency: int = Field(default=1,ge=1,le=10000)
    failure: float = Field(default=0.0,ge=0,le=1)
    recovery: float = Field(default=0.5,ge=0,le=1)

    @model_validator(mode='after')
    def distinct(self):
        if self.source==self.destination:
            raise ValueError('Link endpoints must differ')
        return self

class Replica(StrictModel):
    name: str = Field(min_length=1,max_length=40,pattern=r'^[a-zA-Z0-9_-]+$')
    location: str
    service: str
    capacity: int = Field(default=10,ge=1,le=1000)
    failure: float = Field(default=0.0,ge=0,le=1)
    recovery: float = Field(default=0.3,ge=0,le=1)
    latency: int = Field(default=5,ge=1,le=10000)

class Service(StrictModel):
    name: str = Field(min_length=1,max_length=40,pattern=r'^[a-zA-Z0-9_-]+$')
    dependencies: list[str] = Field(default_factory=list,max_length=8)
    quorum: int = Field(default=1,ge=1,le=20)
    readonly: bool = False

class Traffic(StrictModel):
    entry: str
    origin: str
    requests: int = Field(default=10,ge=0,le=200)
    pattern: Literal['steady','burst','ramp','random'] = 'steady'
    write_percent: int = Field(default=20,ge=0,le=100)
    slo_ms: int = Field(default=100,ge=1,le=100000)

class Fault(StrictModel):
    tick: int = Field(ge=1,le=500)
    kind: Literal['replica_down','replica_up','location_down','location_up','link_down','link_up']
    target: str

class Experiment(StrictModel):
    title: str = Field(default='Topology experiment',min_length=1,max_length=100)
    seed: int = Field(default=42,ge=0,le=2147483647)
    ticks: int = Field(default=40,ge=1,le=500)
    locations: list[Location] = Field(min_length=1,max_length=12)
    links: list[Link] = Field(default_factory=list,max_length=40)
    services: list[Service] = Field(min_length=1,max_length=12)
    replicas: list[Replica] = Field(min_length=1,max_length=40)
    traffic: list[Traffic] = Field(min_length=1,max_length=8)
    faults: list[Fault] = Field(default_factory=list,max_length=100)
    routing: Literal['nearest','least_load','round_robin'] = 'nearest'
    retries: int = Field(default=1,ge=0,le=3)
    retry_delay: int = Field(default=5,ge=0,le=1000)
    availability_target: float = Field(default=0.99,ge=0,le=1)

    @model_validator(mode='after')
    def graph_valid(self):
        locations = unique_names(self.locations,'location')
        services = unique_names(self.services,'service')
        replicas = unique_names(self.replicas,'replica')
        links = set()
        for link in self.links:
            if link.source not in locations or link.destination not in locations:
                raise ValueError('Link references an unknown location')
            key=link_name(link.source,link.destination)
            if key in links:
                raise ValueError('Duplicate undirected link')
            links.add(key)
        for replica in self.replicas:
            if replica.location not in locations or replica.service not in services:
                raise ValueError('Replica references an unknown location or service')
        for service in self.services:
            if len(set(service.dependencies))!=len(service.dependencies):
                raise ValueError('Duplicate dependency')
            if any(dep not in services for dep in service.dependencies):
                raise ValueError('Unknown service dependency')
            if sum(r.service==service.name for r in self.replicas)<service.quorum:
                raise ValueError('Service quorum exceeds its replica count')
        visiting=set()
        done=set()
        def visit(name):
            if name in visiting:
                raise ValueError('Service dependencies form a cycle')
            if name in done:
                return
            visiting.add(name)
            for dep in services[name].dependencies:
                visit(dep)
            visiting.remove(name)
            done.add(name)
        for name in services:
            visit(name)
        for flow in self.traffic:
            if flow.entry not in services or flow.origin not in locations:
                raise ValueError('Traffic references unknown endpoints')
        if sum(flow.requests for flow in self.traffic)*self.ticks>40000:
            raise ValueError('Workload exceeds 40,000 base requests')
        for fault in self.faults:
            targets=replicas if fault.kind.startswith('replica_') else locations if fault.kind.startswith('location_') else links
            if fault.target not in targets or fault.tick>self.ticks:
                raise ValueError('Invalid scheduled fault')
        return self

def unique_names(items,label):
    records={item.name:item for item in items}
    if len(records)!=len(items):
        raise ValueError(f'Duplicate {label} names')
    return records

def link_name(a,b):
    return ':'.join(sorted((a,b)))

def example():
    return Experiment(
        title='Regional failover drill',
        locations=[Location(name='east',region='East'),Location(name='west',region='West'),Location(name='central',region='Central')],
        links=[Link(source='east',destination='west',latency=18),Link(source='west',destination='central',latency=9),Link(source='central',destination='east',latency=12)],
        services=[Service(name='gateway',dependencies=['orders']),Service(name='orders',dependencies=['ledger']),Service(name='ledger',quorum=2)],
        replicas=[
            Replica(name='gateway-east',location='east',service='gateway',capacity=14),
            Replica(name='gateway-west',location='west',service='gateway',capacity=14),
            Replica(name='orders-east',location='east',service='orders',capacity=14),
            Replica(name='orders-west',location='west',service='orders',capacity=14),
            Replica(name='ledger-east',location='east',service='ledger',capacity=20),
            Replica(name='ledger-west',location='west',service='ledger',capacity=20),
            Replica(name='ledger-central',location='central',service='ledger',capacity=20),
        ],
        traffic=[Traffic(entry='gateway',origin='east',requests=8,write_percent=30)],
        faults=[Fault(tick=10,kind='link_down',target='east:west'),
                Fault(tick=10,kind='link_down',target='central:east'),
                Fault(tick=20,kind='link_up',target='east:west'),
                Fault(tick=20,kind='link_up',target='central:east')]
    )
