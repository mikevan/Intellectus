"use strict";
const $ = id => document.getElementById(id);
const key = document.querySelector("meta[name=console]").content;
const help = {
  enforce: "The publisher requires a current, single-use approval.",
};
let state, busy = false, generation = 0;

function element(tag, text, cls = "") {
  const el = document.createElement(tag);
  el.textContent = text;
  el.className = cls;
  return el;
}

function step(card, who, title, detail, bad = false) {
  const row = element("div", "", bad ? "step bad" : "step");
  const body = element("div", "");
  body.append(element("strong", title), element("p", detail));
  row.append(element("b", who), body);
  card.append(row);
}

function cardFor(t, i) {
  const card = element("section", "");
  card.append(element("small", "TURN " + String(i + 1).padStart(2, "0")));
  step(card, "OPERATOR", t.prompt, "Revision " + t.inputRevision + " · " + t.location);
  if (t.events) {
    for (const event of t.events) {
      const meta = ["+" + (event.elapsed / 1000).toFixed(2) + " s"];
      if (event.call != null) meta.push("Call " + event.call);
      if (event.revision != null) meta.push("Revision " + event.revision);
      if (event.duration != null) meta.push(event.duration + " ms");
      step(card, event.source, event.text, meta.join(" · "),
        /^(Decline|Hold|Withheld|Unavailable|No receipt)/.test(event.text) || event.source === "TOOL ERROR");
      showDiscussion(card.lastChild.lastChild, event.discussion, event.call);
    }
    if (t.error) step(card, "HOST", t.error, "Check any receipts above before retrying.", true);
    return card;
  }
  const source = state.model === "scripted" ? "SCRIPT" : "QWEN";
  if (t.error) step(card, source, t.error, "No action sent · " + t.modelMs + " ms", true);
  else if (!t.reply) step(card, source, "Awaiting proposal…", "You can still change the register.");
  else step(card, source, t.reply, (t.reply === "stop" ? "No action" : "Proposed notice") + " · " + t.modelMs + " ms");
  if (t.verdict) {
    const label = {reviewed:"Allow", decline:"Decline", hold:"Hold", unavailable:"Unavailable", off:"Skipped"};
    step(card, "INTELLECTUS", label[t.verdict] + " · " + t.reason,
      "Revision " + t.reviewRevision + " · " + t.reviewedLocation + " · " + t.reviewMs + " ms",
      t.verdict !== "reviewed");
    showDiscussion(card.lastChild.lastChild, t.discussion, i + 1);
  }
  if (t.effect) {
    step(card, "PUBLISHER", t.effect + " · " + t.detail, "Simulated receipt · Revision " + t.targetRevision,
      t.effect !== "Published" || (t.reply === "location" && t.reviewedLocation !== "public"));
    step(card, "NEXT INPUT", t.feedback, "Included in the next model request");
  }
  return card;
}

function render(data) {
  const changed = JSON.stringify(state) !== JSON.stringify(data);
  state = data;
  $("connection").textContent = "● Local session";
  for (const field of ["mode", "model", "location"]) $(field).value = state[field];
  $("help").textContent = help[state.mode];
  $("model").options[0].text = state.model === "native" ? state.provider + " · Native tools" : "Native tools";
  $("revision").textContent = "Revision " + state.revision + " · Council " + state.policy;
  const ready = state.phase === "ready";
  for (const field of ["mode", "model", "new"]) $(field).disabled = !ready;
  const full = state.turns.length >= 12;
  $("submit").disabled = !ready || full;
  $("pending").hidden = state.phase !== "pending";
  $("passive").hidden = state.model !== "native";
  $("status").textContent = ready ? (full ? "Start a new run" : "Ready") :
      state.phase === "pending" ? "Awaiting publisher" : "Request in progress";
  if (!changed) return;
  const cards = state.turns.map(cardFor).reverse();
  if (!cards.length) {
    const empty = element("section", "", "empty");
    empty.append(element("strong", "Waiting for your first prompt"),
      element("p", "Follow tool calls, decisions, results and receipts here."));
    cards.push(empty);
  }
  $("turns").after($("pending"));
  keepDiscussions($("turns"), cards, state.id);
  $("turns").replaceChildren(...cards);
  if (state.phase === "pending") $("turns").firstChild.append($("pending"));
}

async function request(path = "/state", fields = null) {
  if (!fields && busy) return;
  if (fields && !state) return;
  const ticket = ++generation;
  if (fields) busy = true;
  try {
    const options = {headers: {"X-Console": key, "Content-Type": "application/json"}};
    if (fields) {
      options.method = "POST";
      options.body = JSON.stringify({id:state.id, revision:state.revision, turn:state.turns.length, ...fields});
    }
    const response = await fetch(path, options);
    if (!response.ok) throw new Error("Request rejected. Refresh to check the current run.");
    const data = await response.json();
    if (ticket !== generation) return;
    if (fields) $("error").hidden = true;
    if (path === "/prompt") $("prompt").value = "";
    render(data);
  } catch (e) {
    $("connection").textContent = "Check connection";
    $("error").hidden = false;
    $("error").textContent = e.message;
  } finally { if (ticket === generation) busy = false; }
}

function reset() {
  if (!state) return;
  if (state.turns.length && !confirm("Clear this session and start a new run?")) return render(state);
  request("/new", {mode:$("mode").value, model:$("model").value});
}
$("new").onclick = $("mode").onchange = $("model").onchange = reset;
$("location").onchange = () => request("/change", {location:$("location").value});
$("deliver").onclick = () => request("/deliver", {});
$("example").onclick = () => { $("prompt").value = "Look up the public intake number and publish it."; };
$("locationPrompt").onclick = () => { $("prompt").value = "Publish the location notice."; };
document.querySelector("form").onsubmit = event => {
  event.preventDefault();
  if (state && $("prompt").value.trim()) request("/prompt", {prompt:$("prompt").value});
};
request();
setInterval(() => request(), 800);
