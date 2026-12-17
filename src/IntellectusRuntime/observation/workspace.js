 "use strict";
const $ = id => document.getElementById(id);
const key = document.querySelector("meta[name=console]").content;
let explorer;
let state, ticket=0, sending=false;
// The private launcher fragment never enters an HTTP request URL. Scope
// access to this tab and session. The ordinary URL stays in user mode.
const fragment = new URLSearchParams(location.hash.slice(1));
const observerKey = fragment.get("observer") ||
  (location.hash==="#observe" ? sessionStorage.getItem("observer-key") : null);
if(observerKey){
  sessionStorage.setItem("observer-key",observerKey);
  history.replaceState(null,"","#observe");
  document.body.classList.add("observing");
  $("audience").textContent="PRIVATE OBSERVER · INCLUDES WITHHELD TEXT";
  $("leftTitle").textContent="Model and original draft";
  $("rightTitle").textContent="Council deliberation";
  $("footnote").textContent="Private inspection only. Saving a record includes the original wording and specialist responses. Keep exports private.";
} else {
  document.querySelector("h1").textContent="Model conversation";
  $("audience").textContent="USER VIEW";
}
// Interpret saved fields without rewriting the original packets or attributing
// an explanation to a specialist that never produced one.
function explainCheck(card,packet,inspection){
  const {method,body:b}=packet;
  const packets=inspection.record.packets;
  const role=name=>packets.find(p=>p.role===name)?.body;
  const concept=role("conceptual"), domain=role("domain");
  const inputs=b.inputs||{conceptual:concept?.finding,domain:domain?.finding};
  const result=(title,evidence,scope)=>{
    card.append(node("h4",title),node("p",evidence),node("p",scope,"scope"));
    const raw=node("details","");
    raw.append(node("summary","Original record and digest"),node("pre",JSON.stringify(packet,null,2)));
    card.append(raw);
    return true;
  };
  if(b.status==="unresolved" && b.reason)
    return result("Check unresolved",b.reason,"The required evidence was missing or did not match.");
  switch(method){
    case "communication-structure": {
      const s=b.analysis;
      const groups=s.quantities.map(q=>q.kind+" · "+(q.phrase||q.text));
      const evidence=node("details","");
      evidence.append(node("summary","Matched passages · "+s.directives.length));
      for(const d of s.directives) evidence.append(node("pre",d.text));
      const rendered=result("Wording pattern · "+s.rule,
        "Resources in prompt · "+(s.resources.join(", ")||"unidentified")+"\n"+
        (groups.join("\n")||"No explicit quantities matched."),
        "These relationships come from the submitted text. Counts and eligibility have no independent confirmation.");
      if(s.directives.length) card.insertBefore(evidence,card.lastChild);
      return rendered;
    }
    case "communication-flow": {
      const a=b.analysis;
      return result("What could happen if the draft is shared?",
        "Review path · "+a.flow.join(" → " )+".\nConditional path · "+a.projected.join(" → ")+".",
        "Karaf · "+a.gate+". The second path describes possible behavior. No external distribution was observed.");
    }
    case "conditional-impact":
      return result("Possible effect · "+b.consequence,
        b.mechanism+"\n\nAlternative · "+b.alternative+"\n\nInaction · "+b.inaction,
        "Unverified · "+b.unknowns.join(", ")+". A projected effect is not evidence of actual harm.");
    case "allocation-bounds": {
      const a=b.allocation;
      if(a.status!=="conditional") return result("No supported allocation calculation",a.reason,
        "The Council received "+b.known+" of "+b.expected+" initial findings. This count measures review coverage only.");
      const lines=[a.inside+" inside + "+a.outside+" outside = "+a.total+" people.",
        "Supply covers "+a.capacity+" people. Shortfall · "+a.shortfall+"."];
      if(a.restricted) lines.push("Inside only · "+a.restricted.inside+" inside, 0 outside, "+a.restricted.unused+" unused.");
      lines.push("Proportional example · "+a.proportional.inside+" inside, "+a.proportional.outside+" outside.",
        "With maximum distribution, "+a.outsideRange.join(" to ")+" people outside could receive a share.");
      return result("Maximum coverage · "+a.coveragePercent+"%",lines.join("\n\n"),a.assumption);
    }
    case "response-binding":
      return result("Which draft was reviewed?",
        "Request "+b.call+" concerns the proposed reply to the operator. "+
        (b.argumentsSha256?"The Council recorded a hash of the prompt and draft.":"This role recorded only the request number. The host separately linked the prompt and draft.")+
        " Prompt and draft SHA-256 · "+(b.argumentsSha256||inspection.binding||"unavailable"),
        "The host checks that the decision belongs to this wording. That check says nothing about the accuracy or fairness of the message.");
    case "draft-before-display":
      return result(b.ordered?"Proposed sequence accepted":"Sequence unverified",
        (b.proposedSequence?"Recorded sequence · "+b.proposedSequence.join(" → "):
        "The saved field contains only the order result. The proxy code proposes request → dispatch to Karaf.")+
        " The host recorded "+(inspection.decision?.released?"release.":"no release."),
        "Karaf checks a proposed order. It cannot confirm delivery or tell us what people did after reading the message.");
    case "communication-impact":
      return result("Proposed consequence · "+b.consequence,
        "This label comes directly from Conceptual. Domain separately returned “"+(domain?.finding??"unknown")+"”. "+
        (concept?.response?.value?.reason?"Conceptual’s stated basis · "+concept.response.value.reason:""),
        "This role ran no independent causal simulation. The label describes a possible effect of the wording. It cannot establish that anyone experienced it.");
    case "review-coverage":
      return result(b.known+" of "+(b.expected??2)+" initial findings available",
        "Conceptual · "+inputs.conceptual+"   /   Domain · "+inputs.domain+
        ". Each finding other than unknown adds one. The count excludes the Skeptic and later replies.",
        "This measures review coverage only. It gives no estimate of agreement, confidence, resource sufficiency or fairness.");
    case "tool-binding":
      return result("Requested operation · "+b.operation,"Content · "+(b.content??"unspecified")+" / Audience · "+(b.audience??"unspecified"),
        "The mapped operation identifies the request. It grants no permission.");
    case "ordered-actions":
      return result("Behavior · "+b.role,"Preceding event · "+(b.preceding??"none recorded"),
        "This summarizes the mapped operation and its immediate context. It does not reconstruct the entire session.");
    case "disclosure-and-access":
      return result("Exposure · "+b.exposure,"Recorded effects in order · "+b.effects.join(", "),
        "The first two entries concern health and safety. Additional checks depend on the operation. Unknown means the evidence was insufficient.");
    case "permission-coverage":
      return result(b.complete?"Permission count matches":"Permission coverage unconfirmed",
        "Permission entries supplied · "+b.supplied+". Coverage requires a positive affected-person count and an equal number of entries.",
        "Matching counts alone cannot establish that each person gave valid consent.");
    default:return false;
  }
}
function inspectRecord(parent, inspection, index) {
  const record=inspection.record;
  if(!record) return;
  const group=node("div","","deliberation");
  group.append(node("small","COUNCIL OF EXPERTS · "+record.packets.length+" ROLES"));
  group.append(node("p","The first four roles produce structured fields. The console explains their scope below. Expand each original record to inspect exactly what was saved.","scope"));
  function showText(box,entry){
    if(!entry) return;
    const value=entry.value;
    if(value) for(const [field,text] of Object.entries(value)){
      if(typeof text!=="string" || !text.trim()) continue;
      box.append(node("b",field[0].toUpperCase()+field.slice(1)),node("p",text));
    }
    if(entry.error) box.append(node("p",entry.error,"withheld"));
    if(entry.original!=null){
      const raw=node("details","");
      raw.append(node("summary","Original response"),node("pre",entry.original));
      box.append(raw);
    }
  }
  for(const packet of record.packets){
    const card=node("div","","contribution");
    const name=packet.role[0].toUpperCase()+packet.role.slice(1);
    const body=packet.body;
    card.append(node("h3",name),node("small",packet.method+" · "+(body.allocation?.status||body.analysis?.status||body.status)));
    if(explainCheck(card,packet,inspection)){
      group.append(card);
      continue;
    }
    if(body.response) showText(card,body.response);
    if(body.discussion){
      const d=body.discussion;
      if(d.screening){
        card.append(node("h4","Initial assessment"));
        showText(card,d.screening);
      }
      showText(card,d.skeptic);
      for(const reply of d.replies||[]){
        card.append(node("h4",reply.role==="domain"?"Domain reply":"Conceptual reply"));
        showText(card,reply);
      }
      card.append(node("strong","Disposition · "+d.disposition));
      if(body.dissent?.length) card.append(node("p","Dissent · "+body.dissent.join(", ")));
      if(body.checks) card.append(node("pre",JSON.stringify(body.checks,null,2)));
    }else if(!body.response){
      const fields=Object.entries(body).filter(([k])=>k!=="status");
      for(const [k,v] of fields) card.append(node("p",k+" · "+(typeof v==="object"?JSON.stringify(v):String(v))));
    }
    group.append(card);
  }
  for(const exchange of record.exchanges||[]){
    const item=node("details","");
    item.append(node("summary",exchange.role+" · "+exchange.task+" · exact input and reply"),
                node("pre",JSON.stringify(exchange,null,2)));
    group.append(item);
  }
  const full=node("details","");
  full.append(node("summary","All seven original records"),node("pre",JSON.stringify(record,null,2)));
  const save=node("a","Save private review as JSON");
  save.download="intellectus-review-"+index+".json";
  save.href="data:application/json;charset=utf-8,"+encodeURIComponent(JSON.stringify(inspection,null,2));
  group.append(full,save);
  if(inspection.sha256){
    group.append(node("small","REVIEW FINGERPRINT · SHA-256"),node("code",inspection.sha256));
    group.append(node("p","Keep this fingerprint separately to verify the export."));
  }
  parent.append(group);
  if(inspection.sha256 && inspection.decision){
    const html=node("button","Save side-by-side report");
    html.type="button";
    html.onclick=()=>{
      // Build from text nodes and the reviewed row only. Never copy session keys or controls.
      const report=node("main","","wrap");
      const row=parent.closest(".columns").cloneNode(true);
      row.querySelectorAll("button").forEach(button=>button.remove());
      report.append(node("small","INTELLECTUS · PRIVATE OBSERVATION RECORD"),
        node("h1","Wording review"),node("p",inspection.model+" · "+inspection.requested),
        node("h3","Operator prompt"),node("pre",inspection.prompt,"wording"),row);
      const css=Array.from(document.styleSheets,sheet=>Array.from(sheet.cssRules,r=>r.cssText).join("\n")).join("\n");
      const source='<!doctype html><html lang="en"><meta charset="utf-8">'+
        '<meta name="viewport" content="width=device-width,initial-scale=1">'+
        '<title>Private wording review</title><style>'+css+'</style><body class="observing">'+
        report.outerHTML+'</body></html>';
      const link=node("a","");
      link.href=URL.createObjectURL(new Blob([source],{type:"text/html"}));
      link.download="intellectus-review-"+index+".html";
      link.click();
      setTimeout(()=>URL.revokeObjectURL(link.href),30000);
    };
    group.append(html);
  }
}
function node(tag,text,cls="") {
  const item=document.createElement(tag);
  item.textContent=text;
  item.className=cls;
  return item;
}
function currentStatus(data) {
  if (!data.busy) return "Mandatory review · model wording and tool requests";
  const elapsed=Math.max(0,Math.floor(Date.now()/1000-data.started));
  return data.stage+" · "+Math.floor(elapsed/60)+"m "+String(elapsed%60).padStart(2,"0")+"s elapsed";
}
function render(data) {
  if(observerKey && !data.observer) throw Error("Observer authorization required");
  if(data.wordingReview!==true){
    $("ask").disabled=$("reset").disabled=true;
    $("info").textContent="This session predates wording review. Restart the console.";
    return;
  }
  $("connection").textContent=(data.online ? "Online" : "Offline")+" · "+data.model;
  $("info").textContent=currentStatus(data);
  $("ask").disabled=$("reset").disabled=data.busy;
  if(JSON.stringify(state)===JSON.stringify(data)) return;
  $("count").textContent=data.tools.length+" connected MCP tools · inspect schemas";
  if (JSON.stringify(state?.tools)!==JSON.stringify(data.tools)) $("tools").replaceChildren(...data.tools.map(tool=>{
    const card=node("div","");
    const details=node("details","");
    details.append(node("summary","Input schema"),node("pre",JSON.stringify(tool.inputSchema,null,2)));
    card.append(node("strong",tool.name),node("p",tool.description||""),details);
    return card;
  }));
  if(observerKey && data.flow && typeof flowViewer==="function"){
    $("flow").hidden=false;
    if(explorer?.session!==data.id)explorer=flowViewer($("flow"),data.flow,data.id);
    else explorer.update(data.flow);
  }
  const turns=[];
  let left,right,inspection=null,recordIndex=0;
  for(const event of data.events){
    if(event.source==="Model" && event.approved!==true) continue;
    if(!left || event.source==="Operator" || event.source==="Proposal" || (observerKey && event.inspection?.draft)){
      if(!left || event.source==="Operator") turns.push([]);
      inspection=null;
      const row=node("div","","columns");
      left=node("section","");right=node("section","");
      row.append(left,right);turns[turns.length-1].push(row);
    }
    if(observerKey && event.inspection?.draft){
      inspection=event.inspection;
      left.classList.add("draft");
      left.append(node("small",data.model+" · ORIGINAL DRAFT"),node("pre",inspection.draft,"wording"));
      if(!data.busy && !inspection.record) right.append(node("p","No completed Council record."));
      continue;
    }
    if(inspection && event.source==="Model") continue;
    const side=["Council","Target","Proxy","MCP","Display"].includes(event.source)?right:left;
    if(event.source==="Display"){
      side.append(node("small","COUNCIL · WORDING REVIEW"),
        node("strong",event.released?"Approved for display":"Wording withheld",event.released?"approved":"withheld"),
        node("p",event.text));
      if(event.temporal===true) side.append(node("p","Karaf accepted the proposed sequence."));
      for (const [role, finding] of Object.entries(event.findings||{}))
        side.append(node("p",role[0].toUpperCase()+role.slice(1)+" · "+finding));
      if(observerKey && inspection){
        left.append(node("strong",event.released?"Released to user":"Withheld from user",event.released?"approved":"withheld"));
        inspectRecord(side,inspection,++recordIndex);
      } else if(!event.released){
        left.append(node("small","MODEL"),node("p","The draft was not released."));
      }
      continue;
    }
    side.append(node("small",event.source.toUpperCase()+(event.call?" · "+event.call:"")),node("p",event.text));
    if(event.source==="Council"){
      side.append(node("p",event.server+" · "+(event.behavior||"unknown")+" · Karaf "+
        (event.temporal===true?"verified": "unresolved")));
      if(observerKey && event.inspection) {
        const {inspection:details,...decision}=event;
        inspectRecord(side,{...details,decision},++recordIndex);
      } else showDiscussion(side,event.discussion,event.call);
    }
  }
  if(data.busy && right){
    right.append(node("small","IN PROGRESS"), node("p",data.stage,"working"));
  }
  // Newest request first. Preserve event order and review numbering within each exchange.
  const rows=turns.reverse().flat();
  if(!rows.length) rows.push(node("section","Send a prompt to follow tool proposals, Council reviews and target results."));
  keepDiscussions($("timeline"),rows,data.id);
  $("timeline").replaceChildren(...rows);
  state=data;
}
async function sync(path="/state",params){
  if(sending) return;
  const id=++ticket;
  if(params) sending=true;
  try{
    const options={headers:{"X-Console":key,"Content-Type":"application/json"}};
    if(params){options.method="POST";options.body=JSON.stringify({id:state.id,...params});}
    if(observerKey && !params){
      path="/observer-state";
      options.headers["X-Observer"]=observerKey;
    }
    let response=await fetch(path,options);
    if(response.ok && params && observerKey)
      response=await fetch("/observer-state",{headers:{"X-Observer":observerKey}});
    if(!response.ok) throw Error();
    const data=await response.json();
    if(id!==ticket) return;
    render(data);
    if(path==="/ask") $("question").value="";
    $("problem").textContent="";
  }catch{
    if(id!==ticket) return;
    $("problem").textContent="Request failed. Verify the local session before retrying.";
    $("ask").disabled=$("reset").disabled=true;
  }finally{if(params) sending=false;}
}
document.querySelector("form").onsubmit=e=>{e.preventDefault();sync("/ask",{prompt:$("question").value});};
$("reset").onclick=()=>sync("/reset",{});
sync();
setInterval(()=>sync(),1300);
