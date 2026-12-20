"""Reliability analysis and mission endpoints."""
from pathlib import Path
from typing import Literal
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import Field
from faultlab.model import StrictModel
from .model import ReliabilityModel, example
from .graph import Graph
from .analytic import describe_probabilities, sensitivity
from .mission import simulate_mission

class AnalysisInput(StrictModel):
    model: ReliabilityModel
    mode: Literal['steady','transient','mission']='steady'
    cut_order: int=Field(default=3,ge=1,le=4)

class SweepInput(StrictModel):
    model: ReliabilityModel
    component: str
    factors: list[float]=Field(min_length=2,max_length=12)

def router(static):
    routes=APIRouter()

    @routes.get('/reliability')
    def page():
        return FileResponse(Path(static)/'reliability.html')

    @routes.get('/api/reliability/example')
    def template():
        return example().model_dump(mode='json')

    @routes.post('/api/reliability/analyze')
    def analyze(body:AnalysisInput):
        result=describe_probabilities(body.model,body.mode)
        graph=Graph(body.model)
        result['cut_sets']=graph.minimal_cuts(body.cut_order)
        result['gates']=graph.dependencies()
        return result

    @routes.post('/api/reliability/mission')
    def mission(model:ReliabilityModel):
        try:
            return simulate_mission(model)
        except ValueError as exc:
            raise HTTPException(400,str(exc)) from exc

    @routes.post('/api/reliability/sweep')
    def sweep(body:SweepInput):
        try:
            return sensitivity(body.model,body.component,body.factors)
        except ValueError as exc:
            raise HTTPException(400,str(exc)) from exc

    return routes
