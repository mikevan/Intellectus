import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync, mkdtempSync, writeFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { Journal, literal } from "../../src/journal/index.js";
import { checkSufficiency } from "../../src/query/sufficiency.js";
import { classifyReceiverOrigins } from "../../src/query/origin.js";
import { classifyProducers } from "../../src/query/producer.js";
import { classifyLoss } from "../../src/query/loss.js";
import { derivePath } from "../../src/query/derive.js";
import { declareScope, declareAuthorityOver, hasStanding } from "../../src/scopes/index.js";
import { match } from "../../src/query/match.js";
import { walkOccurrences, reconcileCallSites, reconcileExecutable } from "../../src/query/callsites.js";
import { ingest } from "../../src/ingest/index.js";
import { canonicalise, project, } from "../../src/ir/index.js";
import { parse, text } from "../../src/adapters/treeSitter.js";
import { encodeFunctions as py } from "../../src/adapters/python/index.js";
import { encodeFunctions as ts } from "../../src/adapters/typescript/index.js";
const x = { kind: "input", index: 0 };
const call = (operation) => ({ kind: "computed", expr: { kind: "call", operation, args: [x] } });
const effect = (operation) => ({
    kind: "effect",
    effect: { kind: "CALL_EXTERNAL", operation, args: [] },
});
const predicate = { kind: "truthy", operand: x, negated: false };
const fn = (...body) => ({ inputs: 1, body });
for (const [name, count] of [
    ["ir0-typescript", 58],
    ["radon-python", 137],
    ["toml-python", 56],
]) {
    test(name + " reconciles every source executable with the ingested journal", async () => {
        const root = "corpora/" + name;
        const files = JSON.parse(readFileSync(root + "/MANIFEST.json", "utf8")).files;
        const source = root + "/src";
        const encode = name === "ir0-typescript" ? ts : py;
        const all = [];
        for (const { path } of files) {
            const encoded = await encode(readFileSync(source + "/" + path, "utf8"));
            for (const [name, fn] of encoded)
                all.push({ file: path, name, fn });
        }
        const j = new Journal();
        j.begin();
        const report = await ingest(j, files.map((f) => source + "/" + f.path), source);
        j.commit();
        assert.equal(report.executables, count);
        const actual = reconcileCallSites(j, all);
        assert.deepEqual(actual.unpaired, { inIrOnly: [], inStoreOnly: [] });
        assert.equal(actual.executables.length, count);
        assert.equal(actual.totals.T + actual.totals.pseudoT, report.invocations);
        assert.equal(classifyReceiverOrigins(j).receivers, report.receiverArguments);
        const loss = classifyLoss(j);
        assert.equal(loss.classified + loss.resolved, report.invocations);
        const threads = checkSufficiency(j);
        assert.equal(threads.qualifying, threads.threads.filter((t) => t.qualification.qualifies).length);
        for (const f of all)
            assert.equal(match(f.fn, f.fn, [], ["preserve"]).verdict, "EXACT_FINGERPRINT");
    });
}
for (const [label, left, right, reachable] of [
    ["left exits", true, false, true],
    ["right exits", false, true, true],
    ["both exit", true, true, false],
    ["neither exits", false, false, true],
]) {
    test("branch continuation when " + label, () => {
        const branch = {
            kind: "branch",
            predicate,
            then: left ? [{ kind: "return" }] : [effect("yes")],
            else: right ? [{ kind: "throw" }] : [],
        };
        const input = fn(branch, effect("after"));
        const after = walkOccurrences(input).occurrences.find((o) => o.operation === "after");
        assert.equal(after.reachable, reachable);
        assert.equal(after.inRule, reachable);
        assert.equal(project(input).outcomes.some((o) => o.what.kind === "CALL_EXTERNAL" && o.what.operation === "after"), reachable);
        if (left !== right)
            assert.ok(after.under);
    });
}
test("nested exits keep dead code visible only to the diagnostic walk", () => {
    const exit = { kind: "branch", predicate, then: [{ kind: "throw" }], else: [{ kind: "return" }] };
    const input = fn({ kind: "branch", predicate, then: [exit], else: [exit] }, effect("dead"));
    assert.equal(walkOccurrences(input).occurrences[0].reason, "unreachable");
    assert.equal(walkOccurrences(input).valuelessThrows, 2);
});
const guard = {
    kind: "and",
    operands: [
        { kind: "not", operand: { kind: "absent", operand: call("absent"), negated: false } },
        { kind: "compare", op: "EQ", left: call("lhs"), right: call("rhs") },
        { kind: "opaque", category: "other" },
    ],
};
const expressions = [
    { kind: "operand", operand: call("wrapped") },
    { kind: "member", object: call("object"), property: "a" },
    { kind: "index", object: call("base"), at: call("idx") },
    { kind: "arith", op: "ADD", left: call("add"), right: x },
    { kind: "test", predicate: guard },
    { kind: "choose", predicate: guard, whenTrue: call("yes"), whenFalse: call("no") },
    { kind: "unknown", reason: "unrepresented" },
];
for (const expr of expressions)
    test("occurrence paths inside " + expr.kind, () => {
        const input = fn({ kind: "evaluate", expr });
        const walk = walkOccurrences(input);
        assert.equal(walk.steps.length, 0);
        assert.deepEqual(walk.occurrences.filter((o) => o.reason === "predicate").map((o) => o.operation), expr.kind === "test" || expr.kind === "choose" ? ["absent", "lhs", "rhs"] : []);
        assert.equal(walk.occurrences.filter((o) => o.reason === "expression-operand").length, { operand: 1, member: 1, index: 2, arith: 1, test: 0, choose: 2, unknown: 0 }[expr.kind]);
    });
for (const kind of ["EMIT", "WRITE"])
    test(kind + " distinguishes receiver, callback, and argument calls", () => {
        const callback = { kind: "behaviour", inputs: 0, body: [effect("deferred")] };
        const input = fn({
            kind: "effect",
            effect: { kind, operation: "send", receiver: call("target"), args: [call("arg"), callback] },
        });
        const walked = walkOccurrences(input);
        assert.deepEqual(walked.occurrences.map((o) => o.reason), ["nested-argument", "behaviour", "receiver"]);
        assert.deepEqual(walked.steps.map((s) => s.kind), [kind.toLowerCase()]);
        const report = reconcileCallSites(new Journal(), [{ file: "f", name: "send", fn: input }]);
        assert.deepEqual(report.a1.kindMismatches, ["f::send::0"]);
    });
test("an invocation found only in storage is a discrepancy", () => {
    const stored = {
        file: "f",
        name: "test",
        ordinal: 0,
        invocations: [{ operation: "extra", coarse: JSON.stringify(["extra", [], null]) }],
        effects: [],
    };
    const r = reconcileExecutable("f", "test", 0, fn(), stored);
    assert.equal(r.rows[0].operation, "extra");
    assert.deepEqual(r.rows[0].classes, ["ingestion-discrepancy"]);
    assert.equal(r.keysByMapping.ambiguous, 1);
});
test("a nested awaited call retains the original site and both dependency levels", () => {
    const input = fn({
        kind: "evaluate",
        expr: { kind: "awaited", of: { kind: "awaited", of: { kind: "call", operation: "read", args: [] } } },
    });
    assert.deepEqual(walkOccurrences(input).occurrences[0].wrapper, ["awaited", "awaited"]);
    assert.equal(project(input).outcomes.filter((o) => o.what.kind === "COMPLETION_DEPENDENCY").length, 2);
});
test("scope cycles terminate, retain the shortest evidence and respect direction", () => {
    const j = new Journal();
    j.begin();
    const [a, b, c, d] = ["a", "b", "c", "d"].map((n) => declareScope(j, n, "owner"));
    declareAuthorityOver(j, a, b, "owner");
    declareAuthorityOver(j, b, a, "owner");
    const edge = declareAuthorityOver(j, b, c, "owner");
    j.commit();
    const opts = { allowedRelations: ["AUTHORITATIVE_OVER"], allowedSources: ["DECLARED"] };
    assert.equal(hasStanding(j, { level: "OWNER", scope: a }, d), false);
    assert.equal(derivePath(j, a, c, { ...opts, maxDepth: 1 }).outcome, "NOT_FOUND");
    assert.equal(derivePath(j, c, b, opts).outcome, "NOT_FOUND");
    assert.deepEqual(derivePath(j, c, b, { ...opts, bidirectional: true }).supporting, [edge]);
});
test("invalid assertion provenance cannot be committed by accident", () => {
    const j = new Journal();
    j.begin();
    const id = j.concept("executable").id;
    const mod = j.concept("module").id;
    const a = {
        subject: id,
        relation: "MEMBER_OF",
        object: mod,
        source: "PARSED",
        asserter: "unit",
        confidence: 1,
    };
    assert.throws(() => j.assert({ ...a, confidence: NaN }), /Confidence/);
    assert.throws(() => j.assert({ ...a, authority: { level: "OWNER", scope: id } }), /authority scope/);
    assert.throws(() => j.assert({ ...a, object: literal("name", "mod") }), /literal/);
    assert.throws(() => j.assert({ ...a, relation: "COPIED_FROM" }), /Lineage/);
    assert.throws(() => j.assert({ ...a, supersedes: 999 }), /Cannot supersede/);
    const first = j.assert(a);
    j.assert({ ...a, supersedes: first });
    j.abort();
    assert.deepEqual(j.about(id), []);
    assert.equal(j.getConcept(id), undefined);
});
test("journal distinguishes invalid final event from corruption in the middle", () => {
    const dir = mkdtempSync(join(tmpdir(), "journal-"));
    try {
        const file = join(dir, "events");
        writeFileSync(file, "{}");
        assert.deepEqual(new Journal(file).history(), []);
        writeFileSync(file, '{}\n{"kind":"BEGIN"}\n');
        assert.throws(() => new Journal(file), /not an event/);
    }
    finally {
        rmSync(dir, { recursive: true, force: true });
    }
});
test("unary signs and unsupported operators remain distinct", async () => {
    const source = "def math(x):\n a = +x\n b = ~x\n c = x ** 2\n return f(+x, ~x)\n";
    assert.equal(text(await parse("python", source)), source);
    const body = JSON.stringify([...(await py(source)).values()]);
    assert.match(body, /binary \*\*/);
    assert.match(body, /unary/);
    const other = JSON.stringify([
        ...(await ts("function math(x:number){const a=-x,b=+x,c=!x; if (~x) return -3; return b;}")).values(),
    ]);
    assert.match(other, /negated/);
    assert.match(other, /"-3"/);
});
for (const expr of expressions.filter((e) => e.kind === "arith" || e.kind === "choose")) {
    test("classifies a computed " + expr.kind + " receiver without inventing an invocation", () => {
        const input = fn({
            kind: "effect",
            effect: { kind: "CALL_EXTERNAL", operation: "use", args: [], receiver: { kind: "computed", expr } },
        });
        const r = classifyProducers(new Map([["use", input]]));
        assert.equal(r.records[0].producerKind, expr.kind === "arith" ? "arithmetic" : "choose");
        assert.deepEqual(canonicalise(input), input);
    });
}
