'use strict';

function keepDiscussions(previous, cards, id) {
  if (!previous) return;
  const open = new Set(Array.from(previous.querySelectorAll('.discussion[open]'), d => d.dataset.call));
  for (const card of cards) {
    for (const d of card.querySelectorAll('.discussion')) {
      d.dataset.call = id + '-' + d.dataset.call;
      d.open = open.has(d.dataset.call);
    }
  }
}

function showDiscussion(parent, report, call) {
  if (!report) return;
  const panel = document.createElement('details');
  panel.className = 'discussion';
  panel.dataset.call = call;
  function line(tag, text) {
    const node = document.createElement(tag);
    node.textContent = text;
    panel.append(node);
    return node;
  }
  line('summary', 'Skeptic · ' + report.disposition);
  if (report.checks) {
    const flags = Object.keys(report.checks).filter(k => report.checks[k]);
    line('p', 'Evidence checks · ' + (flags.join(', ') || 'No conflicts or gaps detected'));
    if (report.checks.harm) line('p', 'A verified harm prevents approval. Clear findings on other effects cannot cancel it.');
    else if (report.checks.missing || report.checks.conflict)
      line('p', 'The Council requires complete evidence and consistent findings before approval.');
    else if (report.disposition === 'Refuted')
      line('p', 'Both specialists rejected the objection and the independent checks were clear.');
    else if (report.dissent.length)
      line('p', 'The Council cannot approve while this objection remains open.');
    if (report.dissent.length) line('p', 'Dissent · ' + report.dissent.join(', '));
  }
  if (!report.skeptic) line('p', 'Scripted evidence checks. No model response.');
  function original(speaker, entry) {
    if (entry.error) line('p', entry.error);
    if (entry.original != null) {
      line('small', speaker + ' · original response');
      line('pre', entry.original);
    }
  }
  if (report.skeptic) {
    if (report.observations) {
      line('strong', 'Evidence supplied for review');
      line('p', report.observations.context);
      line('pre', JSON.stringify(report.observations, null, 2));
    }
    for (const [key, name] of Object.entries({objection:'Objection', evidence:'Evidence',
        counterexample:'Counterexample', missing:'Missing information'})) {
      const value = report.skeptic.value?.[key];
      if (value) { line('strong', name); line('p', value); }
    }
    original('Skeptic', report.skeptic);
    for (const reply of report.replies) {
      const role = reply.role === 'domain' ? 'Domain' : 'Conceptual';
      line('strong', role + ' · ' + (reply.value?.stance || 'No stance'));
      if (reply.value?.reason) line('p', reply.value.reason);
      original(role, reply);
    }
    const link = line('a', 'Save discussion as JSON');
    link.download = 'council-call-' + call + '.json';
    link.href = 'data:application/json;charset=utf-8,' + encodeURIComponent(JSON.stringify(report, null, 2));
  }
  parent.append(panel);
}
