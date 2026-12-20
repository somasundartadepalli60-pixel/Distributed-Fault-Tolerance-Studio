'use strict';
const $=id=>document.getElementById(id);
const exportsByKind={};
let working=false;
function node(tag,value){
    const e=document.createElement(tag);
    if(value!==undefined)e.textContent=String(value);
    return e;
}
function status(message,error=false){
    $('status').textContent=message;
    $('status').classList.toggle('error',error);
}
async function request(path,data){
    const options=data===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)};
    const response=await fetch('/api/reliability'+path,options);
    const result=await response.json();
    if(!response.ok){
        throw Error(Array.isArray(result.detail)?result.detail.map(e=>e.loc.join('.')+': '+e.msg).join('; '):result.detail||'Analysis failed');
    }
    return result;
}
function read(){
    return JSON.parse($('model').value);
}
function selectComponents(model){
    const names=[...(model.components||[]),...(model.common_causes||[])].map(x=>x.name);
    const previous=$('component').value;
    $('component').replaceChildren(...names.map(name=>{
        const op=node('option',name);
        op.value=name;
        return op;
    }));
    if(names.includes(previous))$('component').value=previous;
}
async function work(callback){
    if(working)return;
    working=true;
    const buttons=[...document.querySelectorAll('button')];
    buttons.forEach(b=>b.disabled=true);
    try{
        status('Calculating…');
        await callback();
        status('Ready.');
    }catch(e){
        status(e.message,true);
    }finally{
        working=false;
        buttons.forEach(b=>b.disabled=false);
    }
}
function table(target,headers,rows){
    const t=node('table'),head=node('thead'),tr=node('tr');
    headers.forEach(v=>tr.append(node('th',v)));
    head.append(tr);
    t.append(head);
    const body=node('tbody');
    for(const row of rows){
        const line=node('tr');
        row.forEach(v=>line.append(node('td',v??'—')));
        body.append(line);
    }
    t.append(body);
    target.replaceChildren(t);
}
function metric(label,value){
    const card=node('div');
    card.className='metric';
    card.append(node('span',label),node('strong',value));
    return card;
}
const percent=value=>value===null?'Not enumerated':(100*value).toFixed(5)+'%';
function showAnalysis(result){
    exportsByKind.analysis=result;
    $('analysis').hidden=false;
    $('metrics').replaceChildren(
        metric('Exact probability',percent(result.exact)),
        metric('Monte Carlo estimate',percent(result.estimate)),
        metric('95% lower bound',percent(result.confidence_interval[0])),
        metric('95% upper bound',percent(result.confidence_interval[1])),
        metric('Samples',result.samples)
    );
    $('gates').replaceChildren(...result.gates.map(gate=>{
        const card=node('div');
        card.className='gate';
        card.append(node('strong',gate.gate),node('small',gate.kind+' · '+gate.required+' of '+gate.inputs.length),
                    node('p',gate.inputs.join(' · ')));
        return card;
    }));
    $('importance').replaceChildren(...result.importance.map(row=>{
        const line=node('div');
        line.className='importance-row';
        const bar=node('progress');
        bar.max=1;
        bar.value=Math.max(0,row.importance);
        bar.setAttribute('aria-label',row.event+' importance');
        line.append(node('span',row.event),bar,node('span',row.importance.toFixed(6)));
        return line;
    }));
    table($('cuts'),['Failure order','Unavailable events'],
          result.cut_sets.cuts.map(cut=>[cut.length,cut.join(' + ')]));
    $('cutNote').textContent='Checked '+result.cut_sets.checked+' combinations; importance: '+result.importance_method+
        (result.cut_sets.truncated?' (cut list truncated).':'.');
}
function drawMission(result){
    const canvas=$('missionChart'),ctx=canvas.getContext('2d');
    ctx.clearRect(0,0,canvas.width,canvas.height);
    const x=35,y=50,w=canvas.width-70,h=80;
    ctx.fillStyle='#4caa93';
    ctx.fillRect(x,y,w,h);
    result.outages.forEach(outage=>{
        ctx.fillStyle='#d15e68';
        ctx.fillRect(x+w*outage.begin_hours/result.mission_hours,y,
                     Math.max(1,w*outage.duration_hours/result.mission_hours),h);
    });
    ctx.fillStyle='#40556b';
    ctx.font='13px system-ui';
    for(let i=0;i<=4;i++){
        const xx=x+w*i/4;
        ctx.fillText(Math.round(result.mission_hours*i/4)+'h',Math.min(xx,canvas.width-55),y+h+22);
    }
    ctx.fillText('Green: available · Red: outage',x,25);
}
function showMission(result){
    exportsByKind.mission=result;
    $('missionResults').hidden=false;
    $('missionMetrics').replaceChildren(
        metric('Availability',percent(result.availability)),
        metric('Downtime hours',result.down_hours.toFixed(3)),
        metric('Outages',result.outage_count),
        metric('Longest outage',result.longest_outage_hours.toFixed(3)+' h'),
        metric('Transitions',result.events_processed)
    );
    drawMission(result);
    table($('outages'),['Start (h)','End (h)','Duration (h)','Cause','Recovered'],
          result.outages.map(r=>[r.begin_hours.toFixed(3),r.end_hours.toFixed(3),r.duration_hours.toFixed(3),r.cause,r.recovered]));
    table($('missionEvents'),['Time (h)','Event','Target','System available'],
          result.events.map(r=>[r.time_hours,r.type,r.target,r.system_up]));
}
function showSweep(rows){
    exportsByKind.sweep=rows;
    $('sweepResults').hidden=false;
    table($('sweepTable'),['Multiplier','Failure rate','Component availability','System availability','Method'],
          rows.map(r=>[r.factor,r.failure_rate.toFixed(6),percent(r.component_availability),percent(r.system_availability),r.method]));
    const canvas=$('sweepChart'),ctx=canvas.getContext('2d');
    ctx.clearRect(0,0,canvas.width,canvas.height);
    const ordered=[...rows].sort((a,b)=>a.factor-b.factor);
    const low=Math.min(...ordered.map(r=>r.system_availability));
    const high=Math.max(...ordered.map(r=>r.system_availability));
    const lo=Math.min(...ordered.map(r=>r.factor));
    const hi=Math.max(...ordered.map(r=>r.factor));
    const x=90,y=15,w=canvas.width-120,h=canvas.height-50;
    const spread=Math.max(1e-8,high-low);
    for(let i=0;i<=4;i++){
        const yy=y+h*i/4;
        ctx.strokeStyle='#dce5ed';
        ctx.beginPath();
        ctx.moveTo(x,yy);
        ctx.lineTo(x+w,yy);
        ctx.stroke();
        ctx.fillStyle='#64748b';
        ctx.font='12px system-ui';
        ctx.fillText(percent(high-spread*i/4),3,yy+4);
    }
    ctx.strokeStyle='#156b9b';
    ctx.lineWidth=3;
    ctx.beginPath();
    ordered.forEach((r,i)=>{
        const xx=x+w*(r.factor-lo)/Math.max(1e-8,hi-lo),yy=y+h*(high-r.system_availability)/spread;
        if(i===0)ctx.moveTo(xx,yy);
        else ctx.lineTo(xx,yy);
    });
    ctx.stroke();
    ctx.fillStyle='#64748b';
    ctx.fillText(lo+'×',x,canvas.height-10);
    ctx.fillText(hi+'×',x+w-30,canvas.height-10);
}
async function load(){
    const model=await request('/example');
    $('model').value=JSON.stringify(model,null,2);
    selectComponents(model);
}
$('example').onclick=()=>work(load);
$('model').onchange=()=>{
    try{selectComponents(read());}catch(error){status(error.message,true);}
};
$('analyze').onclick=()=>work(async()=>{
    const model=read();
    showAnalysis(await request('/analyze',{model,mode:$('mode').value,cut_order:Number($('order').value)}));
});
$('mission').onclick=()=>work(async()=>showMission(await request('/mission',read())));
$('sweep').onclick=()=>work(async()=>{
    const factors=$('factors').value.split(',').map(x=>Number(x.trim()));
    if(factors.some(x=>!Number.isFinite(x)||x<=0))throw Error('Enter finite positive multipliers');
    showSweep(await request('/sweep',{model:read(),component:$('component').value,factors}));
});
document.querySelectorAll('[data-export]').forEach(button=>{
    button.onclick=()=>{
        const kind=button.dataset.export,result=exportsByKind[kind];
        if(!result)return;
        const url=URL.createObjectURL(new Blob([JSON.stringify(result,null,2)],{type:'application/json'}));
        const link=node('a');
        link.href=url;
        link.download='reliability-'+kind+'.json';
        link.click();
        setTimeout(()=>URL.revokeObjectURL(url),1000);
    };
});
work(load);
