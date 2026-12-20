"""Deterministic, tick-based replicated service availability model."""
import random

def simulate(nodes=5, ticks=100, failure=0.05, recovery=0.2, seed=42, quorum=3, partition=0.0):
    if not 1 <= nodes <= 100 or not 1 <= ticks <= 10000 or not 1 <= quorum <= nodes:
        raise ValueError('Invalid node, tick or quorum count')
    if any(not 0 <= p <= 1 for p in (failure,recovery,partition)):
        raise ValueError('Probabilities must be between zero and one')
    rng = random.Random(seed)
    up = [True]*nodes
    history=[]
    for tick in range(ticks):
        events=[]
        for i in range(nodes):
            previous=up[i]
            up[i] = rng.random() >= failure if previous else rng.random() < recovery
            if previous != up[i]: events.append({'node':i+1,'event':'recovered' if up[i] else 'failed'})
        reachable=[i+1 for i,state in enumerate(up) if state and rng.random() >= partition]
        history.append({'tick':tick+1,'online':sum(up),'reachable':reachable,'available':len(reachable)>=quorum,'events':events})
    return {'availability':sum(h['available'] for h in history)/ticks,'history':history,'nodes':nodes,'quorum':quorum}
