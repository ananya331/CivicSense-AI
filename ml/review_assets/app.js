"use strict";
const $=id=>document.getElementById(id);
const canvas=document.querySelector("canvas"),ctx=canvas.getContext("2d");
let csrf="", state={}, photo=null, boxes=null, visible=false, dirty=false, waiting=false;
let saveTimer;
let scale=1,x=0,y=0,idle;
const pointers=new Map();

function clearPhoto(){
  photo=null; boxes=null; pointers.clear();
  canvas.width=canvas.width;
}
function expanded(on){
  $("stage").classList.toggle("expanded",on);
  document.body.classList.toggle("locked",on);
  const label=on?"Exit full screen":"Full screen";
  $("full").title=label;
  $("full").setAttribute("aria-label",label);
  $("full").setAttribute("aria-pressed",String(on));
  for(const node of document.querySelectorAll("header,.heading,.nav,#form")){
    node.inert=on;
  }
  draw();
}
function signedOut(){
  $("saved").hidden=true;
  clearTimeout(idle);
  expanded(false); clearPhoto(); csrf=""; state={}; dirty=false;
  $("work").hidden=$("logout").hidden=true;
  $("login").hidden=false;
  $("note").value=$("alias").textContent=$("code").value="";
  $("options").replaceChildren(); $("counts").replaceChildren();
}
function message(text){
  $("message").textContent=text;
  $("message").hidden=!text;
  if(text) $("message").scrollIntoView({block:"nearest"});
}
function expiry(){
  clearTimeout(idle);
  idle=setTimeout(()=>{signedOut();message("Session timed out. Sign in to resume saved work.");},1800000);
}
async function request(path,data){
  const headers={"X-Review":"1","X-CSRF":csrf};
  if(data) headers["Content-Type"]="application/json";
  const res=await fetch("/"+path,{method:data?"POST":"GET",headers,
    body:data?JSON.stringify(data):undefined,credentials:"same-origin",cache:"no-store",signal:AbortSignal.timeout?AbortSignal.timeout(18000):undefined});
  if(!res.ok){
    const info=await res.json().catch(()=>({}));
    if(res.status===401) signedOut();
    if(res.status===409) $("reload").hidden=false;
    const failure=new Error(info.error||"Request failed. Check the laptop and try again.");
    failure.unauthorized=res.status===401;
    throw failure;
  }
  expiry();
  return path.startsWith("image/")?res.blob():res.json();
}
async function run(job){
  if(waiting)return;
  waiting=true; message(""); $("busy").hidden=false;
  $("busy").textContent="Working…";
  const previous=document.activeElement;
  $("work").inert=true;
  try{await job();}
  catch(error){message(error instanceof TypeError?"Connection failed. Check Wi-Fi and the laptop server.":error.message);}
  finally{
    waiting=false;
    $("busy").hidden=true;
    $("work").inert=false;
    if(previous?.isConnected)previous.focus({preventScroll:true});
  }
}
function draw(){
  if(!photo || !canvas.clientWidth || !canvas.clientHeight)return;
  const w=canvas.clientWidth,h=canvas.clientHeight,r=Math.min(window.devicePixelRatio||1,2);
  canvas.width=Math.round(w*r); canvas.height=Math.round(h*r);
  const ratio=Math.min(w/photo.width,h/photo.height)*scale;
  const maxX=Math.max(0,(ratio*photo.width-w)/2),maxY=Math.max(0,(ratio*photo.height-h)/2);
  x=Math.max(-maxX,Math.min(maxX,x)); y=Math.max(-maxY,Math.min(maxY,y));
  ctx.scale(r,r);ctx.translate(w/2+x,h/2+y);ctx.scale(ratio,ratio);
  ctx.translate(-photo.width/2,-photo.height/2);
  ctx.drawImage(photo,0,0);
  if(visible && boxes){
    for(const [label,l,t,right,bottom] of boxes){
      const color=label==="D40"?"#ff8c1a":"#00efff";
      ctx.strokeStyle="#07131f";
      ctx.lineWidth=5/ratio;
      ctx.strokeRect(l,t,right-l,bottom-t);
      ctx.strokeStyle=color;ctx.lineWidth=2.5/ratio;
      ctx.strokeRect(l,t,right-l,bottom-t);
      ctx.fillStyle=color;ctx.fillRect(l,t,40/ratio,18/ratio);
      ctx.font="bold "+(12/ratio)+"px sans-serif";
      ctx.fillStyle="#102332";ctx.fillText(label,l+2/ratio,t+13/ratio);
    }
  }
}
function zoom(factor,cx=0,cy=0){
  const z=Math.min(6,Math.max(1,scale*factor));
  x=(x-cx)*z/scale+cx;y=(y-cy)*z/scale+cy;scale=z;draw();
}
function fit(){scale=1;x=y=0;draw();}
function gesture(){
  const [a,b]=pointers.values();
  if(!b)return [a.clientX,a.clientY,0];
  return [(a.clientX+b.clientX)/2,(a.clientY+b.clientY)/2,Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY)];
}
canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);pointers.set(e.pointerId,e);};
canvas.onpointerup=canvas.onpointercancel=canvas.onlostpointercapture=e=>pointers.delete(e.pointerId);
canvas.onpointermove=e=>{
  if(!pointers.has(e.pointerId))return;
  const [ax,ay,ad]=gesture(); pointers.set(e.pointerId,e);
  const [bx,by,bd]=gesture(),rect=canvas.getBoundingClientRect();
  x+=bx-ax;y+=by-ay;
  zoom(ad?bd/ad:1,bx-rect.left-rect.width/2,by-rect.top-rect.height/2);
};
canvas.onkeydown=e=>{
  const actions={ArrowLeft:()=>x+=40,ArrowRight:()=>x-=40,ArrowUp:()=>y+=40,ArrowDown:()=>y-=40,
    "+":()=>zoom(1.5),"-":()=>zoom(1/1.5),"0":fit};
  if(Object.hasOwn(actions,e.key)){e.preventDefault();actions[e.key]();draw();}
};
$("minus").onclick=()=>zoom(1/1.5);
$("plus").onclick=()=>zoom(1.5);
$("reset").onclick=fit;
$("full").onclick=()=>expanded(!$("stage").classList.contains("expanded"));
document.addEventListener("keydown",e=>{if(e.key==="Escape")expanded(false);});
new ResizeObserver(draw).observe(canvas);
$("show").onclick=()=>{
  visible=!visible;$("show").textContent=visible?"Hide boxes":"Show boxes";draw();
};

function choice(){return document.querySelector('input[name="decision"]:checked')?.value;}
function confirmDiscard(){return !dirty||confirm("Discard this unsaved review?");}
async function openImage(index=null){
  const current=await request("api/open",{index});
  let next=null;
  if(current.view){
    const blob=await request("image/"+current.view);
    const url=URL.createObjectURL(blob);
    try{next=new Image();next.src=url;await next.decode();}
    finally{URL.revokeObjectURL(url);}
  }
  state=current;clearPhoto();photo=next;dirty=false;visible=false;
  $("grid").hidden=!next;$("finished").hidden=!!next;
  $("progress").value=current.count;$("progress").max=current.total;
  $("summary").textContent=current.count+" / "+current.total+" saved";
  $("counts").replaceChildren();
  if(current.overall){
    const line=document.createElement("div"),value=document.createElement("b");
    value.textContent=current.combined+" / "+current.overall;
    line.append("Team saved",value);$("counts").append(line);
  }
  for(const el of document.querySelectorAll('input[name="decision"]')){
    el.checked=false;
    const line=document.createElement("div"),value=document.createElement("b");
    value.textContent=current.counts[el.value]||0;line.append(el.value,value);$("counts").append(line);
  }
  $("note").value="";$("action").disabled=false;
  $("show").hidden=$("legend").hidden=$("reload").hidden=true;
  $("show").textContent="Hide boxes";
  if(!next)return;
  $("position").textContent=current.split.toUpperCase()+" • "+(current.index+1)+(current.saved?" • REVISION":"");
  $("question").textContent="Is a pothole visible?";
  $("guide").textContent="Inspect first. A cracked road can have no potholes.";
  $("action").textContent="Compare source boxes";
  fit();
  $("stage").scrollIntoView({block:"nearest"});
}
async function session(){
  const user=await request("api/session");
  csrf=user.csrf;$("alias").textContent=user.alias;
  document.querySelector(".heading small").textContent="Reviewer · "+user.alias;
  $("options").replaceChildren();
  for(const text of user.choices){
    const label=document.createElement("label"),radio=document.createElement("input");
    radio.type="radio";radio.name="decision";radio.value=text;
    label.className="option";label.append(radio,text);$("options").append(label);
  }
  $("login").hidden=true;$("work").hidden=$("logout").hidden=false;
  await openImage();
}
$("options").onchange=$("note").oninput=()=>dirty=true;
$("signin").onsubmit=e=>{e.preventDefault();run(async()=>{
  const code=$("code").value.trim();$("code").value="";
  await request("api/login",{code});await session();
});};
$("logout").onclick=()=>{if(confirmDiscard())run(async()=>{await request("api/logout",{});signedOut();});};
$("action").onclick=()=>run(async()=>{
  if(!choice())throw new Error("Choose a decision first.");
  const payload={view:state.view,choice:choice()};
  if(!boxes){
    const result=await request("api/reveal",payload);
    boxes=result.boxes;visible=true;$("show").hidden=$("legend").hidden=false;
    $("question").textContent="Confirm your decision";
    const count=boxes.filter(b=>b[0]==="D40").length;
    $("guide").textContent=count+" D40 "+(count===1?"box":"boxes")+". Check missed or incorrect markings. Explain disagreements.";
    $("action").textContent="Save and continue";draw();
    $("stage").scrollIntoView({block:"nearest"});return;
  }
  await request("api/save",{...payload,note:$("note").value});
  $("saved").textContent="Review saved";
  $("saved").hidden=false;
  clearTimeout(saveTimer);
  saveTimer=setTimeout(()=>$("saved").hidden=true,3000);
  dirty=false;$("action").disabled=true;$("reload").hidden=false;
  await openImage();
});
for(const [id,delta] of [["prev",-1],["next",1],["resume",null],["reload",0],["restart",0]]){
  $(id).onclick=()=>{if(confirmDiscard())run(()=>openImage(id==="restart"?0:delta===null?null:(state.index+delta+state.total)%state.total));};
}
window.onbeforeunload=e=>{if(dirty){e.preventDefault();e.returnValue="";}};
window.onpageshow=e=>{if(e.persisted)location.reload();};
window.onpagehide=()=>{if(!dirty)signedOut();};
$("security").textContent=location.protocol==="https:"?"Private HTTPS session. Sign out when finished.":"HTTP is unencrypted. Use only on this laptop or a trusted private network.";
run(async()=>{try{await session();}catch(e){if(!e.unauthorized)throw e;}});

