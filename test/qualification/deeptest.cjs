const fs=require('node:fs'), path=require('node:path'), {pathToFileURL}=require('node:url');
const {spawnSync}=require('node:child_process');
const ts=require('../../Understanding/node_modules/typescript');
const {Parser,Language}=require('../../Understanding/node_modules/web-tree-sitter/web-tree-sitter.cjs');
const out=path.resolve(process.argv[2]);
const root=path.resolve(__dirname,'../..');
const compilation = spawnSync(process.execPath, ['../tools/project.cjs','test','tsc','-p','tsconfig.test.json'],
  {cwd:path.join(root,'Understanding'),encoding:'utf8'});
if(compilation.status!==0) throw Error(compilation.stdout+compilation.stderr);
process.chdir(root);
const read=p=>JSON.parse(fs.readFileSync(path.join(out,p)));
const save=(p,value)=>fs.writeFileSync(path.join(out,p),JSON.stringify(value,null,2));
function compile(source,module) {
  return ts.transpileModule(source,{compilerOptions:{module,target:ts.ScriptTarget.ES2022,esModuleInterop:true}}).outputText;
}
// Only load local copies of DeepTest and its workspace dependencies.
require.extensions['.ts']=(mod,file)=>{
  const load=mod.require.bind(mod);
  mod.require=id=>id==='@projectrevivesolutions/complexity'?require('../../src/complexity/typescript.ts'):load(id);
  mod._compile(compile(fs.readFileSync(file,'utf8'),ts.ModuleKind.CommonJS),file);
};
const {analyze}=require('../../src/DeepTest/engine/density.ts');
const {DEFAULT_THRESHOLDS}=require('../../src/DeepTest/engine/types.ts');
const settings=readSettings();
function readSettings() {
  const cfg=JSON.parse(fs.readFileSync('.vscode/settings.json','utf8'));
  return {...DEFAULT_THRESHOLDS,minCoverage:cfg['deeptest.thresholds.minCoverage'],
    minDensityPassRate:cfg['deeptest.thresholds.minDensityPassRate']};
}
const {analyzeTypeScriptTree}=require('../../src/DeepTest/languages/typescript/structure.ts');
const {Instrumenter}=require('../../src/Witness/instrument.ts');
function coverage(path) { return {path,lines:new Map(),executed:new Set()}; }
function score(label,coverages,structures,extra) {
  const report=analyze(coverages,structures,settings);
  const s=report.summary;
  const passing=report.files.reduce((n,f)=>n+f.passingLines,0);
  s.coverageOk=s.executableLines>0 && s.coveredLines*100>=s.executableLines*settings.minCoverage;
  s.densityPassRateOk=s.scoredLines>0 && passing*100>=s.scoredLines*settings.minDensityPassRate;
  const lines=report.files.flatMap(f=>f.lines).filter(l=>l.bar>0);
  const mean=lines.reduce((sum,l)=>sum+l.density,0)/lines.length;
  const summary={...report.summary,testsPerScoredLine:+mean.toFixed(3),...extra};
  if(label==='java') for(const key of Object.keys(summary))
    if(/complex|functions|campbell|mbcc/i.test(key)) delete summary[key];
  const {measuredFunctions,complexFunctions,...compact}=summary;
  console.log(label,compact.coveragePercent,compact.densityPassRate);
  save(label+'.json',{...report,summary});
  return compact;
}
function java() {
  const coverages=[], structures=[];
  let branches=0,coveredBranches=0,direct=0,live=0;
  for(const [file,rows] of Object.entries(read('java-lines.json'))) {
    const cov=coverage(file),depth=new Map();
    for(const [key,row] of Object.entries(rows)) {
      const n=+key;
      depth.set(n,row.depth);
      cov.lines.set(n,new Set(row.tests.length?row.tests:row.live?['karaf:lifecycle']:[]));
      if(row.hit) cov.executed.add(n);
      direct+=Number(row.tests.length>0);
      live+=Number(row.live);
      branches+=row.branches;
      coveredBranches+=row.coveredBranches;
    }
    coverages.push(cov);
    structures.push({path:file,depth,routes:new Map(),functions:[],declarations:new Set(),unreachable:new Set()});
  }
  if(!live || !direct) throw Error('Empty execution data');
  return score('java',coverages,structures,{direct,live,branches,coveredBranches});
}
async function javascript() {
  await Parser.init();
  const parser=new Parser(),modules={},coverages={},structures=[];
  const dir=fs.mkdtempSync(path.join(out,'witness-'));
  for(const lang of ['typescript','javascript']) {
    parser.setLanguage(await Language.load(path.resolve('DeepTest/vendor/tree-sitter-'+lang+'.wasm')));
    const isTS=lang==='typescript';
    const files=isTS?fs.readdirSync('src/Understanding',{recursive:true}).filter(f=>f.endsWith('.ts'))
      .map(f=>'src/Understanding/'+f.replaceAll('\\','/')):['IntellectusRuntime/bridge.mjs',...fs.readdirSync('Understanding/research/knowledge')
      .filter(f=>f.endsWith('.mjs')&&!f.endsWith('.test.mjs')).map(f=>'Understanding/research/knowledge/'+f)];
    for(const file of files.sort()) {
      const source=fs.readFileSync(file,'utf8');
      const tree=parser.parse(source);
      if(tree.rootNode.hasError) throw Error(file);
      structures.push(analyzeTypeScriptTree(file,tree));
      tree.delete();
      const {code,maps}=new Instrumenter(parser).instrument(file,source,true);
      const cov=coverages[file]=coverage(file);
      for(const s of Object.values(maps.statementMap)) cov.lines.set(s.start.line,new Set());
      const url=pathToFileURL(isTS?file.replace('src/Understanding/','Understanding/dist/src/').replace(/\.ts$/,'.js'):file).href;
      modules[url]=isTS?compile(code,ts.ModuleKind.ESNext):code;
    }
  }
  fs.writeFileSync(path.join(dir,'modules.json'),JSON.stringify(modules));
  const child=spawnSync(process.execPath,['--import',pathToFileURL(path.join(__dirname,'witness.mjs')).href,
    '--test','--test-reporter=tap','out-test/test/**/*.test.js','research/knowledge/*.test.mjs',
    '../test/qualification/bridge.test.mjs','research/native-semantic/test_application_council.mjs'],
    {cwd:'Understanding',encoding:'utf8',env:{...process.env,TRACE_DIR:dir,INTELLECTUS_MONOREPO:root,
      INTELLECTUS_UNDERSTANDING:path.resolve('Understanding')}});
  fs.writeFileSync(path.join(out,'witness.tap'),child.stdout+child.stderr);
  if(child.status!==0) throw Error(child.stderr.slice(0,500)+child.stdout.slice(0,700));
  const records=[];
  for(const p of fs.readdirSync(dir).filter(p=>p.endsWith('.trace.json'))) {
    const trace=JSON.parse(fs.readFileSync(path.join(dir,p)));
    for(const [file,lines] of Object.entries(trace.executed)) for(const n of lines) coverages[file].executed.add(n);
    for(const record of trace.records) {
      records.push(record);
      for(const [file,lines] of Object.entries(record.files)) for(const n of lines)
        coverages[file].lines.get(n)?.add(record.test);
    }
  }
  save('attribution.json',records);
  const parents=records.filter(r=>!r.child);
  const ids=new Set(parents.map(r=>r.test));
  if(records.some(r=>!ids.has(r.test))) throw Error('Unattributed subprocess');
  if(ids.size!==parents.length || ids.size!==Number(child.stdout.match(/# pass (\d+)/)?.[1])) throw Error('Attribution count '+ids.size+'/'+records.length);
  const result={};
  for(const [name,prefix] of [['understanding','src/Understanding/'],['knowledge','Understanding/research/'],['bridge','IntellectusRuntime/']]) {
    const selected=f=>f.path.startsWith(prefix);
    result[name]=score(name,Object.values(coverages).filter(selected),structures.filter(selected),{suiteTests:ids.size});
  }
  return result;
}
(async()=>save('coverage.json',{java:java(),...await javascript()}))();
