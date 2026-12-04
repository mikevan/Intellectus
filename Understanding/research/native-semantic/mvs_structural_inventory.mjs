/** Actual shared MBCC measurements and Python encoder coverage; no inferred semantic flow count. */
import {createRequire} from 'node:module';
import {readFileSync,writeFileSync,readdirSync} from 'node:fs';
import {resolve,join,relative} from 'node:path';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
import {encodeFunctions} from '../../dist/src/adapters/python/index.js';
const root=fileURLToPath(new URL('../../../',import.meta.url));
const req=createRequire(join(root,'Understanding/package.json'));
const {Parser,Language}=req('web-tree-sitter');
const complexity=req('../complexity/dist/index.js');
const [packageDir,output]=process.argv.slice(2);
if(!packageDir||!output)throw Error('package directory and output file required');
await Parser.init();
const parser=new Parser();
parser.setLanguage(await Language.load(readFileSync(req.resolve('tree-sitter-python/tree-sitter-python.wasm'))));
const STOP=new Set(['function_definition','class_definition','lambda']);
const DECISIONS=new Set(['if_statement','elif_clause','for_statement','while_statement','except_clause','match_statement','case_clause','conditional_expression','boolean_operator']);
const files=[];const funcs=[];
for(const f of readdirSync(join(packageDir,'src/mvs')).filter(x=>x.endsWith('.py')).sort()){
 const path=join(packageDir,'src/mvs',f);const bytes=readFileSync(path);const source=bytes.toString('utf8');
 const tree=parser.parse(source);if(!tree||tree.rootNode.hasError)throw Error('parse failure '+f);
 const fn=complexity.findPythonFunctions(tree.rootNode);const scores=complexity.measurePython(fn);
 const ir=await encodeFunctions(source);const irs=[...ir.entries()];
 files.push({file:relative(packageDir,path),sha256:createHash('sha256').update(bytes).digest('hex'),functions:fn.length,encoder_functions:ir.size});
 if(irs.length!==fn.length)throw Error('encoder inventory disagreement '+f);
 for(let i=0;i<fn.length;i++){
  const item=fn[i];const nodes=[];const calls=[];const regions=[];
  const walk=(n,rootNode=false)=>{
    if(!rootNode&&STOP.has(n.type))return;
    if(DECISIONS.has(n.type))regions.push({kind:n.type,line:n.startPosition.row+1,end:n.endPosition.row+1});
    if(n.type==='call'){
      const target=n.childForFieldName('function');
      if(target?.type==='identifier')calls.push({name:target.text,line:n.startPosition.row+1,kind:'lexical-name'});
    }
    if(n.type==='return_statement'||n.type==='raise_statement')nodes.push({kind:n.type,line:n.startPosition.row+1});
    for(const c of n.namedChildren)if(c)walk(c);
  };walk(item.node,true);
  const parents=[];for(let n=item.node.parent;n;n=n.parent){if(n.type==='function_definition'||n.type==='class_definition')parents.unshift(n.childForFieldName('name')?.text??'<unnamed>');}
  const [encodedName,encoded]=irs[i];
  const opacity={};const walkIr=(value)=>{if(!value||typeof value!=='object')return;if(value.kind==='opaque'){const key=value.category+':'+(value.statementClass??'unknown');opacity[key]=(opacity[key]??0)+1;}for(const v of Object.values(value))walkIr(v);};walkIr(encoded);
  funcs.push({id:f+':'+[...parents,item.name].join('.')+':'+(item.node.startPosition.row+1),file:f,name:item.name,line:item.node.startPosition.row+1,end:item.node.endPosition.row+1,metrics:scores[i],regions,terminals:nodes,calls,encoder_name:encodedName,encoder_opacity:opacity});
 }
 tree.delete();
}
const names=new Map();for(const f of funcs){if(!names.has(f.name))names.set(f.name,[]);names.get(f.name).push(f.id);}
for(const f of funcs)f.local_call_candidates=f.calls.filter(c=>names.has(c.name)).map(c=>({...c,candidates:names.get(c.name)}));
const doc={scope:'structural candidate inventory; lexical call candidates not resolved runtime edges; decision-region sites are not feasible paths or MBCC scores; encoder opacity retained',files,functions:funcs,summary:{functions:funcs.length,syntactic_regions:funcs.reduce((n,f)=>n+f.regions.length,0),sum_mbcc:funcs.reduce((n,f)=>n+f.metrics.mbcc,0),local_call_sites:funcs.reduce((n,f)=>n+f.local_call_candidates.length,0)}};
writeFileSync(output,JSON.stringify(doc,null,2),{flag:'wx'});console.log(JSON.stringify(doc.summary));
