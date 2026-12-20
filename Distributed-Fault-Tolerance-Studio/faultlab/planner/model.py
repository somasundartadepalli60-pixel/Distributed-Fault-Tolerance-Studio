"""Validated experiment plans and capacity search bounds."""
from pydantic import Field, model_validator
from faultlab.model import StrictModel
from faultlab.eventlab.model import EventExperiment

class Candidate(StrictModel):
    name: str=Field(min_length=1,max_length=80)
    workers: dict[str,int]=Field(default_factory=dict,max_length=12)
    replicas: dict[str,int]=Field(default_factory=dict,max_length=12)
    queue_limits: dict[str,int]=Field(default_factory=dict,max_length=12)
    retry_attempts: int | None=Field(default=None,ge=1,le=5)
    fixed_size: bool=False
    hourly_replica_cost: float=Field(default=.1,ge=0,le=100)
    hourly_worker_cost: float=Field(default=.02,ge=0,le=100)

class Objective(StrictModel):
    min_availability: float=Field(default=.95,ge=0,le=1)
    min_slo: float=Field(default=.9,ge=0,le=1)
    max_p95_ms: float=Field(default=180,gt=0,le=100000)
    max_cost_hour: float=Field(default=10,gt=0,le=100000)
    min_completed: int=Field(default=1,ge=1,le=6000)

class Plan(StrictModel):
    experiment: EventExperiment
    candidates: list[Candidate]=Field(min_length=1,max_length=8)
    load_factors: list[float]=Field(min_length=1,max_length=5)
    seeds: list[int]=Field(min_length=1,max_length=5)
    objectives: Objective=Field(default_factory=Objective)

    @model_validator(mode='after')
    def validate_plan(self):
        names={s.name for s in self.experiment.services}
        if len({c.name for c in self.candidates})!=len(self.candidates):
            raise ValueError('Candidate names must be distinct')
        if len(set(self.load_factors))!=len(self.load_factors) or any(not .25<=factor<=3 for factor in self.load_factors):
            raise ValueError('Load factors must be unique and within .25–3')
        if len(set(self.seeds))!=len(self.seeds) or any(not 0<=seed<=2147483647 for seed in self.seeds):
            raise ValueError('Seeds must be unique non-negative 32-bit integers')
        if len(self.candidates)*len(self.load_factors)*len(self.seeds)>40:
            raise ValueError('Plan exceeds 40 simulation runs')
        for candidate in self.candidates:
            for mapping,lo,hi in ((candidate.workers,1,24),(candidate.replicas,1,8),(candidate.queue_limits,0,250)):
                if not set(mapping)<=names:
                    raise ValueError('Candidate references unknown service')
                if any(not lo<=value<=hi for value in mapping.values()):
                    raise ValueError('Candidate setting outside supported bounds')
        for factor in self.load_factors:
            counts=[max(1,round(flow.requests*factor)) for flow in self.experiment.workload]
            if max(counts)>3000 or sum(counts)>6000:
                raise ValueError('Scaled workload exceeds request limits')
        if len(self.candidates)*len(self.seeds)*sum(
                sum(max(1,round(flow.requests*factor)) for flow in self.experiment.workload)
                for factor in self.load_factors)>50000:
            raise ValueError('Plan exceeds 50000 total planned requests')
        return self

def example():
    from faultlab.eventlab.model import example as event_example
    return Plan(
        experiment=event_example(),
        candidates=[
            Candidate(name='Current policy'),
            Candidate(name='More checkout workers',workers={'checkout':4}),
            Candidate(name='Fixed capacity',replicas={'checkout':5,'catalog':3},fixed_size=True),
            Candidate(name='Limited retries',retry_attempts=1,queue_limits={'checkout':5}),
        ],
        load_factors=[.75,1.25],
        seeds=[17,19],
        objectives=Objective(min_availability=.8,min_slo=.7,max_p95_ms=180),
    )
