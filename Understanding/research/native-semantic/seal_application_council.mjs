import {readFileSync,writeFileSync} from 'node:fs';
import {sealApplicationCouncil} from '../knowledge/committee.mjs';
const [input,output,...flags]=process.argv.slice(2);
const entries=JSON.parse(readFileSync(input,'utf8'));
writeFileSync(output,JSON.stringify(sealApplicationCouncil(entries,{complete:flags.includes('--complete')}),null,2),{flag:'wx'});
