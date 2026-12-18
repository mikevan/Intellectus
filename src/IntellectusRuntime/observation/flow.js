"use strict";
const observationTimeFormat = new Intl.DateTimeFormat("en-US", {
  year:"numeric", month:"short", day:"numeric",
  hour:"numeric", minute:"2-digit", second:"2-digit", timeZoneName:"short",
});
function formatObservationTime(value) {
  if(!value) return "";
  const date=new Date(value);
  return Number.isNaN(date.getTime()) ? value : observationTimeFormat.format(date);
}
function flowViewer(root,graph,session,archive=false) {
  const el=(tag,text,cls)=>{
    const x=document.createElement(tag);
    if(text!=null)x.textContent=text;
    if(cls)x.className=cls;
    return x;
  };
  function button(text,action,cls){
    const x=el("button",text,cls);x.type="button";x.onclick=action;return x;
  }
  function svg(tag,attrs,text){
    const x=document.createElementNS("http://www.w3.org/2000/svg",tag);
    for(const [k,v] of Object.entries(attrs))x.setAttribute(k,v);
    if(text!=null)x.textContent=text;
    return x;
  }
  const palette=[
    ["Evidence","#236088","#edf5fd"],["Interpretation","#7156a1","#f5f0fc"],
    ["Projection","#995712","#fff6e4"],["Review","#006653","#eaf8f1"],
    ["Withheld","#a43d30","#fff0ed"]
  ];
  function color(n){
    if(["Withheld","Blocked","Interrupted","Tool error"].includes(n.status))return palette[4];
    if(["Projected","Conditional"].includes(n.status))return palette[2];
    if(["Condition","Draft","Tool request"].includes(n.kind))return palette[1];
    if(["Council","Decision","Specialist","Reply","Disposition"].includes(n.kind))return palette[3];
    return palette[0];
  }
  let revision=graph.steps.length, follow=true, selected, overview=false, zoom=1,back=[],fit=false;
  function initial(){
    return graph.nodes.find(n=>n.kind==="Draft")?.id??0;
  }
  selected=initial();
  function pick(id){
    if(id!==selected)back.push(selected);
    selected=id;draw();
  }
  function move(i){
    follow=i===graph.steps.length;
    revision=i;selected=graph.steps[i-1].node;back=[];draw();
  }
  function save(){
    const sheet=Array.from(document.styleSheets).find(s=>s.href?.endsWith("/flow.css"));
    if(!sheet)return;
    const css=Array.from(sheet.cssRules,r=>r.cssText).join("\n");
    const data=JSON.stringify(graph).replaceAll("<","\\u003c");
    const source='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'+
      '<title>Intellectus · Private behavioral flow</title><style>body{background:#f2f6f4;margin:3%;max-width:1550px}'+css+'</style>'+
      '<div id="flow"></div><script>('+flowViewer.toString()+')(document.getElementById("flow"),'+data+',"saved",true);<\/script></html>';
    const a=el("a");a.href=URL.createObjectURL(new Blob([source],{type:"text/html"}));
    a.download="private-behavioral-flow.html";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),30000);
  }
  function draw(){
    root.replaceChildren();
    if(!revision){root.append(el("p","The first request will start a behavioral flow.","note"));return;}
    const head=el("div",null,"fhead"),caption=el("div");
    caption.append(el("small",archive?"Intellectus  /  Private snapshot":"Private observer  /  Session history"),el("h2","Behavioral flow"));
    const actions=el("div",null,"frow");
    if(!archive)actions.append(button("Save private flow",save));
    const counter=el("p","Revision "+revision+" of "+graph.steps.length);
    actions.prepend(counter);head.append(caption,actions);
    const steps=el("div",null,"steps");
    graph.steps.forEach((s,i)=>{
      if(i)steps.append(el("span","→"));
      const b=button(graph.nodes[s.node].label,()=>move(i+1),revision===i+1?"on":"");
      b.prepend(el("span","T"+s.turn+" · "+String(i+1).padStart(2,"0")));
      b.title=formatObservationTime(s.at);b.setAttribute("aria-pressed",revision===i+1);
      steps.append(b);
    });
    const nodes=graph.nodes.filter(n=>n.revision<=revision);
    const edges=graph.edges.filter(e=>e.revision<=revision);
    const n=nodes[selected];
    const controls=el("div",null,"controls");
    const history=button("← Back",()=>{selected=back.pop();draw()});history.disabled=!back.length;
    const jump=el("select");jump.setAttribute("aria-label","Inspect a node");
    for(const node of nodes)jump.add(new Option((node.id+1)+" · "+node.label,node.id));
    jump.value=selected;jump.onchange=()=>pick(Number(jump.value));
    function mode(on){overview=on;fit=on;zoom=1;draw()}
    controls.append(button("Connections",()=>mode(false),!overview?"on":""),button("Full graph",()=>mode(true),overview?"on":""),
      history,jump,el("span",null,"grow"),
      button("−",()=>{fit=false;zoom=Math.max(.25,zoom-.25);draw()}),
      button(fit?"100%":overview?"Fit graph":Math.round(zoom*100)+"%",()=>{fit=overview&&!fit;zoom=1;draw()}),
      button("+",()=>{fit=false;zoom=Math.min(2.5,zoom+.25);draw()}));
    const plot=el("div",null,"plot"),map=el("div",null,"map"),pane=el("div",null,"pane");
    const key=el("div",null,"key");
    for(const [title,ink] of palette){
      const k=el("span",title),dot=el("i");dot.style.backgroundColor=ink;k.prepend(dot);key.append(k);
    }
    key.append(el("span","Dashed arrows show possible outcomes. Select a node to inspect it."));
    root.append(head,steps,controls,plot,key);plot.append(map,pane);
    const active=steps.querySelector(".on");
    steps.scrollLeft=active.offsetLeft-steps.offsetLeft-steps.clientWidth/2+active.clientWidth/2;
    const incoming=edges.filter(e=>e.target===selected), outgoing=edges.filter(e=>e.source===selected);
    const sides=[incoming.map(e=>e.source),[selected],outgoing.map(e=>e.target)];
    const positions=new Map();
    let columns=sides;
    if(overview){
      columns=[];
      const depths=[];
      for(const item of nodes){
        const prev=edges.filter(e=>e.target===item.id && e.relation!=="basis for").map(e=>depths[e.source]+1);
        const d=depths[item.id]=Math.max(0,...prev);
        (columns[d]??=[]).push(item.id);
      }
    }else{
      columns=sides.filter(x=>x.length);
    }
    const height=Math.max(456,...columns.map(c=>c.length*118+52)),width=Math.max(924,columns.length*332-54);
    columns.forEach((c,i)=>c.forEach((id,j)=>{
      positions.set(id,{x:width/2+(i-(columns.length-1)/2)*332,y:height/2+(j-(c.length-1)/2)*118});
    }));
    const art=svg("svg",{viewBox:"0 0 "+width+" "+height,role:"group","aria-label":"Directed graph of behavioral evidence"});
    map.append(art);
    const factor=fit?Math.min(map.clientWidth/width,620/height):zoom*(overview?1:Math.max(.77,map.clientWidth/width));
    art.style.width=(width*factor)+"px";art.style.height=(height*factor)+"px";art.style.margin="auto";
    const defs=svg("defs",{});art.append(defs);
    for(const [title,ink] of palette){
      const marker=svg("marker",{id:"end"+title,viewBox:"0 0 10 10",refX:9,refY:5,markerWidth:6,markerHeight:6,orient:"auto"});
      marker.append(svg("path",{d:"M0 0L10 5L0 10Z",fill:ink}));defs.append(marker);
    }
    const links=overview?edges:[...incoming,...outgoing];
    const labels=[];
    for(const e of links){
      const a=positions.get(e.source),b=positions.get(e.target);
      const [name,ink]=color(nodes[e.target]),x=a.x+104,y=b.x-104,m=(x+y)/2;
      const connected=e.source===selected||e.target===selected;
      const d=e.relation==="basis for" && overview && x>=y?
        "M"+(a.x-103)+" "+a.y+" C"+(a.x-175)+" "+a.y+" "+(b.x+175)+" "+b.y+" "+(b.x+103)+" "+b.y:
        "M"+x+" "+a.y+" C"+m+" "+a.y+" "+m+" "+b.y+" "+y+" "+b.y;
      const path=svg("path",{d,stroke:ink,fill:"none","stroke-width":connected?2:1.4,
        "stroke-dasharray":name==="Projection"?"6 5":"none","marker-end":"url(#end"+name+")",opacity:connected?.94:.47});
      path.append(svg("title",{},e.relation));art.append(path);
      if(!overview){
        const midpoint=path.getPointAtLength(path.getTotalLength()*(e.source===selected?.72:.28));
        const w=Math.min(120,14+e.relation.length*6.3);
        labels.push(svg("rect",{x:m-w/2,y:midpoint.y-11,width:w,height:22,rx:8,fill:"#f8fbfa"}),
          svg("text",{x:m,y:midpoint.y+4,"text-anchor":"middle",fill:ink,"font-size":12,"font-weight":600},e.relation));
      }
    }
    art.append(...labels);
    for(const [id,{x,y}] of positions){
      const item=nodes[id], focus=id===selected,[,ink,paper]=color(item);
      const g=svg("g",{role:"button",tabindex:0,"aria-label":item.kind+" · "+item.label,
        "aria-pressed":focus,transform:"translate("+x+" "+y+")"});
      g.onclick=()=>{if(overview){overview=false;fit=false;zoom=1}pick(id)};g.onkeydown=e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();g.onclick()}};
      const fg=focus?"white":ink;
      g.append(svg("title",{},item.label),
        svg("rect",{x:-103,y:-43,width:206,height:86,rx:13,fill:focus?ink:paper,stroke:ink,"stroke-width":focus?2:1.1}),
        svg("circle",{cx:-84,cy:-22,r:4,fill:fg}),
        svg("text",{x:-73,y:-18,fill:fg,"font-size":11,"font-weight":700,"letter-spacing":1},item.kind.toUpperCase()),
        svg("text",{x:88,y:-18,fill:fg,"text-anchor":"end","font-size":11},String(id+1).padStart(2,"0")));
      const words=item.label.split(/\s+/),lines=[""];
      for(const w of words){
        if((lines.at(-1)+" "+w).length>23&&lines.at(-1))lines.push("");
        lines[lines.length-1]=(lines.at(-1)+" "+w).trim();
      }
      lines.slice(0,2).forEach((t,i)=>{
        const label=svg("text",{x:-88,y:(lines.length>1?6:16)+i*19,fill:focus?"white":"#123740","font-size":15,"font-weight":600},
          t.slice(0,23)+(t.length>23||i===1&&lines.length>2?"…":""));
        g.append(label);
        if(label.getComputedTextLength()>177){label.setAttribute("textLength",177);label.setAttribute("lengthAdjust","spacingAndGlyphs")}
      });
      art.append(g);
    }
    const center=positions.get(selected);
    map.scrollLeft=center.x*factor-map.clientWidth/2;
    map.scrollTop=center.y*factor-map.clientHeight/2;
    const status=el("small",n.kind+"  /  "+n.status);status.style.color=color(n)[1];
    pane.append(status,el("h3",n.label),el("p","Turn "+n.turn+" · Revision "+n.revision+"\n"+formatObservationTime(graph.steps[n.revision-1].at)),
      el("p",n.detail,"ev"),el("small","Connected nodes · "+(incoming.length+outgoing.length)));
    for(const e of [...incoming,...outgoing]){
      const up=e.target===selected,other=nodes[up?e.source:e.target];
      const b=button(other.label,()=>pick(other.id));
      b.prepend(el("span",(up?"← From · ":"→ To · ")+e.relation));pane.append(b);
    }
    if(!archive)pane.append(el("p","Private exports include drafts, tool details and earlier turns."));
    if(revision<graph.steps.length)pane.append(button("Return to latest revision",()=>move(graph.steps.length)));
  }
  draw();
  return {session,update(next){
    if(next.steps.length===graph.steps.length)return;
    graph=next;
    if(follow){
      revision=graph.steps.length;
      if(!back.length)selected=initial();
    }
    draw();
  }};
}
