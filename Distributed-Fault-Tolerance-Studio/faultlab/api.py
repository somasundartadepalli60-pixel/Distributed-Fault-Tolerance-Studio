"""Routes for advanced topology experiments; existing simulation routes remain unchanged."""
from pathlib import Path
from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import FileResponse
from pydantic import Field

from .model import Experiment, StrictModel, example
from .runner import run_topology
from .analysis import evaluate_cuts, compare_routing
from .store import Repository, RevisionConflict

class ScenarioInput(StrictModel):
    label: str=Field(min_length=1,max_length=100)
    configuration: Experiment

class ScenarioUpdate(ScenarioInput):
    revision: int=Field(ge=1)

class CompareInput(StrictModel):
    ids: list[int]=Field(min_length=2,max_length=8)

class StudyInput(StrictModel):
    configuration: Experiment
    seeds: list[int] = Field(min_length=2,max_length=8)

def router(path,static):
    repo=Repository(path)
    routes=APIRouter()

    @routes.get('/topology')
    def home():
        return FileResponse(Path(static)/'topology.html')

    @routes.get('/api/topology/example')
    def default():
        return example().model_dump(mode='json')

    @routes.post('/api/topology/preview')
    def preview(config:Experiment):
        return run_topology(config)

    @routes.post('/api/topology/diagnostics')
    def diagnostics(config:Experiment):
        return evaluate_cuts(config)

    @routes.post('/api/topology/study')
    def study(data:StudyInput):
        try:
            return compare_routing(data.configuration,data.seeds)
        except ValueError as exc:
            raise HTTPException(400,str(exc)) from exc

    @routes.get('/api/topology/scenarios')
    def scenarios(req:Request):
        return repo.list(req.state.owner)

    @routes.post('/api/topology/scenarios',status_code=201)
    def add(data:ScenarioInput,req:Request):
        try:
            return repo.add(req.state.owner,data.label,data.configuration.model_dump(mode='json'))
        except ValueError as exc:
            raise HTTPException(400,str(exc)) from exc

    @routes.get('/api/topology/scenarios/{ident}')
    def load(ident:int,req:Request):
        try:
            return repo.get(req.state.owner,ident)
        except LookupError as exc:
            raise HTTPException(404,str(exc)) from exc

    @routes.put('/api/topology/scenarios/{ident}')
    def update(ident:int,data:ScenarioUpdate,req:Request):
        try:
            return repo.update(req.state.owner,ident,data.revision,data.label,data.configuration.model_dump(mode='json'))
        except LookupError as exc:
            raise HTTPException(404,str(exc)) from exc
        except RevisionConflict as exc:
            raise HTTPException(409,str(exc)) from exc

    @routes.delete('/api/topology/scenarios/{ident}')
    def remove(ident:int,req:Request):
        if not repo.delete(req.state.owner,ident):
            raise HTTPException(404,'Scenario unavailable')
        return {'deleted':True}

    @routes.post('/api/topology/scenarios/{ident}/runs')
    def execute(ident:int,req:Request):
        try:
            scenario=repo.get(req.state.owner,ident)
            result=run_topology(scenario['configuration'])
            return repo.save_run(req.state.owner,scenario,result)
        except LookupError as exc:
            raise HTTPException(404,str(exc)) from exc

    @routes.get('/api/topology/runs')
    def runs(req:Request):
        return repo.list_runs(req.state.owner)

    @routes.get('/api/topology/runs/{ident}')
    def run(ident:int,req:Request):
        try:
            return repo.run(req.state.owner,ident)
        except LookupError as exc:
            raise HTTPException(404,str(exc)) from exc

    @routes.delete('/api/topology/runs/{ident}')
    def delete(ident:int,req:Request):
        if not repo.remove_run(req.state.owner,ident):
            raise HTTPException(404,'Run unavailable')
        return {'deleted':True}

    @routes.post('/api/topology/compare')
    def compare(data:CompareInput,req:Request):
        try:
            runs=[repo.run(req.state.owner,ident) for ident in data.ids]
        except LookupError as exc:
            raise HTTPException(404,str(exc)) from exc
        metrics=('availability','slo_success','requests','completed','failed','p95_ms','p99_ms','budget_remaining','longest_incident')
        return {
            'runs':[{'id':r['id'],'digest':r['digest'],'revision':r['revision']} for r in runs],
            'metrics':[
                {'name':key,'values':[r['result']['summary'][key] for r in runs],
                 'delta_from_first':[round(r['result']['summary'][key]-runs[0]['result']['summary'][key],6) for r in runs]}
                for key in metrics
            ],
        }
    return routes
