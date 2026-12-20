"""Exact enumeration and Monte Carlo estimates for coherent fault trees."""
from itertools import product
from math import exp,sqrt
from statistics import mean
import random

from .graph import Graph

def transient_availability(failure,repair,t,initially_up):
    """Two-state continuous-time Markov chain probability of being up."""
    rate=failure+repair
    if rate==0:
        return float(initially_up)
    steady=repair/rate
    return steady+(float(initially_up)-steady)*exp(-rate*t)

def no_failure_probability(failure,t,initially_up):
    return exp(-failure*t) if initially_up else 0.0

def probability_table(model,mode='steady'):
    values={}
    for item in [*model.components,*model.common_causes]:
        if mode=='steady':
            total=item.failure_rate+item.repair_rate
            value=item.repair_rate/total if total else float(item.initially_up)
        elif mode=='mission':
            value=no_failure_probability(item.failure_rate,model.mission_hours,item.initially_up)
        elif mode=='transient':
            value=transient_availability(item.failure_rate,item.repair_rate,model.mission_hours,item.initially_up)
        else:
            raise ValueError('Unknown probability mode')
        values[item.name]=value
    return values

def wilson(success,n,z=1.96):
    if n==0:
        return (0.0,1.0)
    p=success/n
    denominator=1+z*z/n
    middle=(p+z*z/(2*n))/denominator
    spread=z*sqrt(p*(1-p)/n+z*z/(4*n*n))/denominator
    return max(0,middle-spread),min(1,middle+spread)

def exact_probability(graph,probabilities):
    """Enumerate independent primitive events; common causes induce physical dependence."""
    names=graph.names
    if len(names)>15:
        raise ValueError('Exact enumeration is limited to 15 basic events')
    success=0.0
    mass=0.0
    for flags in product((False,True),repeat=len(names)):
        weight=1.0
        for name,up in zip(names,flags):
            probability=probabilities[name]
            weight*=probability if up else (1-probability)
            if weight==0:
                break
        if weight==0:
            continue
        mass+=weight
        if graph.evaluate(dict(zip(names,flags))):
            success+=weight
    return success/max(mass,1e-20)

def monte_carlo_probability(graph,probabilities,samples,seed):
    rng=random.Random(seed)
    successful=0
    critical={name:0 for name in graph.names}
    for _ in range(samples):
        states={name:rng.random()<probabilities[name] for name in graph.names}
        success=graph.evaluate(states)
        successful+=success
        # In a coherent graph a variable is pivotal if toggling it changes output.
        for name in graph.names:
            toggled=states.copy()
            toggled[name]=not toggled[name]
            critical[name]+=graph.evaluate(toggled)!=success
    low,high=wilson(successful,samples)
    return {
        'estimate':successful/samples,
        'lower':low,
        'upper':high,
        'importance':{name:count/samples for name,count in critical.items()},
        'samples':samples,
    }

def importance_exact(graph,probabilities):
    """Birnbaum importance: difference between output conditioned on each primitive up/down."""
    result={}
    for name in graph.names:
        always_up=probabilities|{name:1.0}
        always_down=probabilities|{name:0.0}
        result[name]=exact_probability(graph,always_up)-exact_probability(graph,always_down)
    return result

def describe_probabilities(model,mode):
    graph=Graph(model)
    probabilities=probability_table(model,mode)
    sample=monte_carlo_probability(graph,probabilities,model.samples,model.seed)
    # Exact importance involves 2N additional enumerations. Restrict this to small models.
    exact=exact_probability(graph,probabilities) if len(graph.names)<=15 else None
    exact_importance=importance_exact(graph,probabilities) if len(graph.names)<=10 else None
    ranking=sorted((exact_importance or sample['importance']).items(),key=lambda x:(-x[1],x[0]))
    return {
        'mode':mode,
        'exact':exact,
        'estimate':sample['estimate'],
        'confidence_interval':[sample['lower'],sample['upper']],
        'samples':model.samples,
        'probabilities':probabilities,
        'importance_method':'exact' if exact_importance is not None else 'Monte Carlo pivotality',
        'importance':[{'event':name,'importance':round(value,8)} for name,value in ranking],
        'maintenance_excluded':True,
    }

def sensitivity(model,component,factors):
    graph=Graph(model)
    specs={x.name:x for x in [*model.components,*model.common_causes]}
    if component not in specs:
        raise ValueError('Unknown basic event')
    if not 2<=len(factors)<=12 or any(not 0.1<=f<=10 for f in factors):
        raise ValueError('Provide 2–12 failure rate multipliers between 0.1 and 10')
    baseline=probability_table(model,'steady')
    item=specs[component]
    rows=[]
    for factor in factors:
        failure=item.failure_rate*factor
        rate=failure+item.repair_rate
        probability=item.repair_rate/rate if rate else float(item.initially_up)
        table=baseline|{component:probability}
        if len(graph.names)<=15:
            score=exact_probability(graph,table)
            method='exact'
        else:
            # Common random numbers reduce variance when comparing nearby multipliers.
            rng=random.Random(model.seed)
            score=sum(graph.evaluate({name:rng.random()<table[name] for name in graph.names}) for _ in range(model.samples))/model.samples
            method='Monte Carlo'
        rows.append({'factor':factor,'failure_rate':failure,'component_availability':probability,'system_availability':score,'method':method})
    return rows
