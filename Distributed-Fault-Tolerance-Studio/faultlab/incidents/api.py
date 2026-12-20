"""HTTP interface for incident response and postmortems."""
from pathlib import Path
from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import FileResponse
from .model import IncidentInput, TransitionInput, NoteInput, ActionInput, ActionUpdate, ReviewInput
from .store import IncidentRepository, Conflict

def invoke(operation,*args):
    try:
        return operation(*args)
    except Conflict as exc:
        raise HTTPException(409,str(exc)) from exc
    except LookupError as exc:
        raise HTTPException(404,str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(400,str(exc)) from exc

def router(path,static):
    repo=IncidentRepository(path)
    routes=APIRouter()

    @routes.get('/incidents')
    def page():
        return FileResponse(Path(static)/'incidents.html')

    @routes.get('/api/incidents')
    def collection(request:Request):
        return repo.collection(request.state.owner)

    @routes.get('/api/incidents/stats')
    def statistics(request:Request):
        return repo.statistics(request.state.owner)

    @routes.post('/api/incidents',status_code=201)
    def create(body:IncidentInput,request:Request):
        return invoke(repo.create,request.state.owner,body)

    @routes.get('/api/incidents/{ident}')
    def detail(ident:int,request:Request):
        return invoke(repo.detail,request.state.owner,ident)

    @routes.post('/api/incidents/{ident}/transition')
    def transition(ident:int,body:TransitionInput,request:Request):
        return invoke(repo.transition,request.state.owner,ident,body)

    @routes.post('/api/incidents/{ident}/notes')
    def note(ident:int,body:NoteInput,request:Request):
        return invoke(repo.note,request.state.owner,ident,body)

    @routes.post('/api/incidents/{ident}/actions')
    def action(ident:int,body:ActionInput,request:Request):
        return invoke(repo.add_action,request.state.owner,ident,body)

    @routes.put('/api/incidents/{ident}/actions/{action}')
    def update(ident:int,action:int,body:ActionUpdate,request:Request):
        return invoke(repo.update_action,request.state.owner,ident,action,body)

    @routes.post('/api/incidents/{ident}/review')
    def review(ident:int,body:ReviewInput,request:Request):
        return invoke(repo.review,request.state.owner,ident,body)

    @routes.delete('/api/incidents/{ident}')
    def delete(ident:int,revision:int,request:Request):
        invoke(repo.delete,request.state.owner,ident,revision)
        return {'deleted':True}

    return routes
