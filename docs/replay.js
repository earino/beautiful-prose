"use strict";
const el = id => document.getElementById(id);
const {duration,nodes,drafts} = recording;
const {min,max}=Math;
const checks=["fidelity","integrity","voice","reader"];
const names={director:"Director",craft:"Craft",final:"Final edit",repair:"Repair",fidelity:"Fidelity",integrity:"Integrity",voice:"Voice",reader:"Reader",record:"Decision",approved:"Approved"};
const labels={};
let playing=false, time=0, last=0, frame, stage=-1, version=-1;
const first=nodes[10].start, second=nodes[21].start;
const veto=nodes[15].end, approved=nodes[26].end;
const phases=[
  [0,"Original","Read the whole draft","The director maps the claims in this fictional library study. The opening tells us what a shelf interval is. The last sentence takes a long time to say where the data came from."],
  [nodes[3].start,"Craft","Shorten the ending","This light edit skipped the paragraph contest. The craft editor looks for a simpler way to describe the calculation."],
  [nodes[4].end,"Test edit","Plant one problem","The editor shortened the last sentence. Now we ask the final editor to move the definition below the example and keep a concise ending."],
  [nodes[7].end,"First review","Read it without the definition","The method now comes first. The reader has to infer what “shelf interval” means. Four checks run in parallel. Only the blind reader votes on which version reads better."],
  [veto,"Reader veto","Send it back","The reader preferred the original order but liked the shorter ending. That one vote stops the edit. The repair agent receives the original, the candidate and the objections."],
  [nodes[18].end,"Second review","Keep the useful change","The definition is back at the top. The shorter sentence survives. Fresh reviewers compare this draft with the original, including the original wordy ending."],
  [approved,"Graph approved","One sentence changed","The reader preferred the repaired draft. The other checks passed. The first three sentences match the original exactly. Only the shorter ending remains."]
];
const jumps=[["Start",0],["Edit",2],["Veto",4],["Repair",5],["Result",6]];
const destinations={director:0,craft:nodes[3].start,final:nodes[4].end,repair:veto,record:veto,approved:duration};
for(const [id,title] of Object.entries(names)){
  const label=document.createElement("button");
  label.textContent=title;
  label.onclick=()=>seek(destinations[id]??(time>=second?second:first));
  el("titles").append(label);
  labels[id]=label;
}
const draw=window.paperScene(el("space"),labels);
let compare=false;
for(const [name,index] of jumps){
  const button=document.createElement("button");
  button.textContent=name;
  button.onclick=()=>seek(index===6?duration:phases[index][0]);
  el("jumps").append(button);
}
for(const [ms] of phases.slice(1,-1)){
  const tick=document.createElement("i");
  tick.style.left=100*ms/duration+"%";
  el("ticks").append(tick);
}
for(const node of nodes){
  const row=el("events").insertRow();
  for(const value of [node.name,(node.start/1000).toFixed(3),(node.end/1000).toFixed(3)])row.insertCell().textContent=value;
}
function manuscript(v){
  version=v;
  el("compare").disabled=v===0;
  if (!v) compare=false;
  el("compare").textContent=compare?"Back to draft":"View original";
  el("compare").setAttribute("aria-pressed",String(compare));
  if(compare)v=0;
  el("version").textContent=["Original","Craft edit","Test edit","Repaired"][v];
  el("delta").textContent=["Four sentences","Shorter ending","Order changed · shorter ending","Order restored · shorter ending"][v];
  el("draft").replaceChildren();
  drafts[v].split(/(?<=\.) /).forEach((sentence,i)=>{
    const part=document.createElement("p");
    part.textContent=sentence;
    if(v && i===3)part.className="edited";
    if(i===0||i===2)part.className=v===2?"moved":v===3?"moved fixed":"";
    el("draft").append(part);
  });
}
function frameAt(t){
  const next=phases.filter(p=>t>=p[0]).length-1;
  if(stage!==next){
    stage=next;
    el("phase").textContent="0"+(stage+1)+" / 07   ·   "+phases[stage][1];
    el("headline").textContent=phases[stage][2];
    el("caption").textContent=phases[stage][3];
    for(const [i,button] of Array.from(el("jumps").children).entries()){
      button.setAttribute("aria-current",String(stage>=jumps[i][1] && stage<(jumps[i+1]?.[1]??7)));
    }
  }
  const v=stage<2?0:stage===2?1:stage<5?2:3;
  if(version!==v)manuscript(v);
  el("seek").value=t/1000;
  el("clock").textContent=(t/1000).toFixed(1)+" / 45.8s";
  const states={},lit={},sheets=[];
  const phase=(start,end)=>max(0,min(1,(t-start)/(end-start)));
  const sheet=(path,progress=1,red=false)=>sheets.push({path,progress,red});
  for(const [name,node] of [["director",0],["craft",3],["final",6],["repair",17]]){
    if(t>=nodes[node].start)states[name]=t>=nodes[node].end?"done":"active";
  }
  if(t<nodes[3].start){states.director="active";sheet("director")}
  else if(t<nodes[4].end)sheet("craft",phase(nodes[3].start,nodes[3].start+1450));
  else if(t<nodes[7].end)sheet("final",phase(nodes[4].end,nodes[4].end+1450));
  else if(t>=veto && t<nodes[18].end){
    sheet("repair",phase(veto,veto+2500),true);
    states.repair="active";
    lit.repair="veto";
  }
  if(t>=nodes[3].start)lit.craft="done";
  if(t>=nodes[4].end)lit.final="done";
  const retry=t>=nodes[18].end;
  const start=retry?second:first;
  const stop=retry?approved:veto;
  const round=retry?21:10;
  if(t>=nodes[7].end){
    const route=retry?"again":"first";
    lit[route]="done";
    if(t<start+630)sheet(route,phase(phases[retry?5:3][0],start+630));
    checks.forEach((name,i)=>{
      const node=nodes[round+i];
      const result=!retry&&name==="reader"?"veto":"done";
      const status=t>=node.end?result:t>=node.start?"active":"idle";
      states[name]=status;
      if(t>=start+630 && t<stop){
        if(t<stop-900)sheet("in"+name,phase(start+630,start+1950));
        else sheet("out"+name,phase(stop-900,stop),result==="veto");
      }
      if(t>=start)lit["in"+name]="done";
      if(t>=node.end)lit["out"+name]=result;
    });
    if(t>=veto)states.record=retry?"active":"veto";
    if(t>=approved){
      states.record=states.approved="done";
      lit.approved="done";
      sheet("approved");
    }
  }
  const voteText=checks.map(name=>names[name]+" "+({idle:"…",active:"…",done:"✓",veto:"×"}[states[name]]||"")).join("");
  if(el("votes").dataset.state!==voteText){
    el("votes").dataset.state=voteText;
    el("votes").replaceChildren();
    if(stage>=3)for(const id of checks){
      const badge=document.createElement("span");
      const state=states[id];
      badge.className=state==="done"?"yes":state==="veto"?"no":"";
      badge.textContent=names[id]+" · "+(state==="done"?"pass":state==="veto"?"veto":"pending");
      el("votes").append(badge);
    }
  }
  const meters={};
  for(const node of nodes) if(node.start<=t && node.end>=t){
    meters[node.name]=phase(node.start,node.end);
  }
  draw({time:t,states,sheets,lit,meters});
}
function pause(){
  playing=false;
  cancelAnimationFrame(frame);
  el("play").textContent=time>=duration?"↻ Replay":"▶ Play";
}
function seek(ms){
  resumeDraft();
  time=max(0,min(duration,ms));
  pause();
  frameAt(time);
}
function tick(now){
  time=min(duration,time+(now-last)*Number(el("rate").value));
  last=now;
  frameAt(time);
  if(time>=duration)pause();
  else frame=requestAnimationFrame(tick);
}
el("play").onclick=()=>{
  if(playing)return pause();
  resumeDraft();
  if(time>=duration)time=0;
  const player=document.querySelector(".player").getBoundingClientRect();
  if(player.top>8 && player.bottom>innerHeight)window.scrollBy({top:player.top-5,behavior:"instant"});
  playing=true;
  el("play").textContent="Ⅱ Pause";
  last=performance.now();
  frame=requestAnimationFrame(tick);
};
el("back").onclick=()=>seek(phases[max(0,stage-1)][0]);
el("forward").onclick=()=>seek(phases[min(6,stage+1)][0]);
el("seek").oninput=e=>seek(Number(e.target.value)*1000);
el("compare").onclick=()=>{pause();compare=!compare;manuscript(version)};
function resumeDraft(){if(compare){compare=false;manuscript(version)}}
document.addEventListener("visibilitychange",()=>{if(document.hidden)pause()});
frameAt(0);
