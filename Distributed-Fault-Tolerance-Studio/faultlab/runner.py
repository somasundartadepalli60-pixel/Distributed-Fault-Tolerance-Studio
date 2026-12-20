"""Dependency-aware request routing and finite replica capacity simulation."""
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from math import ceil, inf
import random

from .model import Experiment
from .topology import Network

@dataclass
class Outcome:
    ok: bool
    latency: int = 0
    reason: str = ''
    route: list = field(default_factory=list)

class Simulator:
    def __init__(self, config:Experiment):
        self.config=config
        self.network=Network(config)
        self.services={item.name:item for item in config.services}
        self.replicas=defaultdict(list)
        for replica in config.replicas:
            self.replicas[replica.service].append(replica)
        self.faults=defaultdict(list)
        for fault in config.faults:
            self.faults[fault.tick].append(fault)
        self.rng=random.Random(config.seed)
        self.fault_rng=random.Random(config.seed ^ 0x1F32A)
        self.used=Counter()
        self.round_robin=Counter()
        self.counts=Counter()
        self.reasons=Counter()
        self.service_calls=Counter()
        self.service_failures=Counter()
        self.latencies=[]
        self.timeline=[]
        self.samples=[]
        self.replica_requests=Counter()
        self.call_budget=0

    def candidates(self,service,origin,excluded):
        reachable=[]
        for replica in self.replicas[service]:
            distance=self.network.distance(origin,replica.location)
            if (replica.name not in excluded and self.network.replica_online(replica.name)
                    and distance!=inf):
                reachable.append((replica,distance))
        return reachable

    def order(self,service,options):
        if self.config.routing=='nearest':
            return sorted(options,key=lambda item:(item[1],self.used[item[0].name],item[0].name))
        if self.config.routing=='least_load':
            return sorted(options,key=lambda item:(self.used[item[0].name]/item[0].capacity,item[1],item[0].name))
        options=sorted(options,key=lambda item:item[0].name)
        if options:
            offset=self.round_robin[service]%len(options)
            self.round_robin[service]+=1
            return options[offset:]+options[:offset]
        return options

    def call(self,name,origin,write):
        self.service_calls[name]+=1
        if self.call_budget<=0:
            self.service_failures[name]+=1
            return Outcome(False,reason=f"{name}:work_limit")
        self.call_budget-=1
        service=self.services[name]
        if write and service.readonly:
            self.service_failures[name]+=1
            return Outcome(False,reason=f'{name}:read_only')
        excluded=set()
        latency=0
        reason=f'{name}:unreachable'
        route=[]
        for attempt in range(self.config.retries+1):
            if attempt:
                latency+=self.config.retry_delay
            candidates=self.candidates(name,origin,excluded)
            if not candidates:
                break
            selected=None
            for replica,distance in self.order(name,candidates):
                if self.used[replica.name]<replica.capacity:
                    selected=(replica,distance)
                    break
            if selected is None:
                reason=f'{name}:capacity'
                break
            replica,distance=selected
            excluded.add(replica.name)
            latency+=2*distance+replica.latency
            self.used[replica.name]+=1
            self.replica_requests[replica.name]+=1
            route.append(replica.name)
            # Quorum is evaluated from the serving replica, not the caller.
            peers=self.candidates(name,replica.location,{replica.name})
            if write and len(peers)+1<service.quorum:
                reason=f'{name}:quorum'
                continue
            if write:
                eligible=[(peer,delay) for peer,delay in peers if self.used[peer.name]<peer.capacity]
                needed=service.quorum-1
                if len(eligible)<needed:
                    reason=f'{name}:quorum_capacity'
                    continue
                selected_peers=sorted(eligible,key=lambda x:(x[1],x[0].name))[:needed]
                for peer,delay in selected_peers:
                    self.used[peer.name]+=1
                    self.replica_requests[peer.name]+=1
                    route.append(peer.name)
                latency+=max((2*delay+peer.latency for peer,delay in selected_peers),default=0)
            failed=False
            for dependency in service.dependencies:
                downstream=self.call(dependency,replica.location,write)
                latency+=downstream.latency
                route.extend(downstream.route)
                if not downstream.ok:
                    reason=downstream.reason
                    failed=True
                    break
            if not failed:
                return Outcome(True,latency,route=route)
            # Retry another eligible replica; consumed work is never refunded.
        self.service_failures[name]+=1
        return Outcome(False,latency,reason,route)

    def arrivals(self,flow,tick):
        if flow.pattern=='steady':
            return flow.requests
        if flow.pattern=='burst':
            return flow.requests*2 if tick%10 in (4,5,6) else flow.requests
        if flow.pattern=='ramp':
            return ceil(flow.requests*tick/self.config.ticks)
        return self.rng.randrange(flow.requests*2+1)

    def step(self,tick):
        events=self.network.update(self.fault_rng,self.faults[tick])
        self.used.clear()
        totals=Counter()
        reasons=Counter()
        tick_latencies=[]
        for flow in self.config.traffic:
            for _ in range(self.arrivals(flow,tick)):
                write=self.rng.randrange(100)<flow.write_percent
                self.call_budget=128
                result=self.call(flow.entry,flow.origin,write)
                totals['requests']+=1
                totals['writes' if write else 'reads']+=1
                if result.ok:
                    totals['completed']+=1
                    tick_latencies.append(result.latency)
                    if result.latency<=flow.slo_ms:
                        totals['within_slo']+=1
                    else:
                        totals['slow']+=1
                else:
                    totals['failed']+=1
                    reasons[result.reason]+=1
                if len(self.samples)<300 and (not result.ok or totals['requests']==1):
                    self.samples.append({
                        'tick':tick,'entry':flow.entry,'origin':flow.origin,'write':write,
                        'ok':result.ok,'latency':result.latency,'reason':result.reason,
                        'route':result.route,
                    })
        self.counts.update(totals)
        self.reasons.update(reasons)
        self.latencies.extend(tick_latencies)
        snapshot=self.network.snapshot()
        self.timeline.append({
            'tick':tick,**{key:totals[key] for key in ('requests','completed','failed','within_slo','slow','reads','writes')},
            'mean_latency':round(sum(tick_latencies)/len(tick_latencies),2) if tick_latencies else 0,
            'reasons':dict(reasons),'events':events,
            'replica_load':{r.name:self.used[r.name] for r in self.config.replicas},
            **snapshot,
        })

    def run(self):
        for tick in range(1,self.config.ticks+1):
            self.step(tick)
        from .report import summarize
        return {
            'configuration':self.config.model_dump(mode='json'),
            'summary':summarize(self),
            'timeline':self.timeline,
            'samples':self.samples,
            'services':[
                {'service':name,'calls':self.service_calls[name],'failures':self.service_failures[name]}
                for name in self.services
            ],
            'replicas':[
                {'replica':replica.name,'requests':self.replica_requests[replica.name],
                 'capacity_per_tick':replica.capacity,'location':replica.location}
                for replica in self.config.replicas
            ],
        }

def run_topology(config):
    if not isinstance(config,Experiment):
        config=Experiment.model_validate(config)
    return Simulator(config).run()
