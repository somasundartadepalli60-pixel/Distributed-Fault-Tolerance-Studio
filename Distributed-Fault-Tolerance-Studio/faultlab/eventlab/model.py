"""Configuration for the discrete-event service resilience laboratory."""
from typing import Literal
from pydantic import Field, model_validator
from faultlab.model import StrictModel

class QueuePolicy(StrictModel):
    limit: int = Field(default=25, ge=0, le=250)
    discipline: Literal['fifo','priority'] = 'fifo'

class BreakerPolicy(StrictModel):
    threshold: int = Field(default=4, ge=1, le=100)
    cooldown: int = Field(default=150, ge=1, le=100000)
    enabled: bool = True

class RetryPolicy(StrictModel):
    attempts: int = Field(default=3, ge=1, le=5)
    delay: int = Field(default=20, ge=0, le=10000)
    multiplier: int = Field(default=2, ge=1, le=4)
    jitter: int = Field(default=10, ge=0, le=10000)
    retryable: list[Literal['offline','timeout','queue_full','breaker_open','service_error','network']] = Field(
        default_factory=lambda: ['offline','timeout','queue_full','breaker_open','service_error','network']
    )

class ServicePolicy(StrictModel):
    name: str = Field(min_length=1, max_length=30, pattern=r'^[A-Za-z0-9_-]+$')
    workers: int = Field(default=2, ge=1, le=24)
    processing_ms: int = Field(default=30, ge=1, le=10000)
    jitter_ms: int = Field(default=10, ge=0, le=10000)
    network_ms: int = Field(default=5, ge=0, le=10000)
    error_probability: float = Field(default=0.01, ge=0, le=1)
    queue: QueuePolicy = Field(default_factory=QueuePolicy)
    breaker: BreakerPolicy = Field(default_factory=BreakerPolicy)
    min_replicas: int = Field(default=1, ge=1, le=8)
    max_replicas: int = Field(default=3, ge=1, le=8)
    initial_replicas: int = Field(default=2, ge=1, le=8)
    autoscale: bool = True
    scale_interval: int = Field(default=200, ge=10, le=100000)
    scale_up_threshold: float = Field(default=0.8, ge=0.1, le=1)
    scale_down_threshold: float = Field(default=0.2, ge=0, le=0.9)
    provisioning_ms: int = Field(default=60, ge=1, le=100000)
    scale_down_cooldown: int = Field(default=400, ge=10, le=100000)
    regions: list[str] = Field(default_factory=lambda: ['east','west'], min_length=1,max_length=8)

    @model_validator(mode='after')
    def bounds(self):
        if not self.min_replicas<=self.initial_replicas<=self.max_replicas:
            raise ValueError('Initial replica count must lie inside scaling bounds')
        if self.scale_down_threshold>=self.scale_up_threshold:
            raise ValueError('Scaling thresholds must not overlap')
        if not all(r and len(r)<=30 for r in self.regions):
            raise ValueError('Invalid region label')
        if len(set(self.regions))!=len(self.regions):
            raise ValueError('Region labels must be unique')
        return self

class Workload(StrictModel):
    name: str = Field(min_length=1,max_length=50)
    service: str
    region: str = Field(min_length=1,max_length=30)
    requests: int = Field(default=100,ge=1,le=3000)
    start_ms: int = Field(default=0,ge=0,le=100000)
    interval_ms: int = Field(default=20,ge=1,le=10000)
    pattern: Literal['steady','burst','poisson'] = 'steady'
    priority: int = Field(default=0,ge=0,le=10)
    timeout_ms: int = Field(default=100,ge=1,le=100000)
    deadline_ms: int = Field(default=400,ge=1,le=100000)
    slo_ms: int = Field(default=180,ge=1,le=100000)
    retry: RetryPolicy = Field(default_factory=RetryPolicy)

class Injection(StrictModel):
    time_ms: int = Field(ge=0,le=100000)
    kind: Literal['region_down','region_up','replica_down','replica_up','latency','errors','reset']
    target: str = Field(min_length=1,max_length=60)
    value: float | None = None

    @model_validator(mode='after')
    def value_required(self):
        if self.kind=='latency' and (self.value is None or not 0<=self.value<=10000 or int(self.value)!=self.value):
            raise ValueError('Latency override requires an integer from 0 to 10000')
        if self.kind=='errors' and (self.value is None or not 0<=self.value<=1):
            raise ValueError('Error probability must be 0–1')
        if self.kind not in ('latency','errors') and self.value is not None:
            raise ValueError('Fault value is not applicable')
        return self

class EventExperiment(StrictModel):
    title: str = Field(default='Service resilience experiment',min_length=1,max_length=100)
    duration_ms: int = Field(default=3000,ge=100,le=100000)
    seed: int = Field(default=17,ge=0,le=2147483647)
    services: list[ServicePolicy] = Field(min_length=1,max_length=12)
    workload: list[Workload] = Field(min_length=1,max_length=12)
    injections: list[Injection] = Field(default_factory=list,max_length=60)
    routing: Literal['nearest','least_loaded','round_robin'] = 'least_loaded'
    cross_region: bool = True
    sample_interval: int = Field(default=100,ge=10,le=10000)
    availability_target: float = Field(default=0.99,ge=0,le=1)

    @model_validator(mode='after')
    def references(self):
        services={s.name:s for s in self.services}
        if len(services)!=len(self.services):
            raise ValueError('Duplicate service names')
        if sum(w.requests for w in self.workload)>6000:
            raise ValueError('At most 6000 requests per experiment')
        if self.duration_ms//self.sample_interval>2000:
            raise ValueError('Too many samples')
        if sum(self.duration_ms//s.scale_interval for s in self.services if s.autoscale)>3000:
            raise ValueError('Too many autoscaling checks')
        regions={region for s in self.services for region in s.regions}
        for workload in self.workload:
            if workload.service not in services:
                raise ValueError('Workload references unknown service')
            if workload.start_ms>=self.duration_ms:
                raise ValueError('Workload starts after experiment')
        for event in self.injections:
            if event.time_ms>=self.duration_ms:
                raise ValueError('Fault occurs after experiment')
            if event.kind.startswith('region_'):
                if event.target not in regions:
                    raise ValueError('Unknown fault region')
            elif event.kind.startswith('replica_'):
                if ':' not in event.target:
                    raise ValueError('Replica target must be service:number')
                service,number=event.target.rsplit(':',1)
                if service not in services or not number.isdigit() or not 1<=int(number)<=services[service].initial_replicas:
                    raise ValueError('Unknown initial replica')
            elif event.target not in services:
                raise ValueError('Unknown fault service')
        return self

def example():
    return EventExperiment(
        title='Regional outage with burst load',
        duration_ms=3000,
        seed=19,
        services=[
            ServicePolicy(
                name='checkout',
                workers=2,
                processing_ms=35,
                initial_replicas=2,
                max_replicas=5,
                queue=QueuePolicy(limit=10,discipline='priority'),
            ),
            ServicePolicy(
                name='catalog',
                workers=2,
                processing_ms=15,
                initial_replicas=2,
                max_replicas=4,
            ),
        ],
        workload=[
            Workload(name='orders',service='checkout',region='east',requests=180,interval_ms=10,pattern='burst',priority=5),
            Workload(name='browse',service='catalog',region='west',requests=110,interval_ms=15,pattern='steady'),
        ],
        injections=[
            Injection(time_ms=500,kind='region_down',target='east'),
            Injection(time_ms=1300,kind='region_up',target='east'),
            Injection(time_ms=1500,kind='latency',target='catalog',value=100),
            Injection(time_ms=1900,kind='reset',target='catalog'),
        ]
    )
