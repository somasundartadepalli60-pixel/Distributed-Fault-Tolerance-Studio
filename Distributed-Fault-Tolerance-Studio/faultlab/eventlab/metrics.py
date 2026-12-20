"""Trace summaries and comparison data, separate from event execution."""
from collections import Counter, defaultdict
from statistics import mean
from math import ceil

def percentile(values,p):
    if not values:
        return 0
    values=sorted(values)
    return values[max(0,ceil(p*len(values))-1)]

def aggregate(requests,attempts,config,horizon):
    totals=Counter()
    reasons=Counter()
    by_flow=defaultdict(list)
    for request in requests:
        totals['arrived']+=1
        by_flow[request.flow.name].append(request)
        if not request.finished:
            totals['pending']+=1
            continue
        if request.terminal=='success':
            totals['completed']+=1
            if request.end-request.arrival<=request.flow.slo_ms:
                totals['within_slo']+=1
        else:
            totals['failed']+=1
            reasons[request.terminal]+=1
    times=[r.end-r.arrival for r in requests if r.terminal=='success']
    arrived=totals['arrived']
    budget=arrived*(1-config.availability_target)
    summary={k:totals[k] for k in ('arrived','completed','failed','pending','within_slo')}
    summary.update(
        availability=round(totals['completed']/arrived,6) if arrived else 1.0,
        slo_success=round(totals['within_slo']/arrived,6) if arrived else 1.0,
        p50_ms=percentile(times,.50),
        p95_ms=percentile(times,.95),
        p99_ms=percentile(times,.99),
        mean_ms=round(mean(times),2) if times else 0,
        throughput_per_second=round(totals['completed']*1000/horizon,3),
        remaining_error_budget=round(budget-totals['failed']-totals['pending'],3),
        attempts=sum(attempts.values()),
        retry_attempts=sum(max(0,r.attempts-1) for r in requests),
        failure_reasons=dict(reasons),
        attempt_outcomes=dict(attempts),
    )
    flows=[]
    for name,rows in by_flow.items():
        successes=[r for r in rows if r.terminal=='success']
        latencies=[r.end-r.arrival for r in successes]
        flows.append({
            'name':name,
            'arrived':len(rows),
            'completed':len(successes),
            'failed':sum(r.finished and r.terminal!='success' for r in rows),
            'pending':sum(not r.finished for r in rows),
            'p95_ms':percentile(latencies,.95),
            'within_slo':sum(r.end-r.arrival<=r.flow.slo_ms for r in successes),
        })
    return summary,flows

def trace_samples(requests,limit=250):
    ordered=sorted(requests,key=lambda r:(r.terminal=='success',r.ident))
    return [
        {
            'id':r.ident,
            'flow':r.flow.name,
            'service':r.flow.service,
            'arrival':r.arrival,
            'end':r.end if r.finished else None,
            'status':r.terminal or 'pending',
            'attempts':r.attempts,
            'events':r.trace,
        }
        for r in ordered[:limit]
    ]

def compare_results(results):
    keys=(
        'availability','slo_success','p95_ms','p99_ms','throughput_per_second',
        'completed','failed','pending','remaining_error_budget','retry_attempts',
    )
    return {
        'policies':[r['configuration']['routing'] for r in results],
        'metrics':[
            {'metric':key,'values':[r['summary'][key] for r in results],
             'difference_from_first':[round(r['summary'][key]-results[0]['summary'][key],6) for r in results]}
            for key in keys
        ],
    }
