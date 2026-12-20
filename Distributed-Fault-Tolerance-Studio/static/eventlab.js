'use strict';
const $=id=>document.getElementById(id);
let experiment=null;
let current=null;
let busy=false;
const mainButtons=['example','preview','save','update','policies','compare'];

function e(tag,text){
    const node=document.createElement(tag);
    if(text!==undefined)node.textContent=String(text);
    return node;
}
function setStatus(message,error=false){
    $('status').textContent=message;
    $('status').classList.toggle('error',error);
}
async function api(path,method='GET',data){
    const options={method};
    if(data!==undefined){
        options.headers={'Content-Type':'application/json'};
        options.body=JSON.stringify(data);
    }
    const response=await fetch('/api/eventlab'+path,options);
    const payload=await response.json();
    if(!response.ok){
        const detail=payload.detail;
        throw Error(Array.isArray(detail)?detail.map(x=>x.loc.join('.')+': '+x.msg).join('; '):detail||'Request failed');
    }
    return payload;
}
function readConfig(){
    return JSON.parse($('configuration').value);
}
function showConfig(config,label){
    $('configuration').value=JSON.stringify(config,null,2);
    $('label').value=label||config.title;
}
async function action(callback){
    if(busy)return;
    busy=true;
    const buttons=[...mainButtons.map($),...document.querySelectorAll('.item button')];
    buttons.forEach(button=>button.disabled=true);
    try{
        setStatus('Running…');
        await callback();
        setStatus('Ready.');
    }catch(error){
        setStatus(error.message,true);
    }finally{
        busy=false;
        [...mainButtons.map($),...document.querySelectorAll('.item button')].forEach(button=>button.disabled=false);
        $('update').disabled=!experiment;
    }
}
function makeButton(label,callback){
    const button=e('button',label);
    button.onclick=()=>action(callback);
    return button;
}
function table(target,headers,rows){
    const tbl=e('table'),head=e('thead'),tr=e('tr');
    headers.forEach(x=>tr.append(e('th',x)));
    head.append(tr);
    tbl.append(head);
    const tbody=e('tbody');
    rows.forEach(row=>{
        const line=e('tr');
        row.forEach(value=>line.append(e('td',value??'—')));
        tbody.append(line);
    });
    tbl.append(tbody);
    target.replaceChildren(tbl);
}
function historyItem(row,isRun){
    const item=e('div');
    item.className='item';
    if(isRun){
        const check=e('input');
        check.type='checkbox';
        check.value=row.id;
        check.setAttribute('aria-label','Select run '+row.id);
        item.append(check);
    }
    const title=e('strong',row.label);
    title.append(e('small',isRun?'#'+row.id+' · '+(100*row.availability).toFixed(1)+'% available':'Revision '+row.revision));
    item.append(title);
    item.append(makeButton('Open',async()=>{
        if(isRun){
            show((await api('/results/'+row.id)).payload);
        }else{
            experiment=await api('/experiments/'+row.id);
            showConfig(experiment.configuration,experiment.label);
        }
    }));
    if(!isRun){
        item.append(makeButton('Run',async()=>{
            const record=await api('/experiments/'+row.id+'/execute','POST',{});
            show(record.payload);
            await refresh();
        }));
    }
    item.append(makeButton('Delete',async()=>{
        if(!confirm('Delete this '+(isRun?'result':'experiment and saved results')+'?'))return;
        await api((isRun?'/results/':'/experiments/')+row.id,'DELETE');
        if(!isRun&&experiment?.id===row.id)experiment=null;
        await refresh();
    }));
    return item;
}
async function refresh(){
    const [experiments,runs]=await Promise.all([api('/experiments'),api('/results')]);
    $('experiments').replaceChildren(...experiments.map(row=>historyItem(row,false)));
    $('runs').replaceChildren(...runs.map(row=>historyItem(row,true)));
    if(!experiments.length)$('experiments').append(e('p','No saved experiments.'));
    if(!runs.length)$('runs').append(e('p','No saved results.'));
}
function box(label,value){
    const item=e('div');
    item.className='metric';
    item.append(e('span',label),e('strong',value));
    return item;
}
function plot(id,timeline,series){
    const canvas=$(id),ctx=canvas.getContext('2d');
    ctx.clearRect(0,0,canvas.width,canvas.height);
    const padding=46;
    const w=canvas.width-padding-22,h=canvas.height-58;
    const last=Math.max(1,timeline.at(-1)?.time_ms||0);
    let max=1;
    series.forEach(s=>timeline.forEach(r=>max=Math.max(max,s.value(r))));
    ctx.font='12px system-ui';
    for(let i=0;i<=4;i++){
        const y=16+h*i/4;
        ctx.strokeStyle='#dbe5ec';
        ctx.beginPath();
        ctx.moveTo(padding,y);
        ctx.lineTo(padding+w,y);
        ctx.stroke();
        ctx.fillStyle='#607189';
        ctx.fillText(Math.round(max*(1-i/4)),8,y+4);
    }
    for(const [i,item] of series.entries()){
        ctx.strokeStyle=item.color;
        ctx.lineWidth=2.5;
        ctx.beginPath();
        timeline.forEach((row,index)=>{
            const x=padding+w*row.time_ms/last;
            const y=16+h*(1-item.value(row)/max);
            if(index===0)ctx.moveTo(x,y);
            else ctx.lineTo(x,y);
        });
        ctx.stroke();
        ctx.fillStyle=item.color;
        ctx.fillText(item.name,padding+i*135,canvas.height-12);
    }
}
function drawCapacity(){
    if(!current)return;
    const name=$('service').value;
    const value=(row,key)=>row.services.find(x=>x.service===name)?.[key]||0;
    plot('capacity',current.timeline,[
        {name:'Active',color:'#166b9c',value:r=>value(r,'active')},
        {name:'Queued',color:'#d59328',value:r=>value(r,'queued')},
        {name:'Online replicas',color:'#19866e',value:r=>value(r,'online')},
        {name:'Open breakers',color:'#c74f58',value:r=>value(r,'breakers_open')},
    ]);
}
function drawTrace(){
    const trace=current?.traces.find(r=>r.id===Number($('trace').value));
    table($('traceEvents'),['Time (ms)','Event','Replica','Attempt','Reason'],
          (trace?.events||[]).map(x=>[x.time_ms,x.event,x.replica,x.attempt,x.reason]));
}
function show(result){
    current=result;
    $('results').hidden=false;
    const s=result.summary;
    $('metrics').replaceChildren(
        box('Availability',(100*s.availability).toFixed(2)+'%'),
        box('Completed',s.completed),
        box('Failed',s.failed),
        box('Pending',s.pending),
        box('p95 latency',s.p95_ms+' ms'),
        box('Retry attempts',s.retry_attempts),
        box('Scale up events',s.autoscale_up),
        box('Error budget',s.remaining_error_budget)
    );
    plot('outcomes',result.timeline,[
        {name:'Arrived',color:'#6886a4',value:r=>r.arrived},
        {name:'Completed',color:'#19866e',value:r=>r.completed},
        {name:'Failed',color:'#c74f58',value:r=>r.failed},
    ]);
    $('service').replaceChildren(...result.configuration.services.map(s=>{
        const o=e('option',s.name);
        o.value=s.name;
        return o;
    }));
    drawCapacity();
    table($('flows'),['Flow','Arrived','Completed','Failed','Pending','p95 ms','Within SLO'],
          result.flows.map(r=>[r.name,r.arrived,r.completed,r.failed,r.pending,r.p95_ms,r.within_slo]));
    table($('replicas'),['Replica','Region','Online','Completed','Failed','Utilization','Breaker','Transitions'],
          result.replicas.map(r=>[r.replica,r.region,r.online,r.completed,r.failed,(100*r.utilization).toFixed(1)+'%',r.breaker,JSON.stringify(r.breaker_transitions)]));
    table($('events'),['Time (ms)','Event','Target','Value'],
          result.events.map(r=>[r.time_ms,r.kind,r.target||r.service||r.replica,r.fault||r.value||r.region]));
    $('trace').replaceChildren(...result.traces.map(r=>{
        const option=e('option','#'+r.id+' · '+r.flow+' · '+r.status);
        option.value=r.id;
        return option;
    }));
    drawTrace();
}
function showComparison(result){
    $('comparison').hidden=false;
    const names=result.ids?result.ids.map(x=>'Run '+x):result.policies;
    table($('comparisonTable'),['Metric',...names],result.metrics.map(row=>[row.metric,...row.values]));
}
$('example').onclick=()=>action(async()=>{
    experiment=null;
    showConfig(await api('/example'));
});
$('preview').onclick=()=>action(async()=>show(await api('/preview','POST',readConfig())));
$('save').onclick=()=>action(async()=>{
    experiment=await api('/experiments','POST',{label:$('label').value,configuration:readConfig()});
    await refresh();
});
$('update').onclick=()=>action(async()=>{
    if(!experiment)return;
    experiment=await api('/experiments/'+experiment.id,'PUT',{
        label:$('label').value,configuration:readConfig(),revision:experiment.revision,
    });
    await refresh();
});
$('policies').onclick=()=>action(async()=>showComparison(await api('/compare-policies','POST',readConfig())));
$('compare').onclick=()=>action(async()=>{
    const ids=[...$('runs').querySelectorAll('input:checked')].map(x=>Number(x.value));
    showComparison(await api('/compare-results','POST',{ids}));
});
$('service').onchange=drawCapacity;
$('trace').onchange=drawTrace;
$('download').onclick=()=>{
    if(!current)return;
    const url=URL.createObjectURL(new Blob([JSON.stringify(current,null,2)],{type:'application/json'}));
    const link=e('a');
    link.href=url;
    link.download='eventlab-result.json';
    link.click();
    setTimeout(()=>URL.revokeObjectURL(url),1000);
};
action(async()=>{
    showConfig(await api('/example'));
    await refresh();
});
