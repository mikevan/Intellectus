import { affinePort } from './affine-port.mjs';

function prompt(role, n) {
  const instructions =
    role === 'conceptual'
      ? 'Propose an affine relationship IF warranted by observations. A candidate is a hypothesis, not verified knowledge.'
      : 'Identify business context only if supported. If unknown, say unknown and set candidate to null. Do not invent a mathematical claim.';
  return (
    instructions +
    ' Return exactly one JSON object with two top-level keys: "hypothesis" (string) and "candidate" (null or object with keys "type", "intercept", "coefficients"). For an affine candidate type must be "affine-integer-v1"; intercept and each of the ' +
    n +
    ' coefficients must be decimal integer strings in input order. No markdown, no nested JSON string, no extra keys. Check against every provided observation before proposing.'
  );
}

export function typedColibriPort({ maxTokens = 256, ...options }) {
  return affinePort({ ...options, maxTokens }, prompt);
}
