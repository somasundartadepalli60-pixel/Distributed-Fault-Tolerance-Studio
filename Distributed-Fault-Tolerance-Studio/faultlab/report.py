"""Reliability metrics and incident analysis over a simulation trace."""
from math import ceil

def percentile(values,quantile):
    if not values:
        return 0
    ordered=sorted(values)
    return ordered[max(0,ceil(len(ordered)*quantile)-1)]

def incident_windows(timeline):
    windows=[]
    active=None
    for row in timeline:
        if row['failed']:
            if active is None:
                active={'start':row['tick'],'end':row['tick'],'failed':0,'reasons':{}}
            active['end']=row['tick']
            active['failed']+=row['failed']
            for reason,count in row['reasons'].items():
                active['reasons'][reason]=active['reasons'].get(reason,0)+count
        elif active is not None:
            windows.append({**active,'duration':active['end']-active['start']+1,'recovered':True})
            active=None
    if active is not None:
        windows.append({**active,'duration':active['end']-active['start']+1,'recovered':False})
    return windows

def summarize(simulator):
    total=simulator.counts['requests']
    count=simulator.counts
    target=simulator.config.availability_target
    availability=count['completed']/total if total else 1.0
    incidents=incident_windows(simulator.timeline)
    budget=total*(1-target)
    return {
        'requests':total,
        'completed':count['completed'],
        'failed':count['failed'],
        'availability':round(availability,6),
        'availability_target':target,
        'slo_success':round(count['within_slo']/total,6) if total else 1.0,
        'slow':count['slow'],
        'error_budget':round(budget,3),
        'budget_remaining':round(budget-count['failed'],3),
        'p50_ms':percentile(simulator.latencies,.5),
        'p95_ms':percentile(simulator.latencies,.95),
        'p99_ms':percentile(simulator.latencies,.99),
        'mean_ms':round(sum(simulator.latencies)/len(simulator.latencies),2) if simulator.latencies else 0,
        'failure_reasons':dict(simulator.reasons),
        'incidents':incidents,
        'longest_incident':max((i['duration'] for i in incidents),default=0),
        'recovered_incidents':sum(i['recovered'] for i in incidents),
        'recommendations':recommend(simulator,availability),
    }

def recommend(simulator,availability):
    findings=[]
    for reason,count in simulator.reasons.most_common():
        service,kind=reason.rsplit(':',1)
        guidance={
            'capacity':'Increase replica capacity or distribute requests across additional locations.',
            'quorum_capacity':'Reserve replication capacity or add replicas with independent capacity.',
            'quorum':'Distribute quorum members across failure domains and evaluate partition policy.',
            'unreachable':'Add redundant links or deploy a replica in the disconnected location.',
            'read_only':'Route write requests through a writable service.',
        }
        findings.append({'service':service,'reason':kind,'occurrences':count,'action':guidance.get(kind,'Review service configuration.')})
    if availability<simulator.config.availability_target:
        findings.append({'service':'cluster','reason':'availability_target','occurrences':simulator.counts['failed'],
                         'action':'Compare fault domains and routing policies against the required availability.'})
    return findings
