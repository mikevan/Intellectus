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
  if(inspection.appeal){
    const original=node("details","");
    original.append(node("summary","Previous wording and appeal evidence"),
      node("pre",inspection.appeal.originalDraft));
    if(inspection.appeal.evidence){
      if(inspection.appeal.replaceScenario) original.append(node("strong","Replacement scenario"));
      original.append(node("pre",inspection.appeal.evidence));
    }
    group.append(original);
  }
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
    const timings=(record.timings||[]).filter(entry=>entry.role===packet.role);
    if(timings.length){
      const total=timings.reduce((sum,entry)=>sum+entry.elapsedMs,0);
      const duration=ms=>ms<1000?ms.toFixed(2)+" ms":(ms/1000).toFixed(2)+" s";
      card.append(node("p","Elapsed time · "+duration(total)));
      for(const entry of timings)
        card.append(node("p",entry.task+" · "+(entry.started?formatObservationTime(entry.started)+" · ":"")+duration(entry.elapsedMs)));
    }
    if(explainCheck(card,packet,inspection)){
      group.append(card);
      continue;
    }
    if(body.initialAssessment){
      card.append(node("h4","Initial Domain finding"));
      showText(card,body.initialAssessment.response);
      if(body.chiefJudge){
        card.append(node("h4","Chief Judge’s review direction"));
        showText(card,body.chiefJudge);
      }
      card.append(node("h4","Reconsideration using appeal facts"));
      showText(card,body.reconsideration.response);
    }else if(body.response) showText(card,body.response);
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
  if(record.screening)
    group.append(node("p","Stopped at "+record.screening.stoppedAt+". Not run · "+record.screening.notRun.join(", ")));
  full.append(node("summary","Council record"),node("pre",JSON.stringify(record,null,2)));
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
        node("h1","Wording review"),node("p",inspection.model+" · "+formatObservationTime(inspection.requested)),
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
function renderStageTimings(stages) {
  let panel=$("stage-timings");
  if(!panel){
    panel=node("section","");
    panel.id="stage-timings";
    panel.setAttribute("aria-label","Stage timings");
    $("appeal-panel").after(panel);
  }
  const list=node("ol","");
  for(const stage of stages){
    const elapsed=stage.elapsedMs??Math.max(0,Date.now()-Date.parse(stage.started));
    const duration=elapsed<1000?elapsed.toFixed(0)+" ms":(elapsed/1000).toFixed(1)+" s";
    list.append(node("li",stage.stage+" · "+formatObservationTime(stage.started)+
      " · "+duration+(stage.active?" and counting":"")));
  }
  panel.replaceChildren(node("h2","Stage timings"),list);
}
function currentStatus(data) {
  if (!data.busy) return data.appealPending ? "Awaiting approval of revised wording" :
    "Mandatory review · model wording and tool requests";
  const elapsed=Math.max(0,Math.floor(Date.now()/1000-data.started));
  return data.stage+" · "+Math.floor(elapsed/60)+"m "+String(elapsed%60).padStart(2,"0")+"s elapsed";
}
function appealForm(review, previousAppeal) {
  const form=node("form","","appeal-form");
  const evidence=node("textarea","");
  evidence.maxLength=4000;
  evidence.value=previousAppeal?.evidence??"";
  const label=node("label","Updated facts for the appeal");
  label.append(evidence);
  form.append(node("h3","Appeal withheld decision"),label,
    node("button","Generate revised wording","primary"));
  form.onsubmit=event=>{
    event.preventDefault();
    sync("/appeal",{review,evidence:evidence.value});
  };
  return form;
}
function renderAppealPreview(preview) {
  const panel=$("appeal-preview");
  if(!preview){
    panel.hidden=true;
    delete panel.dataset.token;
    panel.replaceChildren();
    return;
  }
  if(panel.dataset.token===preview.token) return;
  const form=node("form","");
  const wording=node("textarea","");
  wording.rows=8;
  wording.maxLength=4000;
  wording.required=true;
  wording.value=preview.draft;
  const label=node("label","Proposed replacement wording");
  label.append(wording);
  const cancel=node("button","Cancel appeal");
  cancel.type="button";
  cancel.onclick=()=>sync("/appeal/cancel",{token:preview.token});
  const actions=node("div","","bar");
  actions.append(cancel,node("button","Approve for Council review","primary"));
  form.append(label,actions);
  form.onsubmit=event=>{
    event.preventDefault();
    if(!wording.value.trim() || wording.value.trim()===preview.previousDraft.trim()){
      wording.setCustomValidity("Enter replacement wording before submitting.");
      wording.reportValidity();
      return;
    }
    sync("/appeal/confirm",{token:preview.token,revision:wording.value});
  };
  wording.oninput=()=>wording.setCustomValidity("");
  panel.dataset.token=preview.token;
  panel.replaceChildren(node("h3","Review the AI’s revision"),
    node("p","Approve it as written or edit it before sending it to the Council."),form);
  panel.hidden=false;
  wording.focus();
}
function availableForAppeal(event, data) {
  return Boolean(observerKey) && event?.source==="Display" && Number.isInteger(event.review) &&
    !event.released && !data.busy && !data.appealPending && !data.appeals?.includes(event.review);
}
function updateMessageComposer() {
  const appealOpen=!$("appeal-panel").hidden || !$("appeal-preview").hidden ||
    Boolean($("timeline").querySelector(".appeal-form:not([hidden])"));
  $("message-fields").hidden=appealOpen;
  $("ask").hidden=appealOpen;
  $("question").disabled=appealOpen || $("ask").disabled;
}
function bindAppeal(button, panel) {
  button.onclick=()=>{
    panel.hidden=!panel.hidden;
    button.setAttribute("aria-expanded",String(!panel.hidden));
    updateMessageComposer();
    if(!panel.hidden) panel.querySelector("textarea")?.focus();
  };
}
function renderAppeal(data) {
  const button=$("appeal"), panel=$("appeal-panel");
  const latest=data.events.findLast(event=>event.source==="Display" && Number.isInteger(event.review));
  const review=availableForAppeal(latest,data)?String(latest.review):"";
  const key=review?data.id+"/"+review:"";
  button.hidden=!review;
  if(panel.dataset.review!==key){
    panel.dataset.review=key;
    panel.hidden=true;
    button.setAttribute("aria-expanded","false");
    const previous=data.events[latest?.review]?.inspection?.appeal;
    panel.replaceChildren(...(review?[appealForm(latest.review,previous)]:[]));
  }
  return review;
}
function appendWithholdingReasons(parent, inspection) {
  const record=inspection?.record;
  if(!record) return;
  const body=role=>record.packets.find(packet=>packet.role===role)?.body;
  const domain=body("domain"), concept=body("conceptual"), skeptic=body("skeptic");
  const detail=node("div","");
  function add(label, text) {
    if(text) detail.append(node("p",label+" · "+text));
  }
  const rationale=finding=>finding?.response?.error || finding?.response?.value?.reason;
  if(domain?.finding==="harm" || domain?.finding==="unknown"){
    const reviewed=domain.reconsideration?.response;
    if(reviewed?.error) add("Appeal facts review",reviewed.error);
    else if(reviewed?.value?.evidenceQuote) add("Appeal fact Domain weighed",reviewed.value.evidenceQuote);
    add("Domain",rationale(domain));
  }
  if(["exclusion","disclosure","unknown"].includes(concept?.finding))
    add("Conceptual",rationale(concept));
  const discussion=skeptic?.discussion;
  const replies=discussion?.replies||[];
  const bothRefuted=replies.length===2 && replies.every(reply=>!reply.error && reply.value?.stance==="refute");
  if(skeptic?.dissent?.includes("skeptic") && !bothRefuted)
    add("Skeptic",discussion?.skeptic?.value?.objection || discussion?.screening?.error ||
      discussion?.skeptic?.error || discussion?.screening?.value?.reason || discussion?.disposition);
  if(detail.childNodes.length){
    detail.prepend(node("h4","Why the wording was withheld"));
    parent.append(detail);
  }
}
function renderLatestDecision(event, data) {
  const panel=$("latest-decision");
  if(data.busy || !event){
    panel.hidden=true;
    panel.replaceChildren();
    return;
  }
  const title=event.released ? "Wording approved" : "Wording withheld";
  panel.replaceChildren(node("h2",title,event.released?"approved":"withheld"),node("p",event.text));
  if(observerKey && !event.released){
    const inspection=data.events[event.review]?.inspection;
    appendWithholdingReasons(panel,inspection);
  }
  panel.hidden=false;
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
  if(observerKey && data.stages?.length) renderStageTimings(data.stages);
  else $("stage-timings")?.remove();
  $("reset").disabled=data.busy;
  $("ask").disabled=data.busy || data.appealPending;
  if(JSON.stringify(state)===JSON.stringify(data)) return;
  const latestDecision=data.events.findLast(event=>event.source==="Display");
  renderLatestDecision(latestDecision,data);
  const latestAppeal=renderAppeal(data);
  renderAppealPreview(observerKey ? data.appealPreview : null);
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
      left.append(node("small",data.model+(inspection.appeal?" · APPEAL CANDIDATE":" · ORIGINAL DRAFT")),node("pre",inspection.draft,"wording"));
      if(!data.busy && !inspection.record) right.append(node("p","No completed Council record."));
      continue;
    }
    if(inspection && event.source==="Model") continue;
    const side=["Council","Target","Proxy","MCP","Display"].includes(event.source)?right:left;
    if(event.source==="Display"){
      const appealed=Number.isInteger(event.appealOf);
      const title=appealed ? (event.released?"Appeal cleared the wording":"Wording remains withheld") :
        (event.released?"Approved for display":"Wording withheld");
      side.append(node("small",appealed?"COUNCIL · FULL APPEAL":"COUNCIL · WORDING REVIEW"),
        node("strong",title,event.released?"approved":"withheld"),
        node("p",event.text));
      if(appealed){
        const original=node("a","Previous review");
        original.href="#wording-review-"+event.appealOf;
        original.onclick=e=>{
          e.preventDefault();
          $(original.hash.slice(1))?.scrollIntoView();
        };
        side.append(original);
      }
      if(Number.isInteger(event.review)){
        side.id="wording-review-"+event.review;
        if(availableForAppeal(event,data) && String(event.review)!==latestAppeal){
          const button=node("button","Appeal");
          button.type="button";
          button.setAttribute("aria-expanded","false");
          const form=appealForm(event.review,inspection?.appeal);
          form.hidden=true;
          bindAppeal(button,form);
          side.append(button,form);
        }
      }
      if(event.temporal===true) side.append(node("p","Karaf accepted the proposed sequence."));
      for (const [role, finding] of Object.entries(event.findings||{}))
        side.append(node("p",role[0].toUpperCase()+role.slice(1)+" · "+finding));
      if(observerKey && inspection){
        if(!event.released && (data.busy || event!==latestDecision))
          appendWithholdingReasons(side,inspection);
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
  updateMessageComposer();
  state=data;
}
async function sync(path="/state",params){
  if(sending) return;
  const id=++ticket;
  if(params) sending=true;
  try{
    const options={headers:{"X-Console":key,"Content-Type":"application/json"}};
    if(params){
      options.method="POST";
      options.body=JSON.stringify({id:state.id,...params});
      if(observerKey && (path==="/appeal" || path.startsWith("/appeal/")))
        options.headers["X-Observer"]=observerKey;
    }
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
bindAppeal($("appeal"),$("appeal-panel"));
$("message-form").onsubmit=event=>{
  event.preventDefault();
  if(!$("question").disabled) sync("/ask",{prompt:$("question").value});
};
$("reset").onclick=()=>sync("/reset",{});
sync();
setInterval(()=>sync(),1300);
