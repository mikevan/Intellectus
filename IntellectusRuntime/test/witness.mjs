import { registerHooks, createRequire } from 'node:module';
import { beforeEach, afterEach } from 'node:test';
import fs from 'node:fs';
import path from 'node:path';
const witness = createRequire(import.meta.url)('../../Witness/hooks/witness.cjs');
const folder=process.env.TRACE_DIR;
const sources=JSON.parse(fs.readFileSync(path.join(folder,'modules.json')));
registerHooks({load(url,context,next) {
  return Object.hasOwn(sources,url) ? {format:'module',source:sources[url],shortCircuit:true} : next(url,context);
}});
const records=[];
beforeEach(ctx=>witness.begin(path.relative(process.cwd(),process.argv[1]).replaceAll('\\','/')+'#'+ctx.fullName));
afterEach(()=>{
  const record=witness.end();
  if(!record || record.boundary) throw Error('Missing test boundary');
  records.push({test:record.test,files:record.files});
});
process.on('exit',()=>{
  const executed={};
  for(const [file,cov] of Object.entries(witness.snapshot()))
    executed[file]=Object.keys(cov.s).filter(k=>cov.s[k]).map(k=>cov.statementMap[k].start.line);
  fs.writeFileSync(path.join(folder,process.pid+'.trace.json'),JSON.stringify({records,executed}));
});
