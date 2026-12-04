import assert from 'node:assert/strict';
import test from 'node:test';
import {sealApplicationCouncil,specialistRoles} from '../knowledge/committee.mjs';
test('application packet completeness and deterministic sealing',()=>{
 const records=specialistRoles.map(role=>({role,method:'test',body:{status:'proposed',value:role}}));
 assert.deepEqual(sealApplicationCouncil(records,{complete:true}),sealApplicationCouncil(records,{complete:true}));
 assert.throws(()=>sealApplicationCouncil(records.slice(1),{complete:true}));
 assert.throws(()=>sealApplicationCouncil([...records,records[0]]));
});
test('conceptual proposal cannot claim verification',()=>{
 assert.throws(()=>sealApplicationCouncil([{role:'conceptual',method:'test',body:{status:'verified-in-scope'}}]));
});
