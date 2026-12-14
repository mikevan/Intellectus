// Run once per implementation, in separate Node processes so the parser state is independent.
import { readFileSync, writeFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { resolve } from 'node:path';

const load = (name) => import(pathToFileURL(resolve(process.argv[2], name + '.js')));
const { Journal } = await load('journal/index');
const { ingest } = await load('ingest/index');
const { project, canonicalise, fingerprint } = await load('ir/index');
const { walkOccurrences, projectedSites, reconcileCallSites } = await load('query/callsites');
const { classifyLoss } = await load('query/loss');
const { classifyReceiverOrigins } = await load('query/origin');
const { checkSufficiency } = await load('query/sufficiency');
const { classifyProducers } = await load('query/producer');
const { measureContainers } = await load('query/containers');
const { derivePath } = await load('query/derive');
const { declareScope, declareAuthorityOver } = await load('scopes/index');

function pathControls() {
  const j = new Journal();
  j.begin('diamond with a cycle');
  const ids = ['start', 'left', 'right', 'end', 'isolated'].map((n) => declareScope(j, n, 'owner'));
  for (const [a, b] of [
    [0, 1],
    [0, 2],
    [2, 3],
    [1, 3],
    [3, 0],
  ])
    declareAuthorityOver(j, ids[a], ids[b], 'owner');
  j.commit();
  const paths = [];
  for (const start of ids)
    for (const end of ids) {
      for (const bidirectional of [true, false])
        for (const maxDepth of [0, 1, 2, 4]) {
          paths.push(
            derivePath(j, start, end, {
              allowedRelations: ['AUTHORITATIVE_OVER'],
              allowedSources: ['DECLARED'],
              maxDepth,
              bidirectional,
            }),
          );
        }
    }
  return stable(j, paths);
}

// Compare IDs by creation order. Journal concept IDs and timestamps vary across runs.
function stable(j, value) {
  const ids = new Map(
    j
      .history()
      .filter((e) => e.kind === 'CONCEPT')
      .map((e, i) => [e.concept.id, 'id' + i]),
  );
  return JSON.parse(JSON.stringify(value, (_, v) => ids.get(v) ?? v));
}

async function measure(name) {
  const dir = 'corpora/' + name;
  const language = name.endsWith('python') ? 'python' : 'typescript';
  const { encodeFunctions } = await load('adapters/' + language + '/index');
  const files = JSON.parse(readFileSync(dir + '/MANIFEST.json', 'utf8')).files;
  const sources = files.map((f) => ({
    path: f.path,
    language,
    source: readFileSync(dir + '/src/' + f.path, 'utf8'),
  }));
  const fns = [];
  for (const file of sources) {
    for (const [name, fn] of await encodeFunctions(file.source)) fns.push({ file: file.path, name, fn });
  }
  const functions = fns.map(({ file, name, fn }) => ({
    file,
    name,
    fn,
    canonical: canonicalise(fn),
    projection: project(fn),
    fingerprint: fingerprint(fn),
    occurrences: walkOccurrences(fn),
    sites: projectedSites(fn),
  }));
  const j = new Journal();
  j.begin(name);
  const report = await ingest(
    j,
    files.map((f) => dir + '/src/' + f.path),
    dir + '/src',
  );
  j.commit();
  const outputs = stable(j, {
    functions,
    report,
    assertions: j.liveAssertions().map(({ at, ...a }) => a),
    reconciliation: reconcileCallSites(j, fns),
    origins: classifyReceiverOrigins(j),
    producers: classifyProducers(new Map(fns.map((f, i) => [String(i), f.fn]))),
    loss: classifyLoss(j),
    sufficiency: checkSufficiency(j),
    containers: await measureContainers(sources),
  });
  return { files: files.length, functions: fns.length, outputs };
}
const results = { paths: pathControls() };
for (const name of ['ir0-typescript', 'radon-python', 'toml-python']) results[name] = await measure(name);
writeFileSync(process.argv[3], JSON.stringify(results));
