"""Runtime state objects with bounded queues and independent circuit breakers."""
from collections import deque, Counter
from dataclasses import dataclass, field
from enum import Enum
from heapq import heappop, heappush
from itertools import count

class BreakerState(str,Enum):
    CLOSED='closed'
    OPEN='open'
    HALF_OPEN='half_open'

class CircuitBreaker:
    def __init__(self,policy):
        self.policy=policy
        self.state=BreakerState.CLOSED
        self.failures=0
        self.until=0
        self.probe=False
        self.transitions=Counter()

    def can_try(self,now):
        if not self.policy.enabled:
            return True
        if self.state==BreakerState.OPEN:
            return now>=self.until
        return self.state!=BreakerState.HALF_OPEN or not self.probe

    def acquire(self,now):
        if not self.can_try(now):
            return False
        if not self.policy.enabled:
            return True
        if self.state==BreakerState.OPEN:
            self.state=BreakerState.HALF_OPEN
            self.transitions['half_open']+=1
        if self.state==BreakerState.HALF_OPEN:
            self.probe=True
        return True

    def success(self):
        if not self.policy.enabled:
            return
        if self.state==BreakerState.HALF_OPEN:
            self.transitions['closed']+=1
            self.state=BreakerState.CLOSED
        self.failures=0
        self.probe=False

    def fail(self,now):
        if not self.policy.enabled:
            return
        self.failures+=1
        if self.state==BreakerState.HALF_OPEN or self.failures>=self.policy.threshold:
            if self.state!=BreakerState.OPEN:
                self.transitions['open']+=1
            self.state=BreakerState.OPEN
            self.until=now+self.policy.cooldown
        self.probe=False

class WaitingQueue:
    def __init__(self,policy):
        self.policy=policy
        self.entries={}
        self.heap=[]
        self.fifo=deque()
        self.order=count()

    def __len__(self):
        return len(self.entries)

    def add(self,attempt,priority):
        if len(self)>=self.policy.limit:
            return False
        key=next(self.order)
        self.entries[key]=attempt
        if self.policy.discipline=='priority':
            heappush(self.heap,(-priority,key))
        else:
            self.fifo.append(key)
        attempt.queue_key=key
        return True

    def remove(self,attempt):
        if attempt.queue_key is not None:
            self.entries.pop(attempt.queue_key,None)
            attempt.queue_key=None

    def pop(self):
        while self.heap or self.fifo:
            key=heappop(self.heap)[1] if self.policy.discipline=='priority' else self.fifo.popleft()
            attempt=self.entries.pop(key,None)
            if attempt is not None:
                attempt.queue_key=None
                return attempt
        return None

    def drain(self):
        values=list(self.entries.values())
        for attempt in values:
            attempt.queue_key=None
        self.entries.clear()
        self.heap.clear()
        self.fifo.clear()
        return values

@dataclass
class Request:
    ident: int
    flow: object
    arrival: int
    attempts: int=0
    finished: bool=False
    terminal: str=''
    end: int=0
    trace: list=field(default_factory=list)

@dataclass
class Attempt:
    request: Request
    number: int
    begin: int
    replica: object=None
    stage: str='new'
    queue_key: int | None=None
    finished: bool=False

class ReplicaState:
    def __init__(self,name,region,policy):
        self.name=name
        self.region=region
        self.policy=policy
        self.breaker=CircuitBreaker(policy.breaker)
        self.queue=WaitingQueue(policy.queue)
        self.active={}
        self.up=True
        self.retired=False
        self.completed=0
        self.failed=0
        self.busy_area=0
        self.last_change=0

    @property
    def free_workers(self):
        return self.policy.workers-len(self.active)

    def update_area(self,now):
        self.busy_area+=(now-self.last_change)*len(self.active)
        self.last_change=now

    def start(self,attempt,now):
        if self.free_workers<=0:
            raise RuntimeError('Replica worker capacity exceeded')
        self.update_area(now)
        self.active[attempt.request.ident]=attempt
        attempt.stage='running'

    def release(self,attempt,now):
        self.update_area(now)
        if self.active.get(attempt.request.ident) is attempt:
            self.active.pop(attempt.request.ident)

    def snapshot(self,now):
        return {
            'replica': self.name,
            'region': self.region,
            'online': self.up and not self.retired,
            'retired': self.retired,
            'active': len(self.active),
            'queued': len(self.queue),
            'breaker': self.breaker.state.value,
            'breaker_reopens_at': self.breaker.until,
            'completed': self.completed,
            'failed': self.failed,
            'utilization': round((self.busy_area+(now-self.last_change)*len(self.active))/(max(1,now)*self.policy.workers),4),
        }

class ServiceState:
    def __init__(self,policy):
        self.policy=policy
        self.replicas=[]
        self.counter=0
        self.rr=0
        self.pending=0
        self.last_scale=0
        self.latency_override=None
        self.error_override=None
        for _ in range(policy.initial_replicas):
            self.add_replica()

    def add_replica(self):
        self.counter+=1
        region=self.policy.regions[(self.counter-1)%len(self.policy.regions)]
        replica=ReplicaState(f'{self.policy.name}:{self.counter}',region,self.policy)
        self.replicas.append(replica)
        return replica

    @property
    def live(self):
        return [r for r in self.replicas if not r.retired]

    def find(self,name):
        return next((r for r in self.replicas if r.name==name),None)
