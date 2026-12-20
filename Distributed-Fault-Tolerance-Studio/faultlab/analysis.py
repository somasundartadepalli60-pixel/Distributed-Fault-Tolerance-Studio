"""Static resilience diagnostics and bounded multi-seed experiments."""
from collections import Counter
from itertools import combinations
from statistics import mean, stdev
from math import sqrt

from .model import Experiment
from .topology import Network
from .runner import run_topology

def evaluate_cuts(config,max_cut=2):
    """Find minimal location removals that break a reachable service quorum.

    Evaluates each traffic origin separately and excludes the origin from
    tested cuts, so an origin outage does not trivially mask a remote failure.
    """
    network=Network(config)
    locations=sorted(network.locations)
    checks=[]
    services={s.name:s for s in config.services}
    replicas={name:[r for r in config.replicas if r.service==name] for name in services}
    def closure(name):
        visited=set()
        pending=[name]
        while pending:
            current=pending.pop()
            if current not in visited:
                visited.add(current)
                pending.extend(services[current].dependencies)
        return visited
    for flow in config.traffic:
        candidates=[loc for loc in locations if loc!=flow.origin]
        required=closure(flow.entry)
        failed=[]
        minimum=[]
        for count in range(max_cut+1):
            for cut in combinations(candidates,count):
                cutset=set(cut)
                if any(set(previous)<=cutset for previous in minimum):
                    continue
                network.up_locations={loc:loc not in cutset for loc in locations}
                network._paths.clear()
                reachable=network.distances(flow.origin)
                lacking=[]
                for name in sorted(required):
                    actual=sum(r.location in reachable for r in replicas[name])
                    if actual<services[name].quorum:
                        lacking.append({'service':name,'reachable':actual,'required':services[name].quorum})
                if lacking:
                    minimum.append(cut)
                    failed.append({'locations':list(cut),'affected_services':lacking})
        checks.append({'origin':flow.origin,'entry':flow.entry,'minimal_cuts':failed,
                       'tested_cut_size':max_cut,'baseline_quorum_available':not any(not row['locations'] for row in failed)})
    zones={}
    for service in config.services:
        counts=Counter(r.location for r in replicas[service.name])
        zones[service.name]={
            'replicas':sum(counts.values()),
            'locations':len(counts),
            'quorum':service.quorum,
            'largest_failure_domain':max(counts.values(),default=0),
            'replicas_by_location':dict(counts),
            'survives_any_one_location_loss':sum(counts.values())-max(counts.values(),default=0)>=service.quorum,
        }
    return {'traffic':checks,'service_failure_domains':zones}

def confidence_interval(values):
    """Normal approximation to sampling error of the mean, not a safety guarantee."""
    average=mean(values)
    if len(values)<2:
        return {'mean':round(average,6),'lower':None,'upper':None,'samples':len(values)}
    spread=1.96*stdev(values)/sqrt(len(values))
    return {'mean':round(average,6),'lower':round(max(0,average-spread),6),
            'upper':round(min(1,average+spread),6),'samples':len(values)}

def compare_routing(config,seeds):
    """Run identical traffic/fault seeds across routing policies."""
    if not 2<=len(seeds)<=8 or len(set(seeds))!=len(seeds):
        raise ValueError('Provide 2–8 distinct seeds')
    if any(type(seed) is not int or not 0<=seed<=2147483647 for seed in seeds):
        raise ValueError('Invalid seed')
    if config.ticks*sum(flow.requests for flow in config.traffic)*len(seeds)>12000:
        raise ValueError('Study workload is too large; reduce traffic, rounds or seeds')
    policies=[]
    for routing in ('nearest','least_load','round_robin'):
        runs=[]
        for seed in seeds:
            settings=config.model_copy(update={'routing':routing,'seed':seed})
            summary=run_topology(settings)['summary']
            runs.append({'seed':seed,**{key:summary[key] for key in
                 ('availability','slo_success','failed','requests','p95_ms','budget_remaining')}})
        policies.append({
            'routing':routing,'runs':runs,
            'availability':confidence_interval([r['availability'] for r in runs]),
            'slo_success':confidence_interval([r['slo_success'] for r in runs]),
            'mean_p95_ms':round(mean(r['p95_ms'] for r in runs),2),
            'total_failed':sum(r['failed'] for r in runs),
        })
    return {'seeds':seeds,'policies':policies,
            'method':'Same deterministic seed per policy; normal-approximation sampling interval, not a production estimate.'}
