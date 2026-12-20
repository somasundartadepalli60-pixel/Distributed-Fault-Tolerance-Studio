"""HTTP API for the discrete-event laboratory."""
from pathlib import Path
from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import FileResponse
from pydantic import Field

from faultlab.model import StrictModel
from .model import EventExperiment, example
from .store import EventRepository
from .simulator import simulate, compare
from .metrics import compare_results
from .core import EventBudgetExceeded

class ExperimentInput(StrictModel):
    label: str=Field(min_length=1,max_length=100)
    configuration: EventExperiment

class EditInput(ExperimentInput):
    revision: int=Field(ge=1)

class ResultsInput(StrictModel):
    ids: list[int]=Field(min_length=2,max_length=8)

def translate(fn,*args):
    try:
        return fn(*args)
    except LookupError as exc:
        raise HTTPException(404,str(exc)) from exc
    except (ValueError,EventBudgetExceeded) as exc:
        raise HTTPException(400,str(exc)) from exc

def router(path,static):
    repo=EventRepository(path)
    routes=APIRouter()

    @routes.get('/eventlab')
    def home():
        return FileResponse(Path(static)/'eventlab.html')

    @routes.get('/api/eventlab/example')
    def template():
        return example().model_dump(mode='json')

    @routes.post('/api/eventlab/preview')
    def preview(config:EventExperiment):
        return translate(simulate,config)

    @routes.post('/api/eventlab/compare-policies')
    def policies(config:EventExperiment):
        return translate(compare,config)

    @routes.get('/api/eventlab/experiments')
    def examples(req:Request):
        return repo.list(req.state.owner)

    @routes.post('/api/eventlab/experiments',status_code=201)
    def create(body:ExperimentInput,req:Request):
        return translate(repo.save,req.state.owner,body.label,body.configuration.model_dump(mode='json'))

    @routes.get('/api/eventlab/experiments/{ident}')
    def load(ident:int,req:Request):
        return translate(repo.load,req.state.owner,ident)

    @routes.put('/api/eventlab/experiments/{ident}')
    def edit(ident:int,body:EditInput,req:Request):
        return translate(repo.edit,req.state.owner,ident,body.revision,body.label,body.configuration.model_dump(mode='json'))

    @routes.delete('/api/eventlab/experiments/{ident}')
    def delete(ident:int,req:Request):
        translate(repo.delete,req.state.owner,ident)
        return {'deleted':True}

    @routes.post('/api/eventlab/experiments/{ident}/execute')
    def execute(ident:int,req:Request):
        experiment=translate(repo.load,req.state.owner,ident)
        result=translate(simulate,experiment['configuration'])
        return translate(repo.append_result,req.state.owner,experiment,result)

    @routes.get('/api/eventlab/results')
    def results(req:Request):
        return repo.results(req.state.owner)

    @routes.get('/api/eventlab/results/{ident}')
    def result(ident:int,req:Request):
        return translate(repo.result,req.state.owner,ident)

    @routes.delete('/api/eventlab/results/{ident}')
    def delete_result(ident:int,req:Request):
        translate(repo.delete_result,req.state.owner,ident)
        return {'deleted':True}

    @routes.post('/api/eventlab/compare-results')
    def compare_saved(body:ResultsInput,req:Request):
        runs=[translate(repo.result,req.state.owner,ident) for ident in body.ids]
        result=compare_results([r['payload'] for r in runs])
        result['ids']=body.ids
        return result

    return routes
