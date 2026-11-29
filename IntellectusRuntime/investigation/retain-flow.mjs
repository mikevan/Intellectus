import { existsSync, readFileSync } from 'node:fs';
import { basename } from 'node:path';
import { claim, evidence, ResearchJournal } from '../../Understanding/research/knowledge/knowledge.mjs';

const [structuralPath, flowPath, journalPath] = process.argv.slice(2);
if (!structuralPath || !flowPath || !journalPath || existsSync(journalPath)) {
  throw new Error('Usage: node retain-flow.mjs <structural-json> <flow-json> <new-journal>');
}
const structuralBytes = readFileSync(structuralPath);
const flowBytes = readFileSync(flowPath);
const structural = JSON.parse(structuralBytes);
const flow = JSON.parse(flowBytes);
if (flow.status !== 'verified-in-scope' || flow.verification.length !== 2 ||
    !flow.verification.every(trial => trial.passed)) {
  throw new Error('Expected a bounded independently checked flow');
}
const references = [
  evidence(structuralBytes, 'IntellectusRuntime', 'MBCC structural inspection', basename(structuralPath)),
  evidence(flowBytes, 'IntellectusRuntime', 'fresh subprocess probes and omission checks', basename(flowPath)),
];
const selected = new Set(flow.candidate.discovery);
const sites = new Set(flow.records.filter(record => selected.has(record.id))
  .flatMap(record => record.trace.map(([file, line]) => `${file}:${line}`)));
const constructSites = structural.files.flatMap(file => file.constructSites
  .filter(site => sites.has(`${file.path.replace(/^src\//, '')}:${site.line}`))
  .map(site => ({ ...site, file: file.path })));
const journal = new ResearchJournal(journalPath);
for (const reference of references) journal.recordArtifact(reference);
const result = claim({
  subject: flow.candidate.entry,
  contractId: flow.verifier,
  kind: 'observed',
  representation: { type: 'cross-invocation-observation', version: 1 },
  payload: { obligation: flow.obligation, candidate: flow.candidate, constructSites,
    localVerifierDisposition: flow.status, trials: flow.verification },
  assumptions: [flow.scope, 'Reached source lines do not establish decision outcomes'],
  evidenceRefs: references.map(reference => reference.digest),
});
journal.recordClaim(result);
console.log(result.id, constructSites.length);

