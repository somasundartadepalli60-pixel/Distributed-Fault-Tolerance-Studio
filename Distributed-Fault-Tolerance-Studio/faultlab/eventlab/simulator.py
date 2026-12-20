"""Discrete-event queueing, failover, circuit breaker and autoscaling lab."""
from collections import Counter
from math import ceil
import random

from .core import Clock
from .metrics import aggregate, trace_samples, compare_results
from .model import EventExperiment
from .runtime import Request, Attempt, ServiceState

class EventSimulator:
    def __init__(self,config):
        self.config=config
        self.clock=Clock()
        self.rng=random.Random(config.seed)
        self.arrival_rng=random.Random(config.seed ^ 0x4523)
        self.services={p.name:ServiceState(p) for p in config.services}
        self.down_regions=set()
        self.requests=[]
        self.attempt_outcomes=Counter()
        self.events=[]
        self.snapshots=[]
        self.next_id=0

    def note(self,kind,**detail):
        if len(self.events)<4000:
            self.events.append({'time_ms':self.clock.now,'kind':kind,**detail})

    def plan(self):
        for flow in self.config.workload:
            time=flow.start_ms
            for i in range(flow.requests):
                if time>=self.config.duration_ms:
                    break
                self.clock.schedule(time,self.arrive,flow,order=3)
                if flow.pattern=='steady':
                    time+=flow.interval_ms
                elif flow.pattern=='poisson':
                    time+=max(1,round(self.arrival_rng.expovariate(1/flow.interval_ms)))
                else:
                    time+=max(1,flow.interval_ms//4) if i%20<10 else flow.interval_ms*2
        for event in self.config.injections:
            self.clock.schedule(event.time_ms,self.inject,event,order=0)
        for service in self.services.values():
            if service.policy.autoscale:
                self.clock.schedule(service.policy.scale_interval,self.scale,service,order=8)
        for time in range(0,self.config.duration_ms+1,self.config.sample_interval):
            self.clock.schedule(time,self.sample,order=20)
        if self.config.duration_ms%self.config.sample_interval:
            self.clock.schedule(self.config.duration_ms,self.sample,order=20)

    def arrive(self,flow):
        self.next_id+=1
        request=Request(self.next_id,flow,self.clock.now)
        self.requests.append(request)
        self.clock.schedule(request.arrival+flow.deadline_ms,self.deadline,request,order=1)
        self.dispatch(request)

    def eligible(self,service,region):
        replicas=[r for r in service.live if r.up and r.region not in self.down_regions]
        if not self.config.cross_region:
            replicas=[r for r in replicas if r.region==region]
        return replicas

    def choose(self,service,region):
        online=self.eligible(service,region)
        if not online:
            return None,'network'
        available=[r for r in online if r.breaker.can_try(self.clock.now)]
        if not available:
            return None,'breaker_open'
        available=[r for r in available if r.free_workers>0 or len(r.queue)<r.policy.queue.limit]
        if not available:
            return None,'queue_full'
        if self.config.routing=='nearest':
            result=min(available,key=lambda r:(r.region!=region,len(r.active)+len(r.queue),r.name))
        elif self.config.routing=='least_loaded':
            result=min(available,key=lambda r:(len(r.active)+len(r.queue),r.region!=region,r.name))
        else:
            ordered=sorted(available,key=lambda r:r.name)
            result=ordered[service.rr%len(ordered)]
            service.rr+=1
        return result,''

    def dispatch(self,request):
        if request.finished:
            return
        if self.clock.now>=request.arrival+request.flow.deadline_ms:
            self.finish_request(request,'deadline')
            return
        request.attempts+=1
        attempt=Attempt(request,request.attempts,self.clock.now)
        service=self.services[request.flow.service]
        replica,reason=self.choose(service,request.flow.region)
        if replica is None:
            self.finish_attempt(attempt,reason)
            return
        if not replica.breaker.acquire(self.clock.now):
            self.finish_attempt(attempt,'breaker_open')
            return
        attempt.replica=replica
        request.trace.append({'time_ms':self.clock.now,'event':'dispatch','replica':replica.name,'attempt':attempt.number})
        # Timeouts include queueing and network transfer.
        self.clock.schedule(self.clock.now+request.flow.timeout_ms,self.timeout,attempt,order=2)
        if replica.free_workers>0:
            self.begin(attempt)
        elif replica.queue.add(attempt,request.flow.priority):
            attempt.stage='queued'
            request.trace.append({'time_ms':self.clock.now,'event':'queued','replica':replica.name})
        else:
            self.finish_attempt(attempt,'queue_full')

    def begin(self,attempt):
        replica=attempt.replica
        if attempt.finished or attempt.request.finished:
            return
        if not replica.up or replica.retired or replica.region in self.down_regions:
            self.finish_attempt(attempt,'offline')
            return
        replica.start(attempt,self.clock.now)
        service=self.services[attempt.request.flow.service]
        policy=service.policy
        latency=(policy.processing_ms if service.latency_override is None else service.latency_override)
        latency+=self.rng.randint(0,policy.jitter_ms)
        network=policy.network_ms*(1 if replica.region==attempt.request.flow.region else 3)
        duration=max(1,latency+2*network)
        probability=policy.error_probability if service.error_override is None else service.error_override
        succeeds=self.rng.random()>=probability
        attempt.request.trace.append({'time_ms':self.clock.now,'event':'processing','replica':replica.name})
        self.clock.after(duration,self.complete,attempt,succeeds,order=4)

    def complete(self,attempt,succeeds):
        if attempt.finished:
            return
        if attempt.request.finished:
            self.finish_attempt(attempt,'deadline')
        else:
            self.finish_attempt(attempt,'success' if succeeds else 'service_error')

    def timeout(self,attempt):
        if not attempt.finished:
            self.finish_attempt(attempt,'timeout')

    def deadline(self,request):
        if request.finished:
            return
        self.finish_request(request,'deadline')
        for service in self.services.values():
            for replica in service.live:
                running=replica.active.get(request.ident)
                if running:
                    self.finish_attempt(running,'deadline')
                    return
                for attempt in list(replica.queue.entries.values()):
                    if attempt.request is request:
                        self.finish_attempt(attempt,'deadline')
                        return

    def finish_request(self,request,reason):
        if request.finished:
            return
        request.finished=True
        request.terminal=reason
        request.end=self.clock.now
        request.trace.append({'time_ms':self.clock.now,'event':'terminal','reason':reason})

    def finish_attempt(self,attempt,reason):
        if attempt.finished:
            return
        attempt.finished=True
        request=attempt.request
        self.attempt_outcomes[reason]+=1
        replica=attempt.replica
        if replica is not None:
            if attempt.stage=='running':
                replica.release(attempt,self.clock.now)
            elif attempt.stage=='queued':
                replica.queue.remove(attempt)
            if reason=='success':
                replica.completed+=1
                replica.breaker.success()
            else:
                replica.failed+=1
                replica.breaker.fail(self.clock.now)
        request.trace.append({'time_ms':self.clock.now,'event':'attempt_end','attempt':attempt.number,'reason':reason})
        if not request.finished:
            if reason=='success':
                self.finish_request(request,'success')
            else:
                policy=request.flow.retry
                if reason in policy.retryable and request.attempts<policy.attempts:
                    backoff=policy.delay*policy.multiplier**(request.attempts-1)
                    delay=backoff+self.rng.randint(0,policy.jitter)
                    if self.clock.now+delay<request.arrival+request.flow.deadline_ms:
                        self.clock.after(delay,self.dispatch,request,order=5)
                    else:
                        self.finish_request(request,reason)
                else:
                    self.finish_request(request,reason)
        if replica is not None:
            self.pump(replica)

    def pump(self,replica):
        if not replica.up or replica.retired or replica.region in self.down_regions:
            return
        while replica.free_workers>0 and len(replica.queue):
            attempt=replica.queue.pop()
            if attempt is None:
                return
            self.begin(attempt)

    def interrupt(self,replica):
        attempts=list(replica.active.values())+replica.queue.drain()
        for attempt in attempts:
            self.finish_attempt(attempt,'offline')

    def inject(self,event):
        if event.kind=='region_down':
            self.down_regions.add(event.target)
            for service in self.services.values():
                for replica in service.live:
                    if replica.region==event.target:
                        self.interrupt(replica)
        elif event.kind=='region_up':
            self.down_regions.discard(event.target)
        elif event.kind.startswith('replica_'):
            service=self.services[event.target.split(':')[0]]
            replica=service.find(event.target)
            if replica is not None:
                replica.up=event.kind=='replica_up'
                if not replica.up:
                    self.interrupt(replica)
        else:
            service=self.services[event.target]
            if event.kind=='latency':
                service.latency_override=int(event.value)
            elif event.kind=='errors':
                service.error_override=event.value
            else:
                service.latency_override=None
                service.error_override=None
        self.note('fault',fault=event.kind,target=event.target,value=event.value)

    def scale(self,service):
        policy=service.policy
        live=service.live
        ready=[r for r in live if r.up and r.region not in self.down_regions]
        capacity=sum(r.policy.workers for r in ready)
        busy=sum(len(r.active) for r in ready)
        queued=sum(len(r.queue) for r in ready)
        load=(busy+queued)/max(1,capacity)
        if (load>=policy.scale_up_threshold or not ready) and len(live)+service.pending<policy.max_replicas:
            service.pending+=1
            service.last_scale=self.clock.now
            self.clock.after(policy.provisioning_ms,self.provision,service,order=1)
            self.note('scale_requested',service=policy.name,load=round(load,3))
        elif (load<=policy.scale_down_threshold and len(live)>policy.min_replicas
              and not service.pending and self.clock.now-service.last_scale>=policy.scale_down_cooldown):
            idle=[r for r in live if not r.active and not len(r.queue)]
            if idle:
                selected=max(idle,key=lambda r:r.name)
                selected.retired=True
                selected.update_area(self.clock.now)
                service.last_scale=self.clock.now
                self.note('scale_down',service=policy.name,replica=selected.name)
        self.clock.after(policy.scale_interval,self.scale,service,order=8)

    def provision(self,service):
        service.pending-=1
        replica=service.add_replica()
        self.note('scale_up',service=service.policy.name,replica=replica.name,region=replica.region)

    def sample(self):
        snapshot={
            'time_ms':self.clock.now,
            'arrived':len(self.requests),
            'completed':sum(r.terminal=='success' for r in self.requests),
            'failed':sum(r.finished and r.terminal!='success' for r in self.requests),
            'down_regions':sorted(self.down_regions),
            'services':[],
        }
        for service in self.services.values():
            item={
                'service':service.policy.name,
                'replicas':len(service.live),
                'online':len([r for r in service.live if r.up and r.region not in self.down_regions]),
                'active':sum(len(r.active) for r in service.live),
                'queued':sum(len(r.queue) for r in service.live),
                'pending_replicas':service.pending,
                'breakers_open':sum(r.breaker.state.value=='open' for r in service.live),
            }
            snapshot['services'].append(item)
        self.snapshots.append(snapshot)

    def run(self):
        self.plan()
        self.clock.run(self.config.duration_ms)
        summary,flows=aggregate(self.requests,self.attempt_outcomes,self.config,self.config.duration_ms)
        summary['events_processed']=self.clock.processed
        summary['autoscale_up']=sum(e['kind']=='scale_up' for e in self.events)
        summary['autoscale_down']=sum(e['kind']=='scale_down' for e in self.events)
        replicas=[]
        for service in self.services.values():
            for r in service.replicas:
                record=r.snapshot(self.clock.now)
                record['online']=record['online'] and r.region not in self.down_regions
                record['service']=service.policy.name
                record['breaker_transitions']=dict(r.breaker.transitions)
                replicas.append(record)
        return {
            'configuration':self.config.model_dump(mode='json'),
            'summary':summary,
            'flows':flows,
            'replicas':replicas,
            'timeline':self.snapshots,
            'events':self.events,
            'traces':trace_samples(self.requests),
        }

def simulate(config):
    if not isinstance(config,EventExperiment):
        config=EventExperiment.model_validate(config)
    return EventSimulator(config).run()

def compare(config):
    if not isinstance(config,EventExperiment):
        config=EventExperiment.model_validate(config)
    results=[simulate(config.model_copy(update={'routing':policy})) for policy in ('nearest','least_loaded','round_robin')]
    return compare_results(results)
