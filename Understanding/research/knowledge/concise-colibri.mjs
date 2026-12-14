import { affinePort } from './affine-port.mjs';

function prompt(role, n) {
  const instructions =
    role === 'conceptual'
      ? 'From the observations propose an affine candidate if possible. Do calculations privately. Output the candidate first, then a hypothesis of at most 12 words. If unsupported use null.'
      : 'Only infer business context from supplied evidence. If context is absent reply exactly {"candidate":null,"hypothesis":"Business context unknown."} Do not solve the equation.';
  return (
    instructions +
    ' Output one compact JSON object, no markdown or explanation. Shape: {"candidate":{"type":"affine-integer-v1","intercept":"INTEGER","coefficients":["INTEGER", "..."]},"hypothesis":"BRIEF"} or {"candidate":null,"hypothesis":"BRIEF"}. Coefficients must be ' +
    n +
    ' decimal integer strings in input order. Never claim verification.'
  );
}

export function conciseColibriPort({ maxTokens = 512, ...options }) {
  return affinePort({ ...options, maxTokens }, prompt, 512);
}
