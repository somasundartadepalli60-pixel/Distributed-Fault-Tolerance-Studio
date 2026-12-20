"""Capacity experiments reuse the same queueing simulation, not synthetic outputs."""
from statistics import mean
from collections import Counter
from faultlab.eventlab.model import EventExperiment
from faultlab.eventlab.simulator import simulate

def configured_experiment(plan,candidate,factor,seed):
    payload=plan.experiment.model_dump()
    payload['seed']=seed
    for service in payload['services']:
        name=service['name']
        if name in candidate.workers:
            service['workers']=candidate.workers[name]
        if name in candidate.replicas:
            size=candidate.replicas[name]
            service['initial_replicas']=size
            service['min_replicas']=min(service['min_replicas'],size)
            service['max_replicas']=max(service['max_replicas'],size)
        if candidate.fixed_size:
            service['min_replicas']=service['initial_replicas']
            service['max_replicas']=service['initial_replicas']
            service['autoscale']=False
        if name in candidate.queue_limits:
            service['queue']['limit']=candidate.queue_limits[name]
    for flow in payload['workload']:
        flow['requests']=max(1,round(flow['requests']*factor))
        flow['interval_ms']=max(1,round(flow['interval_ms']/factor))
        if candidate.retry_attempts is not None:
            flow['retry']['attempts']=candidate.retry_attempts
    return EventExperiment.model_validate(payload)

def resource_cost(result,candidate):
    """Estimate allocated capacity from sampled replica counts, integrated over time."""
    config=result['configuration']
    workers={service['name']:service['workers'] for service in config['services']}
    timeline=result['timeline']
    replica_ms=0
    worker_ms=0
    by_service=Counter()
    for current,following in zip(timeline,timeline[1:]):
        duration=following['time_ms']-current['time_ms']
        for service in current['services']:
            allocated=service['replicas']
            replica_ms+=duration*allocated
            worker_ms+=duration*allocated*workers[service['service']]
            by_service[service['service']]+=duration*allocated
    duration=config['duration_ms']
    average_replicas=replica_ms/duration
    average_workers=worker_ms/duration
    return {
        'average_replicas':average_replicas,
        'average_workers':average_workers,
        'hourly_cost':average_replicas*candidate.hourly_replica_cost+average_workers*candidate.hourly_worker_cost,
        'average_replicas_by_service':{name:value/duration for name,value in by_service.items()},
    }

def violations(metrics,target):
    failing=[]
    comparisons=(
        ('availability',metrics['availability'],target.min_availability,'min'),
        ('slo_success',metrics['slo_success'],target.min_slo,'min'),
        ('p95_ms',metrics['p95_ms'],target.max_p95_ms,'max'),
        ('hourly_cost',metrics['hourly_cost'],target.max_cost_hour,'max'),
        ('completed',metrics['completed'],target.min_completed,'min'),
    )
    for metric,value,bound,direction in comparisons:
        distance=bound-value if direction=='min' else value-bound
        if distance>0:
            failing.append({'metric':metric,'observed':value,'target':bound,
                            'relative_shortfall':distance/max(abs(bound),1e-9)})
    return failing

def study_run(plan,candidate,factor,seed):
    configuration=configured_experiment(plan,candidate,factor,seed)
    result=simulate(configuration)
    summary=result['summary']
    cost=resource_cost(result,candidate)
    metrics={key:summary[key] for key in (
        'availability','slo_success','p95_ms','p99_ms','throughput_per_second',
        'completed','failed','pending','retry_attempts','arrived')}
    metrics.update(cost)
    problems=violations(metrics,plan.objectives)
    return {'factor':factor,'seed':seed,'metrics':metrics,'violations':problems,
            'passed':not problems,'failure_reasons':summary['failure_reasons'],
            'pressure':pressure_metrics(result)}

def summarize(candidate,rows):
    metrics=[row['metrics'] for row in rows]
    failures=Counter(problem['metric'] for row in rows for problem in row['violations'])
    return {
        'candidate':candidate.name,
        'runs':len(rows),
        'passed_runs':sum(row['passed'] for row in rows),
        'feasible':all(row['passed'] for row in rows),
        'mean_cost':mean(m['hourly_cost'] for m in metrics),
        'peak_cost':max(m['hourly_cost'] for m in metrics),
        'mean_availability':mean(m['availability'] for m in metrics),
        'worst_availability':min(m['availability'] for m in metrics),
        'worst_slo':min(m['slo_success'] for m in metrics),
        'worst_p95_ms':max(m['p95_ms'] for m in metrics),
        'total_shortfall':sum(p['relative_shortfall'] for row in rows for p in row['violations']),
        'constraint_violations':dict(failures),
        'service_pressure':pressure_summary(rows),
        'details':rows,
    }

def dominates(a,b):
    left=(a['mean_cost'],1-a['worst_availability'],1-a['worst_slo'],a['worst_p95_ms'])
    right=(b['mean_cost'],1-b['worst_availability'],1-b['worst_slo'],b['worst_p95_ms'])
    return all(x<=y for x,y in zip(left,right)) and any(x<y for x,y in zip(left,right))

def frontier(results):
    return [result['candidate'] for result in results
            if not any(dominates(other,result) for other in results if other is not result)]

def factor_summary(results,factors):
    table=[]
    for entry in results:
        for factor in factors:
            selected=[r for r in entry['details'] if r['factor']==factor]
            table.append({
                'candidate':entry['candidate'],
                'factor':factor,
                'passed':sum(row['passed'] for row in selected),
                'runs':len(selected),
                'availability':mean(row['metrics']['availability'] for row in selected),
                'mean_cost':mean(row['metrics']['hourly_cost'] for row in selected),
                'max_p95':max(row['metrics']['p95_ms'] for row in selected),
            })
    return table

def execute(plan):
    results=[]
    for candidate in plan.candidates:
        samples=[study_run(plan,candidate,factor,seed)
                 for factor in plan.load_factors for seed in plan.seeds]
        results.append(summarize(candidate,samples))
    results.sort(key=lambda r:(not r['feasible'],r['total_shortfall'],r['mean_cost'],r['candidate']))
    return {
        'runs':sum(result['runs'] for result in results),
        'recommendation':next((r['candidate'] for r in results if r['feasible']),None),
        'closest_candidate':results[0]['candidate'],
        'pareto_frontier':frontier(results),
        'candidates':results,
        'load_comparison':factor_summary(results,plan.load_factors),
        'objectives':plan.objectives.model_dump(),
        'cost_basis':'Sample-integrated allocated replicas and workers; not a cloud provider bill.',
    }

def pressure_metrics(result):
    """Measure per-service queue pressure and worker saturation in sampled intervals."""
    workers={s['name']:s['workers'] for s in result['configuration']['services']}
    metrics={
        name: {
            'service':name,
            'queue_ms':0,
            'saturated_ms':0,
            'unavailable_ms':0,
            'peak_queue':0,
            'peak_breakers':0,
            'busy_worker_ms':0,
            'available_worker_ms':0,
        }
        for name in workers
    }
    duration=result['configuration']['duration_ms']
    timeline=result['timeline']
    for current,following in zip(timeline,timeline[1:]):
        period=following['time_ms']-current['time_ms']
        for item in current['services']:
            name=item['service']
            target=metrics[name]
            capacity=item['online']*workers[name]
            target['queue_ms']+=item['queued']*period
            target['peak_queue']=max(target['peak_queue'],item['queued'])
            target['peak_breakers']=max(target['peak_breakers'],item['breakers_open'])
            target['saturated_ms']+=period if capacity and item['active']>=capacity else 0
            target['unavailable_ms']+=period if not capacity else 0
            target['busy_worker_ms']+=item['active']*period
            target['available_worker_ms']+=capacity*period
    report=[]
    for metric in metrics.values():
        available=metric['available_worker_ms']
        report.append({
            'service':metric['service'],
            'average_queue':metric['queue_ms']/duration,
            'peak_queue':metric['peak_queue'],
            'peak_open_breakers':metric['peak_breakers'],
            'saturated_fraction':metric['saturated_ms']/duration,
            'unavailable_fraction':metric['unavailable_ms']/duration,
            'worker_utilization':metric['busy_worker_ms']/available if available else None,
        })
    return report

def pressure_summary(rows):
    """Keep worst-case service pressure across all sampled seeds and loads."""
    by_service={}
    for row in rows:
        for pressure in row['pressure']:
            by_service.setdefault(pressure['service'],[]).append(pressure)
    summary=[]
    for name,values in sorted(by_service.items()):
        worker_values=[v['worker_utilization'] for v in values if v['worker_utilization'] is not None]
        summary.append({
            'service':name,
            'max_average_queue':max(v['average_queue'] for v in values),
            'peak_queue':max(v['peak_queue'] for v in values),
            'peak_open_breakers':max(v['peak_open_breakers'] for v in values),
            'worst_saturation':max(v['saturated_fraction'] for v in values),
            'worst_unavailability':max(v['unavailable_fraction'] for v in values),
            'worst_worker_utilization':max(worker_values) if worker_values else None,
        })
    return sorted(summary,key=lambda item:(-item['worst_saturation'],-item['peak_queue'],item['service']))
