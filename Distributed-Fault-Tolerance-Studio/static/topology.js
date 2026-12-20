'use strict';
const $=id=>document.getElementById(id);
let scenario=null, result=null, index=0, timer=null, busy=false;
const commands=['example','preview','save','update','compare','diagnostics','study'];
function element(tag,text){
    const el=document.createElement(tag);
    if(text!==undefined)el.textContent=String(text);
    return el;
}
function status(message,error=false){
    $('status').textContent=message;
    $('status').classList.toggle('error',error);
}
async function api(path,method='GET',data){
    const opts={method};
    if(data!==undefined){
        opts.headers={'Content-Type':'application/json'};
        opts.body=JSON.stringify(data);
    }
    const response=await fetch('/api/topology'+path,opts);
    const value=await response.json();
    if(!response.ok){
        const detail=value.detail;
        throw Error(Array.isArray(detail)?detail.map(v=>v.loc.join('.')+': '+v.msg).join('; '):detail||'Request failed');
    }
    return value;
}
function config(){
    return JSON.parse($('configuration').value);
}
function setConfig(configuration,label){
    $('configuration').value=JSON.stringify(configuration,null,2);
    $('label').value=label||configuration.title;
}
async function perform(fn){
    if(busy)return;
    busy=true;
    for(const id of commands)$(id).disabled=true;
    for(const button of document.querySelectorAll('.item button'))button.disabled=true;
    try{
        status('Working…');
        await fn();
        status('Ready.');
    }catch(e){status(e.message,true);}
    finally{
        busy=false;
        for(const id of commands)$(id).disabled=false;
        for(const button of document.querySelectorAll('.item button'))button.disabled=false;
        $('update').disabled=!scenario;
    }
}
function button(label,callback){
    const b=element('button',label);
    b.onclick=()=>perform(callback);
    return b;
}
function listItem(row,container,isRun){
    const line=element('div');line.className='item';
    if(isRun){
        const select=element('input');select.type='checkbox';select.value=row.id;
        select.setAttribute('aria-label','Select run '+row.id);
        line.append(select);
    }
    const title=element('strong',row.label);
    title.append(element('small',isRun?'Run #'+row.id+' · '+(100*row.availability).toFixed(1)+'% available':'Revision '+row.revision));
    line.append(title);
    line.append(button('Open',async()=>{
        if(isRun)show((await api('/runs/'+row.id)).result);
        else {
            scenario=await api('/scenarios/'+row.id);
            setConfig(scenario.configuration,scenario.label);
        }
    }));
    if(!isRun){
        line.append(button('Run',async()=>{
            const run=await api('/scenarios/'+row.id+'/runs','POST',{});
            show(run.result);await refresh();
        }));
    }
    line.append(button('Delete',async()=>{
        if(!confirm('Delete this '+(isRun?'run':'scenario and its runs')+'?'))return;
        await api((isRun?'/runs/':'/scenarios/')+row.id,'DELETE');
        if(!isRun&&scenario?.id===row.id)scenario=null;
        await refresh();
    }));
    container.append(line);
}
async function refresh(){
    const [scenarios,runs]=await Promise.all([api('/scenarios'),api('/runs')]);
    $('scenarios').replaceChildren();
    $('runs').replaceChildren();
    if(!scenarios.length)$('scenarios').append(element('p','No scenarios saved.'));
    if(!runs.length)$('runs').append(element('p','No runs saved.'));
    scenarios.forEach(row=>listItem(row,$('scenarios'),false));
    runs.forEach(row=>listItem(row,$('runs'),true));
}
function table(target,columns,rows){
    const t=element('table'),head=element('thead'),tr=element('tr');
    columns.forEach(x=>tr.append(element('th',x)));
    head.append(tr);t.append(head);
    const body=element('tbody');
    for(const row of rows){
        const r=element('tr');
        row.forEach(x=>r.append(element('td',x??'—')));
        body.append(r);
    }
    t.append(body);target.replaceChildren(t);
}
function metric(label,value){
    const m=element('div');m.className='metric';
    m.append(element('span',label),element('strong',value));
    return m;
}
function canvas(id){
    const el=$(id),ctx=el.getContext('2d');
    ctx.clearRect(0,0,el.width,el.height);
    return [el,ctx];
}
function drawNetwork(row){
    const [el,ctx]=canvas('network');
    const locations=result.configuration.locations;
    const positions=new Map();
    locations.forEach((location,i)=>{
        const angle=2*Math.PI*i/locations.length-Math.PI/2;
        positions.set(location.name,[el.width/2+Math.cos(angle)*el.width*.34,el.height/2+Math.sin(angle)*90]);
    });
    for(const link of result.configuration.links){
        const a=positions.get(link.source),b=positions.get(link.destination);
        const key=[link.source,link.destination].sort().join(':');
        ctx.strokeStyle=row.links[key]&&row.locations[link.source]&&row.locations[link.destination]?'#8da8be':'#d35e6b';
        ctx.lineWidth=3;
        ctx.beginPath();ctx.moveTo(...a);ctx.lineTo(...b);ctx.stroke();
    }
    for(const location of locations){
        const [x,y]=positions.get(location.name);
        ctx.fillStyle=row.locations[location.name]?'#1477aa':'#be4a58';
        ctx.beginPath();ctx.arc(x,y,28,0,Math.PI*2);ctx.fill();
        ctx.fillStyle='#253b4b';ctx.font='14px system-ui';ctx.textAlign='center';
        ctx.fillText(location.name,x,y+47);
        ctx.fillStyle='white';ctx.font='bold 12px system-ui';
        ctx.fillText(row.locations[location.name]?'UP':'DOWN',x,y+4);
    }
    ctx.textAlign='left';
}
function drawChart(){
    const [el,ctx]=canvas('timeline');
    const rows=result.timeline;
    const limit=Math.max(1,...rows.map(r=>r.requests));
    const w=el.width-70,h=el.height-50,x=45,y=15;
    ctx.font='12px system-ui';
    for(let i=0;i<=4;i++){
        const yy=y+h*i/4;
        ctx.strokeStyle='#d8e3ed';ctx.beginPath();ctx.moveTo(x,yy);ctx.lineTo(x+w,yy);ctx.stroke();
        ctx.fillStyle='#64748b';ctx.fillText(Math.round(limit*(1-i/4)),8,yy+4);
    }
    for(const [key,color] of [['completed','#127b85'],['failed','#c54f59']]){
        ctx.strokeStyle=color;ctx.lineWidth=3;ctx.beginPath();
        rows.forEach((row,i)=>{
            const xx=x+w*i/Math.max(1,rows.length-1),yy=y+h*(1-row[key]/limit);
            if(i===0)ctx.moveTo(xx,yy);else ctx.lineTo(xx,yy);
        });
        ctx.stroke();
    }
    const xx=x+w*index/Math.max(1,rows.length-1);
    ctx.strokeStyle='#39546c';ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(xx,y);ctx.lineTo(xx,y+h);ctx.stroke();
    ctx.fillStyle='#127b85';ctx.fillText('Completed',x,el.height-10);
    ctx.fillStyle='#c54f59';ctx.fillText('Failed',x+120,el.height-10);
}
function renderTick(){
    const row=result.timeline[index];
    $('tickLabel').textContent='Round '+row.tick+' / '+result.timeline.length;
    $('tick').value=row.tick;
    drawNetwork(row);drawChart();
    $('events').textContent=row.events.map(e=>e.kind+' '+e.target).join(' · ')||'No state changes in this round.';
    $('replicas').replaceChildren(...result.configuration.replicas.map(r=>{
        const card=element('div');card.className='replica'+(row.replicas[r.name]?'':' offline');
        card.append(element('strong',r.name),element('span',r.location+' · '+r.service),
                    element('span',row.replica_load[r.name]+' / '+r.capacity+' used'));
        return card;
    }));
}
function stop(){clearInterval(timer);timer=null;$('play').textContent='Play';}
function show(data){
    stop();result=data;index=0;$('results').hidden=false;
    const s=data.summary;
    $('metrics').replaceChildren(metric('Availability',(100*s.availability).toFixed(2)+'%'),metric('Requests',s.requests),
      metric('Failed',s.failed),metric('p95 latency',s.p95_ms+' ms'),metric('Remaining error budget',s.budget_remaining),
      metric('Longest incident',s.longest_incident+' rounds'));
    $('tick').max=data.timeline.length;
    table($('incidents'),['Start','End','Duration','Failed','Recovered'],s.incidents.map(r=>[r.start,r.end,r.duration,r.failed,r.recovered]));
    $('recommendations').replaceChildren(...s.recommendations.map(r=>element('li',r.service+': '+r.action+' ('+r.occurrences+')')));
    table($('services'),['Service','Calls','Failures'],data.services.map(r=>[r.service,r.calls,r.failures]));
    table($('traces'),['Round','Entry','Write','Result','Latency','Route'],data.samples.map(r=>[r.tick,r.entry,r.write,r.ok?'OK':r.reason,r.latency,r.route.join(' → ')]));
    renderTick();
}
$('example').onclick=()=>perform(async()=>{scenario=null;setConfig(await api('/example'));});
$('preview').onclick=()=>perform(async()=>show(await api('/preview','POST',config())));
$('save').onclick=()=>perform(async()=>{
    scenario=await api('/scenarios','POST',{label:$('label').value,configuration:config()});
    await refresh();
});
$('update').onclick=()=>perform(async()=>{
    if(!scenario)return;
    scenario=await api('/scenarios/'+scenario.id,'PUT',{label:$('label').value,configuration:config(),revision:scenario.revision});
    await refresh();
});
$('diagnostics').onclick=()=>perform(async()=>{
    const report=await api('/diagnostics','POST',config());
    $('research').hidden=false;
    $('researchTitle').textContent='Minimum location cuts (up to two remote locations)';
    const rows=report.traffic.flatMap(flow=>flow.minimal_cuts.map(cut=>[
        flow.origin,flow.entry,cut.locations.join(', ')||'None — insufficient baseline quorum',
        cut.affected_services.map(s=>s.service+' '+s.reachable+'/'+s.required).join('; ')
    ]));
    table($('researchTable'),['Origin','Entry','Failed locations','Affected services'],rows);
    $('researchNote').textContent=rows.length?'Minimal cuts under the static topology model.':'No quorum-breaking remote cuts of size one or two detected.';
});
$('study').onclick=()=>perform(async()=>{
    const configuration=config(),seed=configuration.seed;
    const seeds=Array.from({length:5},(_,i)=>(seed+i)%2147483648);
    const report=await api('/study','POST',{configuration,seeds});
    $('research').hidden=false;
    $('researchTitle').textContent='Routing policy study';
    table($('researchTable'),['Policy','Mean availability','95% interval (approx.)','Mean p95 ms','Failed requests'],report.policies.map(p=>[
        p.routing,p.availability.mean,p.availability.lower+'–'+p.availability.upper,p.mean_p95_ms,p.total_failed
    ]));
    $('researchNote').textContent=report.method;
});
$('compare').onclick=()=>perform(async()=>{
    const ids=[...$('runs').querySelectorAll('input:checked')].map(x=>Number(x.value));
    const c=await api('/compare','POST',{ids});
    $('comparison').hidden=false;
    table($('comparisonTable'),['Metric',...c.runs.map(r=>'Run '+r.id)],c.metrics.map(r=>[r.name,...r.values]));
});
$('previous').onclick=()=>{stop();if(result){index=Math.max(0,index-1);renderTick();}};
$('next').onclick=()=>{stop();if(result){index=Math.min(result.timeline.length-1,index+1);renderTick();}};
$('tick').oninput=()=>{stop();index=Number($('tick').value)-1;renderTick();};
$('play').onclick=()=>{
    if(timer){stop();return;}
    if(!result)return;
    if(index===result.timeline.length-1)index=0;
    $('play').textContent='Pause';
    timer=setInterval(()=>{renderTick();if(index>=result.timeline.length-1)stop();else index++;},350);
};
$('export').onclick=()=>{
    if(!result)return;
    const a=element('a'),url=URL.createObjectURL(new Blob([JSON.stringify(result,null,2)],{type:'application/json'}));
    a.href=url;a.download='faultlab-topology.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
};
perform(async()=>{setConfig(await api('/example'));await refresh();});
