import {createHash} from 'node:crypto';
const hash = v=>createHash('sha256').update(JSON.stringify(v)).digest('hex');
const clone=v=>structuredClone(v);
const roles=['structural','behavioral','causal','mathematical','conceptual','domain','skeptic'];
export const specialistRoles=Object.freeze([...roles]);
function packet(role,method,body){const value={role,method,body:clone(body)};return {...value,digest:hash(value)};}
function validatePacket(p,role){
 if(p.role!==role||typeof p.method!=='string'||typeof p.body!=='object'||p.digest!==hash({role:p.role,method:p.method,body:p.body}))throw Error('Invalid specialist packet');
 return clone(p);
}

// Seal the seven contributions in the original packet format for audit and replay.
export function sealApplicationCouncil(entries, { complete = false } = {}) {
  if (!Array.isArray(entries)) throw Error('Expected specialist entries');
  const packets = [],
    seen = new Set();
  for (const e of entries) {
    validateEntry(e, seen);
    seen.add(e.role);
    packets.push(validatePacket(packet(e.role, e.method, e.body), e.role));
  }
  if (complete && roles.some((r) => !seen.has(r))) throw Error('Missing application specialist');
  return { scope: 'application-exploratory', complete: roles.every((r) => seen.has(r)), packets, digest: hash(packets) };
}

function validateEntry(e, seen) {
  if (
    !e ||
    !roles.includes(e.role) ||
    seen.has(e.role) ||
    typeof e.method !== 'string' ||
    !e.method ||
    !e.body ||
    typeof e.body !== 'object'
  )
    throw Error('Invalid application specialist entry');
  if (!['observed', 'proposed', 'unresolved', 'verified-in-scope'].includes(e.body.status))
    throw Error('Invalid application specialist status');
  if (e.body.status === 'verified-in-scope' && !['behavioral', 'mathematical', 'skeptic'].includes(e.role))
    throw Error('Unsupported application verification promotion');
}
