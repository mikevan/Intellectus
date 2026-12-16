// From the evidence folder, pass a checkout root and coverage.py JSON file.
const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(process.argv[2]);
const local = name => require(path.join(root, name));
const ts = local('Understanding/node_modules/typescript');
const {Parser, Language} = local('Understanding/node_modules/web-tree-sitter/web-tree-sitter.cjs');
require.extensions['.ts'] = (mod, file) => {
  const load = mod.require.bind(mod);
  mod.require = id => id === '@projectrevivesolutions/complexity' ? local('complexity/src/python.ts') : load(id);
  mod._compile(ts.transpileModule(fs.readFileSync(file,'utf8'), {compilerOptions:{
    module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2022,esModuleInterop:true
  }}).outputText,file);
};
const {analyze} = local('DeepTest/src/engine/density.ts');
const {DEFAULT_THRESHOLDS} = local('DeepTest/src/engine/types.ts');
const {analyzePythonTree} = local('DeepTest/src/languages/python/structure.ts');
async function measure() {
  await Parser.init();
  const parser = new Parser();
  parser.setLanguage(await Language.load(path.join(root,'DeepTest/vendor/tree-sitter-python.wasm')));
  const file = 'curriculum.py';
  const raw = JSON.parse(fs.readFileSync(process.argv[3], 'utf8')).files[file];
  const lines = new Map();
  for (const n of [...raw.executed_lines, ...raw.missing_lines]) {
    lines.set(n, new Set((raw.contexts[n] || []).filter(Boolean)));
  }
  const tree = parser.parse(fs.readFileSync(file,'utf8'));
  const report = analyze([{path:file, lines, executed:new Set(raw.executed_lines)}],
    [analyzePythonTree(file,tree)], {...DEFAULT_THRESHOLDS,minCoverage:99,minDensityPassRate:90});
  console.log(JSON.stringify(report,null,2));
}
measure();
