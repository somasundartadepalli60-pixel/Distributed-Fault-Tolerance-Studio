from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, ConfigDict
from pathlib import Path
import sqlite3, json, secrets
from engine import simulate
from faultlab.api import router as topology_router
from faultlab.eventlab.api import router as eventlab_router
from faultlab.reliability.api import router as reliability_router
from faultlab.incidents.api import router as incident_router
from faultlab.planner.api import router as planner_router
ROOT=Path(__file__).parent
class Config(BaseModel):
    model_config=ConfigDict(extra='forbid', strict=True)
    nodes:int=Field(5,ge=1,le=100)
    ticks:int=Field(100,ge=1,le=1000)
    failure:float=Field(.05,ge=0,le=1)
    recovery:float=Field(.2,ge=0,le=1)
    seed:int=Field(42,ge=0,le=2147483647)
    quorum:int=Field(3,ge=1,le=100)
    partition:float=Field(0,ge=0,le=1)
def create_app(path=None):
    app=FastAPI(docs_url=None,redoc_url=None,openapi_url=None)
    path=path or ROOT/'runs.sqlite3'
    with sqlite3.connect(path) as db:
        db.execute('CREATE TABLE IF NOT EXISTS runs(id INTEGER PRIMARY KEY, owner TEXT NOT NULL, config TEXT NOT NULL, result TEXT NOT NULL)')
    @app.middleware('http')
    async def boundary(req:Request, call_next):
        if req.method not in ('GET','HEAD'):
            if req.headers.get('origin') not in (None,str(req.base_url).rstrip('/')) or req.headers.get('sec-fetch-site')=='cross-site':
                return JSONResponse({'detail':'Invalid origin'},403)
            if req.method in ('POST','PUT') and (not req.headers.get('content-type','').startswith('application/json')):
                return JSONResponse({'detail':'JSON required'},415)
            if len(await req.body())>(65536 if req.url.path.startswith(('/api/topology/','/api/eventlab/','/api/reliability/','/api/planner/')) else 16384):
                return JSONResponse({'detail':'Request too large'},413)
        token=req.cookies.get('studio_session','')
        fresh=not (len(token)==64 and all(c in '0123456789abcdef' for c in token))
        req.state.owner=secrets.token_hex(32) if fresh else token
        response=await call_next(req)
        if fresh: response.set_cookie('studio_session',req.state.owner,httponly=True,samesite='strict',secure=req.url.scheme=='https')
        response.headers.update({'Cache-Control':'no-store','X-Content-Type-Options':'nosniff','X-Frame-Options':'DENY','Content-Security-Policy':"default-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'",'Referrer-Policy':'no-referrer'})
        return response
    @app.get('/')
    def home(): return FileResponse(ROOT/'static/index.html')
    @app.post('/api/runs')
    def run(config:Config,req:Request):
        try: result=simulate(**config.model_dump())
        except ValueError as exc: raise HTTPException(400,str(exc))
        with sqlite3.connect(path) as db:
            ident=db.execute('INSERT INTO runs(owner,config,result) VALUES(?,?,?)',(req.state.owner,config.model_dump_json(),json.dumps(result))).lastrowid
        return {'id':ident,**result}
    @app.get('/api/runs')
    def history(req:Request):
        with sqlite3.connect(path) as db: rows=db.execute('SELECT id,config,result FROM runs WHERE owner=? ORDER BY id DESC LIMIT 50',(req.state.owner,)).fetchall()
        return [{'id':i,'config':json.loads(c),'availability':json.loads(r)['availability']} for i,c,r in rows]
    @app.get('/api/runs/{ident}')
    def detail(ident:int,req:Request):
        with sqlite3.connect(path) as db: row=db.execute('SELECT result FROM runs WHERE id=? AND owner=?',(ident,req.state.owner)).fetchone()
        if not row: raise HTTPException(404,'Run not found')
        return json.loads(row[0])
    @app.delete('/api/runs/{ident}')
    def delete(ident:int,req:Request):
        with sqlite3.connect(path) as db: changed=db.execute('DELETE FROM runs WHERE id=? AND owner=?',(ident,req.state.owner)).rowcount
        if not changed: raise HTTPException(404,'Run not found')
        return {'ok':True}
    app.include_router(topology_router(path, ROOT/'static'))
    app.include_router(eventlab_router(path, ROOT/'static'))
    app.include_router(reliability_router(ROOT/'static'))
    app.include_router(incident_router(path, ROOT/'static'))
    app.include_router(planner_router(ROOT/'static'))
    app.mount('/static',StaticFiles(directory=ROOT/'static'),name='static')
    return app
if __name__=='__main__':
    import uvicorn
    uvicorn.run(create_app(),host='127.0.0.1',port=8000)
