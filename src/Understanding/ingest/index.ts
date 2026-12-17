// Ingestion: turn a corpus into PARSED assertions and nothing else.
//
// The rule E3 rests on: every assertion carries the source construct it was mechanically derived from and the
// adapter rule that produced it, so any assertion can be audited backwards to a location and a rule. Nothing is
// asserted because it is obviously true, nothing is inferred, and no relation is used that the vocabulary did not
// already have. If this file ever writes a relationship a human or a model concluded, E3 is measuring the wrong
// thing and the result is void.
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import type { Concept, ConceptId } from "../concepts/index.js";
import { Journal, literal } from "../journal/index.js";
import { canonPath, effectProjection, unwrapAwaited, fingerprint, IR_SCHEMA, type Expr, type FunctionIR, type Operand, type Stmt } from "../ir/index.js";
import { encodeFunctions as encodePython, ENCODER as PY_ENCODER } from "../adapters/python/index.js";
import { encodeFunctions as encodeTypeScript, ENCODER as TS_ENCODER } from "../adapters/typescript/index.js";

export interface IngestReport {
  files: number;
  modules: number;
  executables: number;
  assertions: number;
  byRelation: Record<string, number>;
  /** Names a call site could not be resolved to a concept in this corpus, with how many times. */
  unresolvedCalls: Record<string, number>;
  resolvedCalls: number;
  /** IR-6 Composition. */
  invocations: number;
  values: number;
  flows: number;
  /** Call sites whose callee did not resolve: recorded, never guessed. */
  unresolvedInvocations: number;
  ambiguousInvocations: number;
  /** I-0 accounting. An invocation whose only candidate callee is the caller itself: direct recursion. No CALLS
   * edge is written for it (a self-loop says nothing about composition), so it belongs to none of the three
   * buckets above and used to be the invocation that made their sum one short of `invocations`. */
  selfInvocations: number;
  /** I-0 accounting. Call sites merged by the effect/bind rule above: one call in the source reported twice by the
   * projection becomes one invocation. The difference between invocations in the store and receiver or call
   * occurrences read straight from the IR is accounted for here and nowhere else. */
  sitesMerged: number;
  /** I-0 accounting. Of the merged sites, those carrying a receiver: the whole difference between the store’s
   * receiver arguments and the receiver occurrences the producer instrument reads from the IR. */
  sitesMergedWithReceiver: number;
  /** I-0 accounting. Receiver-bearing call sites read straight from the semantic projection, before the merge:
   * the population the producer instrument counts. */
  receiverSitesFromProjection: number;
  /** I-0 accounting. Receiver-bearing call sites the ingestion additionally finds inside returned and thrown
   * operands, which the producer instrument does not walk. The two receiver totals differ by this and the merge. */
  receiverSitesFromOperand: number;
  /** I-0 accounting. HAS_ARGUMENT assertions carrying role=receiver: the population the origin instrument reads. */
  receiverArguments: number;
}

/** Each assertion records the rule that made it. The rule names are this file's only vocabulary. */
type Rule =
  | "module-from-file"
  | "executable-from-function"
  | "name-from-declaration"
  | "member-from-enclosing-module"
  | "fingerprint-from-ir"
  | "effect-from-projection"
  | "predicate-from-projection"
  | "calls-from-resolved-callee"
  // IR-6 Composition rules. Each names the IR-5 construct it reads; none of them infers anything.
  | "parameter-from-arity"
  | "return-from-projection"
  | "invocation-from-call-in-projection"
  | "argument-from-call-operand"
  | "outcome-from-call-site"
  | "flow-argument-to-parameter"
  | "flow-return-to-outcome"
  | "flow-outcome-to-return"
  // IR-7 Receiver
  | "receiver-from-member-call"
  | "flow-receiver-to-argument"
  // IR-8 Value Continuity. Each writes FLOWS_TO only where the IR establishes value identity between a producer's
  // value or outcome and the receiver value. An identifiable producer expression is necessary, not sufficient.
  | "flow-binding-to-receiver"
  | "flow-invocation-outcome-to-receiver";

export async function ingest(j: Journal, files: string[], corpusRoot: string): Promise<IngestReport> {
  const state = ingestionState(j, files);
  const { report, count, siteFacts } = state;

  // pass 1: concepts and everything derivable from one function in isolation
  for (const file of files) {
    const rel = canonPath(file.startsWith(corpusRoot) ? file.slice(corpusRoot.length).replace(/^[\\/]+/, "") : file);
    const text = readFileSync(file, "utf8");
    const sourceHash = createHash("sha256").update(text).digest("hex").slice(0, 12);
    const isPython = file.endsWith(".py");
    const base = parsed(file);

    const mod = j.concept("module");
    report.modules++;
    j.assert({
      ...base,
      subject: mod.id,
      relation: "RENDERS_AS",
      object: literal("path", rel),
      attributes: { language: isPython ? "python" : "typescript" },
      evidence: { rule: "module-from-file" satisfies Rule, file: rel, sourceHash },
    });
    count("RENDERS_AS");

    for (const [name, fn] of isPython ? await encodePython(text) : await encodeTypeScript(text)) {
      recordDefinition(state, mod, rel, sourceHash, name, fn);
    }
  }

  // pass 2: every call in a projection becomes an invocation concept, because two calls to one callee are two
  // flows and a function-to-function edge cannot tell them apart. Its callee resolves only when the operation
  // names exactly one declared function in this corpus; otherwise the invocation is recorded as unresolved or
  // ambiguous and NO callee edge and NO flow is written. A guess about which function was meant is an inference.
  // What the IR-8 pass needs, collected as pass 2 writes it. Reading the store back mid-transaction would see
  // nothing, because events are applied at commit; that was a real defect and this is the fix.
  connectCalls(state);

  // ---- IR-8 Value Continuity ----
  //
  // A receiver value is joined to the value or outcome that produced it, and only where the IR establishes value
  // identity. An identifiable producer expression is necessary and NOT sufficient:
  //
  //   receiver `value N`  -> the outcome of the invocation whose call was bound to N, when N is bound exactly once
  //                          AND that binding is a call, so an outcome exists in the store to flow from.
  //   receiver `computed` -> the outcome of the invocation in the same expression, when that expression IS a call.
  //                          A non-call producer is never converted into an invocation outcome.
  //   receiver `read`     -> nothing: the producer expression is identifiable and the entity in the member is not.
  //
  // Ambiguous or unavailable producers create no edge. Ingestion only: no relation added, no encoder changed, no
  // callee resolved.
  const byExecutable = new Map<ConceptId, typeof siteFacts>();
  for (const f of siteFacts) {
    const l = byExecutable.get(f.concept) ?? [];
    l.push(f);
    byExecutable.set(f.concept, l);
  }

  for (const facts of byExecutable.values()) linkReceivers(state, facts);

  return report;
}

type Definition = {
  fn: FunctionIR;
  concept: Concept;
  file: string;
  name: string;
  params: ConceptId[];
  ret?: ConceptId;
  sourceHash: string;
};

type SiteFact = {
  concept: ConceptId;
  fn: FunctionIR;
  file: string;
  sourceHash: string;
  operation: string;
  siteKey: string;
  outcomeId: ConceptId;
  outcomeAssertion: number;
  receiverValue?: ConceptId;
  receiverFrom?: string;
  receiverAssertion?: number;
  receiverOperand?: Operand;
};

type Site = { operation: string; args: Operand[]; isOutcomeReturned: boolean; receiver?: Operand };

/** A call site's identity: what it calls, with what, on what. The same key pass 2 deduplicates sites on. */
const siteKeyOf = (operation: string | undefined, args: Operand[], receiver: Operand | undefined): string =>
  JSON.stringify([operation ?? null, args, receiver ?? null]);

const callKey = (operation: string, args: Operand[], under: unknown) => JSON.stringify([operation, args, under]);

function ingestionState(j: Journal, files: string[]) {
  const report: IngestReport = {
    files: files.length,
    modules: 0,
    executables: 0,
    assertions: 0,
    byRelation: {},
    unresolvedCalls: {},
    resolvedCalls: 0,
    invocations: 0,
    values: 0,
    flows: 0,
    unresolvedInvocations: 0,
    ambiguousInvocations: 0,
    selfInvocations: 0,
    sitesMerged: 0,
    sitesMergedWithReceiver: 0,
    receiverSitesFromProjection: 0,
    receiverSitesFromOperand: 0,
    receiverArguments: 0,
  };
  const count = (rel: string) => {
    report.byRelation[rel] = (report.byRelation[rel] ?? 0) + 1;
    report.assertions++;
  };
  const byName = new Map<string, ConceptId[]>(); // declared name -> concepts with that name
  return { j, report, count, byName, irs: [] as Definition[], siteFacts: [] as SiteFact[] };
}

type Ingestion = ReturnType<typeof ingestionState>;

function parsed(file: string) {
  const isPython = file.endsWith(".py");
  const encoder = isPython ? PY_ENCODER : TS_ENCODER;
  const base = { source: "PARSED" as const, asserter: encoder, confidence: 1, ir_schema: IR_SCHEMA, encoder };
  return base;
}

function recordDefinition(state: Ingestion, mod: Concept, rel: string, sourceHash: string, name: string, fn: FunctionIR) {
  const { j, count, report, irs, byName } = state;
  const base = parsed(rel);
  const isPython = rel.endsWith(".py");
  const ex = j.concept("executable");
  report.executables++;
  const nameId = j.assert({
    ...base,
    subject: ex.id,
    relation: "RENDERS_AS",
    object: literal("identifier", name),
    attributes: { language: isPython ? "python" : "typescript" },
    evidence: { rule: "name-from-declaration" satisfies Rule, file: rel, construct: "function definition", sourceHash },
  });
  count("RENDERS_AS");
  j.assert({
    ...base,
    subject: ex.id,
    relation: "MEMBER_OF",
    object: mod.id,
    evidence: { rule: "member-from-enclosing-module" satisfies Rule, file: rel, sourceHash },
  });
  count("MEMBER_OF");
  j.assert({
    ...base,
    subject: ex.id,
    relation: "HAS_FINGERPRINT",
    object: literal("fingerprint", fingerprint(fn)),
    attributes: { kind: "intrinsic", valid_from: j.sequence + 1 },
    derived_from: [nameId],
    evidence: { rule: "fingerprint-from-ir" satisfies Rule, file: rel, sourceHash },
  });
  count("HAS_FINGERPRINT");
  recordEffects(state, ex, fn, rel, sourceHash);
  // IR-6: the boundary values. Parameters come from the arity the encoder recorded; the return comes from the
  // projection's return outcomes. Nothing here is inferred: a function of two inputs has two parameters.
  const params: ConceptId[] = [];
  for (let i = 0; i < fn.inputs; i++) {
    const v = j.concept("value");
    report.values++;
    j.assert({
      ...base,
      subject: ex.id,
      relation: "HAS_PARAMETER",
      object: v.id,
      attributes: { position: i },
      evidence: { rule: "parameter-from-arity" satisfies Rule, file: rel, construct: `parameter ${i}`, sourceHash },
    });
    count("HAS_PARAMETER");
    params.push(v.id);
  }
  let ret: ConceptId | undefined;
  if (effectProjection(fn).some((o) => o.what.kind === "return" && o.what.value !== undefined)) {
    const v = j.concept("value");
    report.values++;
    ret = v.id;
    j.assert({
      ...base,
      subject: ex.id,
      relation: "HAS_RETURN",
      object: v.id,
      evidence: { rule: "return-from-projection" satisfies Rule, file: rel, construct: "return with a value", sourceHash },
    });
    count("HAS_RETURN");
  }

  const list = byName.get(name) ?? [];
  list.push(ex.id);
  byName.set(name, list);
  irs.push({ fn, concept: ex, file: rel, name, params, ret, sourceHash });
}

function recordEffects(state: Ingestion, ex: Concept, fn: FunctionIR, rel: string, sourceHash: string) {
  const { j, count } = state;
  const base = parsed(rel);
  for (const o of effectProjection(fn)) {
    if (o.what.kind === "CALL_EXTERNAL" || o.what.kind === "WRITE" || o.what.kind === "EMIT") {
      j.assert({
        ...base,
        subject: ex.id,
        relation: "HAS_EFFECT",
        object: literal("effect", { operation: o.what.operation, args: o.what.args.length, under: o.under !== null }),
        attributes: { kind: o.what.kind },
        evidence: { rule: "effect-from-projection" satisfies Rule, file: rel, sourceHash },
      });
      count("HAS_EFFECT");
    }
    if (o.under) {
      j.assert({
        ...base,
        subject: ex.id,
        relation: "HAS_PREDICATE",
        object: literal("predicate", o.under),
        evidence: { rule: "predicate-from-projection" satisfies Rule, file: rel, sourceHash },
      });
      count("HAS_PREDICATE");
    }
  }
}

function mergeSites(effects: Map<string, Site[]>, binds: Map<string, Site[]>, report: IngestReport) {
  const sites: Site[] = [];
  for (const k of new Set([...effects.keys(), ...binds.keys()])) {
    const e = effects.get(k) ?? [],
      b = binds.get(k) ?? [];
    const chosen = e.length >= b.length ? e : b;
    const dropped = chosen === e ? b : e;
    report.sitesMerged += dropped.length;
    report.sitesMergedWithReceiver += dropped.filter((s) => s.receiver).length;
    const returned = [...e, ...b].some((x) => x.isOutcomeReturned);
    for (const site of chosen) sites.push({ ...site, isOutcomeReturned: returned });
  }
  sites.sort((x, y) => callKey(x.operation, x.args, null).localeCompare(callKey(y.operation, y.args, null)));
  return sites;
}

function collectSites(fn: FunctionIR, report: IngestReport) {
  const effects = new Map<string, Site[]>();
  const binds = new Map<string, Site[]>();
  const add = (
    m: Map<string, Site[]>,
    operation: string | undefined,
    args: Operand[],
    under: unknown,
    returned: boolean,
    receiver?: Operand,
    source: "projection" | "operand" = "projection"
  ): void => {
    if (!operation) return;
    if (receiver) {
      if (source === "operand") report.receiverSitesFromOperand++;
      else report.receiverSitesFromProjection++;
    }
    const k = callKey(operation, args, under) + JSON.stringify(receiver ?? null);
    const list = m.get(k) ?? [];
    list.push({ operation, args, isOutcomeReturned: returned, receiver });
    m.set(k, list);
  };
  const fromOperand = (o: Operand | undefined, under: unknown, returned: boolean): void => {
    const call = operandCall(o);
    if (call) add(binds, call.operation, call.args, under, returned, call.receiver, "operand");
  };
  for (const o of effectProjection(fn)) {
    if (o.what.kind === "CALL_EXTERNAL") add(effects, o.what.operation, o.what.args, o.under, false, o.what.receiver);
    else if (o.what.kind === "return" || o.what.kind === "throw")
      fromOperand(o.what.value, o.under, o.what.kind === "return");
    else if (o.what.kind === "bind") {
      const { inner } = unwrapAwaited(o.what.expr);
      if (inner.kind === "call") add(binds, inner.operation, inner.args, o.under, false, inner.receiver);
    }
  }
  return mergeSites(effects, binds, report);
}

type Invocation = { definition: Definition; site: Site; index: number; inv: Concept };

function recordReceiver(state: Ingestion, call: Invocation) {
  const { j, report, count } = state;
  const { site, index, inv, definition } = call;
  const { params, file, sourceHash } = definition;
  const base = parsed(file);
  // IR-7: the receiver, as a boundary value of this invocation. Recorded, not interpreted, and not used to
  // resolve the callee in this round.
  let receiverValue: ConceptId | undefined;
  let receiverAssertion: number | undefined;
  if (site.receiver) {
    const rv = j.concept("value");
    report.values++;
    receiverAssertion = j.assert({
      ...base,
      subject: inv.id,
      relation: "HAS_ARGUMENT",
      object: rv.id,
      attributes: { position: -1, role: "receiver", from: site.receiver.kind },
      evidence: {
        rule: "receiver-from-member-call" satisfies Rule,
        file,
        operation: site.operation,
        site: index,
        construct: "the entity the operation acts on",
        sourceHash,
      },
    });
    receiverValue = rv.id;
    report.receiverArguments++;
    count("HAS_ARGUMENT");
    if (site.receiver.kind === "input" && params[site.receiver.index] !== undefined) {
      j.assert({
        ...base,
        subject: params[site.receiver.index],
        relation: "FLOWS_TO",
        object: rv.id,
        evidence: {
          rule: "flow-receiver-to-argument" satisfies Rule,
          file,
          operation: site.operation,
          site: index,
          construct: `parameter ${site.receiver.index} is the receiver`,
          sourceHash,
        },
      });
      count("FLOWS_TO");
      report.flows++;
    }
  }
  return { receiverValue, receiverAssertion };
}

function recordArguments(state: Ingestion, call: Invocation) {
  const { j, report, count } = state;
  const { site, index, inv, definition } = call;
  const { params, file, sourceHash } = definition;
  const base = parsed(file);
  // the arguments, whatever the callee turns out to be
  const argValues: ConceptId[] = [];
  for (const [position, arg] of site.args.entries()) {
    const v = j.concept("value");
    report.values++;
    j.assert({
      ...base,
      subject: inv.id,
      relation: "HAS_ARGUMENT",
      object: v.id,
      attributes: { position, from: arg.kind },
      evidence: {
        rule: "argument-from-call-operand" satisfies Rule,
        file,
        operation: site.operation,
        site: index,
        sourceHash,
      },
    });
    count("HAS_ARGUMENT");
    argValues.push(v.id);
    // a parameter of this function passed straight through as an argument is the same value crossing outward
    if (arg.kind === "input" && params[arg.index] !== undefined) {
      j.assert({
        ...base,
        subject: params[arg.index],
        relation: "FLOWS_TO",
        object: v.id,
        evidence: {
          rule: "flow-argument-to-parameter" satisfies Rule,
          file,
          operation: site.operation,
          site: index,
          construct: `parameter ${arg.index} passed as argument ${position}`,
          sourceHash,
        },
      });
      count("FLOWS_TO");
      report.flows++;
    }
  }
  return argValues;
}

function recordInvocation(state: Ingestion, definition: Definition, site: Site, index: number) {
  const { j, count, report, siteFacts } = state;
  const { fn, concept, file, ret, sourceHash } = definition;
  const base = parsed(file);
  const inv = j.concept("invocation");
  report.invocations++;
  j.assert({
    ...base,
    subject: concept.id,
    relation: "HAS_INVOCATION",
    object: inv.id,
    evidence: {
      rule: "invocation-from-call-in-projection" satisfies Rule,
      file,
      operation: site.operation,
      site: index,
      sourceHash,
    },
  });
  count("HAS_INVOCATION");
  const call = { definition, site, index, inv };
  const { receiverValue, receiverAssertion } = recordReceiver(state, call);
  const argValues = recordArguments(state, call);
  const outcome = j.concept("value");
  report.values++;
  const outcomeAssertion = j.assert({
    ...base,
    subject: inv.id,
    relation: "HAS_OUTCOME",
    object: outcome.id,
    evidence: { rule: "outcome-from-call-site" satisfies Rule, file, operation: site.operation, site: index, sourceHash },
  });
  count("HAS_OUTCOME");
  siteFacts.push({
    concept: concept.id,
    fn,
    file,
    sourceHash,
    operation: site.operation,
    siteKey: siteKeyOf(site.operation, site.args, site.receiver),
    outcomeId: outcome.id,
    outcomeAssertion,
    receiverValue,
    receiverFrom: site.receiver?.kind,
    receiverAssertion,
    receiverOperand: site.receiver,
  });
  if (site.isOutcomeReturned && ret) {
    j.assert({
      ...base,
      subject: outcome.id,
      relation: "FLOWS_TO",
      object: ret,
      evidence: {
        rule: "flow-outcome-to-return" satisfies Rule,
        file,
        operation: site.operation,
        site: index,
        construct: "the call's outcome is returned",
        sourceHash,
      },
    });
    count("FLOWS_TO");
    report.flows++;
  }
  return { call, argValues, outcome };
}

function resolveTarget(state: Ingestion, operation: string, caller: ConceptId) {
  const { report, byName } = state;
  const targets = byName.get(operation) ?? [];
  if (targets.length !== 1) {
    report.unresolvedCalls[operation] = (report.unresolvedCalls[operation] ?? 0) + 1;
    if (targets.length) report.ambiguousInvocations++;
    else report.unresolvedInvocations++;
    return;
  }
  if (targets[0] === caller) {
    report.selfInvocations++;
    return;
  }
  return targets[0];
}

function connectInvocation(state: Ingestion, recorded: ReturnType<typeof recordInvocation>, callee: Definition) {
  const { call, argValues, outcome } = recorded;
  const { j, report, count } = state;
  const { site, index, inv, definition } = call;
  const { concept, file, sourceHash } = definition;
  const base = parsed(file);
  const target = callee.concept.id;
  j.assert({
    ...base,
    subject: inv.id,
    relation: "INVOKES",
    object: target,
    evidence: { rule: "calls-from-resolved-callee" satisfies Rule, file, operation: site.operation, site: index },
  });
  count("INVOKES");
  j.assert({
    ...base,
    subject: concept.id,
    relation: "CALLS",
    object: target,
    evidence: { rule: "calls-from-resolved-callee" satisfies Rule, file, operation: site.operation },
  });
  count("CALLS");
  report.resolvedCalls++;

  // the crossing: argument i of the site is parameter i of the callee; the callee's return is the outcome
  const calleeParams = callee.params;
  for (const [position, av] of argValues.entries()) {
    const cp = calleeParams[position];
    if (cp === undefined) continue;
    j.assert({
      ...base,
      subject: av,
      relation: "FLOWS_TO",
      object: cp,
      evidence: {
        rule: "flow-argument-to-parameter" satisfies Rule,
        file,
        operation: site.operation,
        site: index,
        construct: `argument ${position} to parameter ${position}`,
        sourceHash,
      },
    });
    count("FLOWS_TO");
    report.flows++;
  }
  const calleeReturn = callee.ret;
  if (calleeReturn) {
    j.assert({
      ...base,
      subject: calleeReturn,
      relation: "FLOWS_TO",
      object: outcome.id,
      evidence: {
        rule: "flow-return-to-outcome" satisfies Rule,
        file,
        operation: site.operation,
        site: index,
        construct: "the callee's return becomes this call's outcome",
        sourceHash,
      },
    });
    count("FLOWS_TO");
    report.flows++;
  }
}

function connectCalls(state: Ingestion) {
  const definitions = new Map(state.irs.map((d) => [d.concept.id, d]));
  for (const definition of state.irs) {
    const sites = collectSites(definition.fn, state.report);
    for (const [index, site] of sites.entries()) {
      const recorded = recordInvocation(state, definition, site, index);
      const target = resolveTarget(state, site.operation, definition.concept.id);
      if (target !== undefined) connectInvocation(state, recorded, definitions.get(target)!);
    }
  }
}

function receiverProducer(f: SiteFact, bound: Map<number, Expr[]>) {
  const receiver = f.receiverOperand;
  if (receiver?.kind === "computed") return receiver.expr;
  if (receiver?.kind !== "value") return;
  const bindings = bound.get(receiver.id);
  if (bindings?.length === 1) return bindings[0];
}

function linkReceivers(state: Ingestion, facts: SiteFact[]) {
  const { j, report, count } = state;
  const base = parsed(facts[0].file);
  const fn = facts[0].fn;
  const boundExpr = boundExpressions(fn);

  for (const f of facts) {
    if (!f.receiverValue || f.receiverAssertion === undefined) continue;
    const producer = receiverProducer(f, boundExpr);
    if (producer?.kind !== "call" || !producer.operation) continue;
    const outcome = outcomeOfProducer(facts, producer);
    if (!outcome) continue;
    const bound = f.receiverFrom === "value";
    const rule = bound ? "flow-binding-to-receiver" : "flow-invocation-outcome-to-receiver";
    const construct = bound
      ? `the outcome of ${producer.operation}() was bound and used as the receiver of ${f.operation}`
      : `the outcome of ${producer.operation}() is the receiver of ${f.operation}`;
    j.assert({
      ...base,
      subject: outcome.id,
      relation: "FLOWS_TO",
      object: f.receiverValue,
      derived_from: [outcome.assertion, f.receiverAssertion],
      evidence: { rule, file: f.file, operation: f.operation, construct, sourceHash: f.sourceHash },
    });
    count("FLOWS_TO");
    report.flows++;
  }
}

function boundExpressions(fn: FunctionIR) {
  const boundExpr = new Map<number, Expr[]>();
  const walkBind = (body: Stmt[]): void => {
    for (const st of body) {
      if (st.kind === "bind") {
        const l = boundExpr.get(st.id) ?? [];
        l.push(st.expr);
        boundExpr.set(st.id, l);
      } else if (st.kind === "branch") {
        walkBind(st.then);
        walkBind(st.else);
      }
    }
  };
  walkBind(fn.body);
  return boundExpr;
}

function outcomeOfProducer(facts: SiteFact[], producer: Expr) {
  if (producer.kind !== "call") return undefined;
  const key = siteKeyOf(producer.operation, producer.args, producer.receiver);
  const matches = facts.filter((x) => x.siteKey === key);
  if (matches.length !== 1) return undefined; // two identical call sites: identity is ambiguous
  return { id: matches[0].outcomeId, assertion: matches[0].outcomeAssertion };
}

function operandCall(o?: Operand): Extract<Expr, { kind: "call" }> | undefined {
  if (!o) return;
  if (o.kind === "negated") return operandCall(o.operand);
  if (o.kind === "read") return operandCall(o.object);
  if (o.kind !== "computed") return;
  const { inner } = unwrapAwaited(o.expr);
  return inner.kind === "call" ? inner : undefined;
}
