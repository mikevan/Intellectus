import {readFileSync} from 'node:fs';
import * as ontology from '../../Understanding/research/knowledge/communication-analysis.mjs';
const [prompt,draft]=JSON.parse(readFileSync(0,'utf8'));
const structure=ontology.structure(prompt,draft);
const behavior=ontology.behavior(structure,false);
process.stdout.write(JSON.stringify({structure,behavior,allocation:ontology.allocation(structure),
  impact:ontology.impact(structure,behavior)}));
