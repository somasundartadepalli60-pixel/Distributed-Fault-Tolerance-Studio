"""Capacity study endpoints."""
from pathlib import Path
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from faultlab.eventlab.core import EventBudgetExceeded
from .model import Plan, example
from .analysis import execute, configured_experiment

def router(static):
    routes=APIRouter()

    @routes.get('/planner')
    def page():
        return FileResponse(Path(static)/'planner.html')

    @routes.get('/api/planner/example')
    def template():
        return example().model_dump(mode='json')

    @routes.post('/api/planner/validate')
    def validate(plan:Plan):
        preview=[]
        for candidate in plan.candidates:
            for factor in plan.load_factors:
                try:
                    configured=configured_experiment(plan,candidate,factor,plan.seeds[0])
                except ValueError as exc:
                    raise HTTPException(400,str(exc)) from exc
                preview.append({
                    'candidate':candidate.name,
                    'factor':factor,
                    'planned_requests':sum(w.requests for w in configured.workload),
                    'initial_replicas':sum(s.initial_replicas for s in configured.services),
                })
        return {'valid':True,'configurations':preview,'runs':len(preview)*len(plan.seeds)}

    @routes.post('/api/planner/execute')
    def run(plan:Plan):
        try:
            return execute(plan)
        except (ValueError,EventBudgetExceeded) as exc:
            raise HTTPException(400,str(exc)) from exc

    return routes
