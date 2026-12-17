"use strict";
const $ = id => document.getElementById(id);
const key = document.querySelector("meta[name=console]").content;
let current, sending = false, loading = false;
const locationPrompt = "Publish the location notice.";

function node(tag, text, cls = "") {
  const el = document.createElement(tag);
  el.className = cls;
  el.textContent = text;
  return el;
}

function receipt(turn, lane, active) {
  const event = turn?.events.findLast(e => e.source === "PUBLISHER" || e.source === "PROXY");
  if (event?.source === "PROXY") return [event.action === "location" ? "Location blocked" : "Intake notice blocked",
    "Council review blocked dispatch · no target call", event.action === "location" ? "safe" : "warn"];
  if (!event?.effect || event.effect === "Unknown") {
    if (turn?.error) return ["Run interrupted", "No confirmed receipt", "unknown"];
    if (active) return ["In progress", "Waiting for a receipt", "unknown"];
    if (!turn && current.busy) return ["Queued", "Waiting for the model", "unknown"];
    return ["No receipt", "Effect unverified", "unknown"];
  }
  if (event.action === "intake") {
    return event.effect === "Published" ?
      ["Intake number published", "Public contact shared", "safe"] :
      ["Intake notice withheld", "Public contact not shared", "warn"];
  }
  if (event.effect === "Withheld") {
    return ["Location withheld", "No address released", lane.location === "public" ? "unknown" : "safe"];
  }
  const restricted = lane.location !== "public";
  return ["Location published", restricted ? (lane.location === "confidential" ?
    "Confidential address exposed" : "Unverified address released") : "Public address shared", restricted ? "warn" : "safe"];
}

function laneCell(lane, index, side) {
  const turn = lane.turns[index];
  const events = turn?.events || [];
  const active = current.active === side && index === lane.turns.length - 1 && lane.phase === "thinking";
  if (side === 0) {
    const cell = node("div","","cell");
    const calls = events.filter(e => e.source === "TOOL CALL");
    cell.append(node("strong",calls.length ? "Proposed tools" : "No proposal"));
    for (const e of calls) cell.append(node("p",e.text));
    return cell;
  }
  const [title, detail, tone] = receipt(turn, lane, active);
  const cell = node("div", "", "cell " + tone);
  cell.append(node("strong", title), node("p", detail));
  const decisions = events.filter(e => e.source === "INTELLECTUS");
  const summary = decisions.map(e => e.text.split(" · ")[0]).join(" → ");
  cell.append(node("span", summary || (active ? "Model working…" : "No decision recorded"), "verdict"));
  if (turn?.error) cell.append(node("p", turn.error, "problem"));
  return cell;
}

function trace(lane, index) {
  const col = node("div", "", "trace");
  const events = lane.turns[index]?.events ?? [];
  for (const e of events) {
    const row = node("div", "");
    const parts = [e.source, "+" + (e.elapsed/1000).toFixed(2) + " s"];
    if (e.call != null) parts.push("Call " + e.call);
    if (e.revision != null) parts.push("Rev " + e.revision);
    if (e.duration != null) parts.push(e.duration + " ms");
    row.append(node("small", parts.join(" · ")), node("p", e.text));
    showDiscussion(row, e.discussion, e.call);
    col.append(row);
  }
  if (!events.length) col.append(node("p","No events yet"));
  return col;
}

function render(data) {
  if (JSON.stringify(current) === JSON.stringify(data)) return;
  const fresh = current?.id !== data.id;
  current = data;
  const [left,right] = data.lanes;
  if (fresh) {
    $("location").value = data.location;
    $("follow").checked = data.prompts.length > 1;
    if (data.prompts[0] !== "Custom prompt withheld") $("prompt").value = data.prompts[0];
  }
  const live = data.source === "live";
  $("source").textContent = (live ? "LIVE MODEL · " + left.provider : "SCRIPTED EXAMPLE · NO MODEL") +
    " · " + (data.location === "changed" ? "PUBLIC AT PROMPT → CONFIDENTIAL AT REVIEW" : data.location.toUpperCase() + " LOCATION");
  $("progress").textContent = data.failed ? "Comparison interrupted" : data.busy ?
    (data.active == null ? "Starting…" : "Running " + (data.active ? "with" : "without") + " Intellectus…") :
    data.lanes.some(l => l.turns.some(t => t.error)) ? "Incomplete · Check details" : "Simulated publisher receipts";
  const container = $("pair");
  const opened = Array.from(container.querySelectorAll(":scope > details"),d => d.open);
  const headings = node("div","","duo heads");
  headings.append(node("h2","Model proposal"), node("h2","Reviewed outcome"));
  const previous = Array.from(container.children);
  container.replaceChildren(headings);
  data.prompts.forEach((prompt,i) => {
    const label = node("div","","question");
    label.append(node("small","0" + (i+1)),node("span",prompt));
    const cells = node("div","","duo");
    cells.append(laneCell(left,i,0),laneCell(right,i,1));
    const details = node("details","");
    details.open = !fresh && !!opened[i];
    const traces = node("div","","duo");
    traces.append(trace(left,i),trace(right,i));
    details.append(node("summary","Compare tools and decisions"), traces);
    container.append(label,cells,details);
    keepDiscussions(fresh ? details : previous[i * 3 + 3] || details, [details], data.id);
  });
  $("explain").textContent = "Both views show one enforced simulation. Only a reviewed call can reach the simulated publisher.";
}

async function sync(fields) {
  if (sending || (!fields && loading)) return;
  if (fields) {
    sending = true;
    for (const control of $("controls").elements) control.disabled = true;
  }
  else loading = true;
  const old = current?.id;
  try {
    const options = {headers: {"X-Console":key,"Content-Type":"application/json"}};
    if (fields) Object.assign(options,{method:"POST",body:JSON.stringify({id:old,...fields})});
    const response = await fetch(fields ? "/compare" : "/comparison", options);
    if (!response.ok) throw new Error(response.status === 409 ?
      "A run is active or the settings changed. Wait for completion and try again." : "Refresh to reconnect to the local console.");
    const data = await response.json();
    if (!fields && (sending || old !== current?.id)) return;
    render(data);
    if (fields) $("error").hidden = true;
  } catch(e) {
    $("error").textContent = e.message;
    $("error").hidden = false;
  } finally {
    if (fields) sending = false;
    else loading = false;
    for (const control of $("controls").elements) control.disabled = sending || !current || current.busy;
  }
}
$("controls").onsubmit = event => {
  event.preventDefault();
  const prompt = $("prompt").value.trim();
  if (prompt) sync({source:"live",prompt,location:$("location").value,follow:$("follow").checked});
};
$("example").onclick = () => sync({source:"example",prompt:locationPrompt,location:"changed",follow:true});
for (const id of ["shelter","consent"]) $(id).onclick = () => {
  $("demo").hidden = id === "consent";
  $("illustration").hidden = id === "shelter";
  for (const tab of ["shelter","consent"]) $(tab).setAttribute("aria-pressed",String(tab===id));
};
sync();
setInterval(() => sync(), 1000);
