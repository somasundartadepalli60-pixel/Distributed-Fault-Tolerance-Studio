"""Fault-tree and availability model input contracts."""
from typing import Literal
from pydantic import Field, model_validator
from faultlab.model import StrictModel

class Component(StrictModel):
    name: str=Field(min_length=1,max_length=36,pattern=r'^[A-Za-z0-9_-]+$')
    failure_rate: float=Field(default=.001,ge=0,le=5)
    repair_rate: float=Field(default=.1,ge=0,le=50)
    initially_up: bool=True
    description: str=Field(default='',max_length=200)

class Cause(StrictModel):
    name: str=Field(min_length=1,max_length=36,pattern=r'^[A-Za-z0-9_-]+$')
    members: list[str]=Field(min_length=1,max_length=18)
    failure_rate: float=Field(default=.0001,ge=0,le=5)
    repair_rate: float=Field(default=.1,ge=0,le=50)
    initially_up: bool=True

class Gate(StrictModel):
    name: str=Field(min_length=1,max_length=36,pattern=r'^[A-Za-z0-9_-]+$')
    kind: Literal['all','any','threshold']
    inputs: list[str]=Field(min_length=1,max_length=18)
    threshold: int=Field(default=1,ge=1,le=18)

    @model_validator(mode='after')
    def valid_gate(self):
        if len(set(self.inputs))!=len(self.inputs):
            raise ValueError('Gate inputs must be unique')
        if self.kind=='threshold' and self.threshold>len(self.inputs):
            raise ValueError('Threshold exceeds gate inputs')
        return self

class Maintenance(StrictModel):
    component: str
    begin_hours: float=Field(ge=0,le=100000)
    duration_hours: float=Field(gt=0,le=100000)

class ReliabilityModel(StrictModel):
    title: str=Field(default='Reliability model',min_length=1,max_length=100)
    components: list[Component]=Field(min_length=1,max_length=18)
    common_causes: list[Cause]=Field(default_factory=list,max_length=8)
    gates: list[Gate]=Field(min_length=1,max_length=24)
    output: str
    mission_hours: float=Field(default=100,gt=0,le=100000)
    availability_target: float=Field(default=.999,ge=0,le=1)
    seed: int=Field(default=42,ge=0,le=2147483647)
    samples: int=Field(default=5000,ge=100,le=30000)
    maintenance: list[Maintenance]=Field(default_factory=list,max_length=50)

    @model_validator(mode='after')
    def graph(self):
        components={x.name:x for x in self.components}
        gates={x.name:x for x in self.gates}
        causes={x.name:x for x in self.common_causes}
        if len(components)!=len(self.components) or len(gates)!=len(self.gates) or len(causes)!=len(self.common_causes):
            raise ValueError('Names must be unique in each collection')
        if set(components)&set(gates) or set(causes)&(set(components)|set(gates)):
            raise ValueError('Component, gate and cause names must be distinct')
        if self.output not in gates:
            raise ValueError('Output must reference a gate')
        for cause in causes.values():
            if len(set(cause.members))!=len(cause.members) or not set(cause.members)<=set(components):
                raise ValueError('Common cause references duplicate or unknown components')
        visiting=set()
        done=set(components)
        def visit(name):
            if name in done:
                return
            if name in visiting:
                raise ValueError('Cycle in reliability graph')
            if name not in gates:
                raise ValueError(f'Unknown input {name}')
            visiting.add(name)
            for input_name in gates[name].inputs:
                visit(input_name)
            visiting.remove(name)
            done.add(name)
        for gate in gates:
            visit(gate)
        for job in self.maintenance:
            if job.component not in components or job.begin_hours>=self.mission_hours:
                raise ValueError('Invalid maintenance window')
        expected=self.mission_hours*sum(x.failure_rate+x.repair_rate for x in [*self.components,*self.common_causes])
        if expected>100000:
            raise ValueError('Mission duration and transition rates exceed event budget')
        return self

def example():
    return ReliabilityModel(
        title='Redundant service with shared power',
        components=[
            Component(name='edge-a',failure_rate=.001,repair_rate=.3),
            Component(name='edge-b',failure_rate=.001,repair_rate=.3),
            Component(name='database-a',failure_rate=.0005,repair_rate=.1),
            Component(name='database-b',failure_rate=.0005,repair_rate=.1),
            Component(name='database-c',failure_rate=.0005,repair_rate=.1),
            Component(name='network',failure_rate=.0002,repair_rate=.4),
        ],
        common_causes=[
            Cause(name='power',members=['database-a','database-b'],failure_rate=.0002,repair_rate=.2)
        ],
        gates=[
            Gate(name='edge',kind='any',inputs=['edge-a','edge-b']),
            Gate(name='database',kind='threshold',inputs=['database-a','database-b','database-c'],threshold=2),
            Gate(name='system',kind='all',inputs=['edge','database','network']),
        ],
        output='system',
        mission_hours=1000,
        maintenance=[Maintenance(component='database-c',begin_hours=400,duration_hours=5)],
    )
