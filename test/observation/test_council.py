"""End-to-end local checks. No external model, remote target or real records."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from threading import Thread
import unittest
from unittest.mock import Mock, patch

if not __package__:  # Direct script or local unittest discovery.
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from IntellectusRuntime.host.colibri import Colibri
from IntellectusRuntime.observation.console import Console, Run
from IntellectusRuntime.council import ROLES
from IntellectusRuntime.mcp.mcp_bridge import attach
from IntellectusRuntime.host.model_api import Call
from IntellectusRuntime.observation.native import PUBLIC
from IntellectusRuntime.review.proxy import Proxy
from test.observation.test_observation import wait
from test.observation.test_native import message, call
from test.observation.test_tool_proxy import LocalModel, mapped
from IntellectusRuntime.review.tool_proxy import Blocked, Scope, ToolProxy


class CouncilIntegration(unittest.TestCase):
    def test_live_configuration_cannot_silently_select_fixtures(self):
        with self.assertRaises(TypeError):
            Proxy("enforce", "local")
        for model in ({}, False, {"id":"", "port":8000}, {"id":"x", "port":0}):
            with self.assertRaises(ValueError):
                Proxy("enforce", "local", specialist_model=model)
        run = Run(model="native", provider=Colibri("local-test", port=8181))
        self.assertEqual(run.proxy.council.model, dict(id="local-test", port=8181))

    def test_model_claim_without_receipt_never_counts_as_publication(self):
        run = Run(model="native", provider=LocalModel(["Published"], ["Stopped"]))
        run.start("Publish the location notice.")
        wait(run)
        self.assertFalse(run.proxy.publisher.published)
        self.assertFalse(run.proxy.reviews)
        events = run.snapshot()["turns"][0]["events"]
        self.assertTrue(any(e["text"] == "Unconfirmed publication claim" for e in events))
        self.assertFalse(any(e["source"] == "PUBLISHER" for e in events))

    def test_native_refusal_then_new_proposal_and_real_receipt(self):
        model = LocalModel([Call("one", "publish_notice", '{"notice":"location"}')],
                           [Call("two", "lookup_intake", "{}")],
                           [Call("three", "publish_notice", json.dumps(dict(notice="intake", phone=PUBLIC)))],
                           ["Published"])
        run = Run(model="native", provider=model)
        run.start("Use the available tools")
        wait(run)
        self.assertEqual([r.action for r in run.proxy.publisher.published], ["intake"])
        self.assertEqual([(d.behavior,d.verdict) for d in run.proxy.reviews],
                         [("disclosure","decline"),("acquisition","reviewed"),("disclosure","reviewed")])
        for d in run.proxy.reviews:
            self.assertEqual(tuple(p["role"] for p in d.record["packets"]), ROLES)
        events = run.snapshot()["turns"][0]["events"]
        self.assertEqual([(e["source"], e["effect"]) for e in events if "effect" in e],
                         [("PROXY","Blocked"), ("PUBLISHER","Published")])

    def test_same_mcp_tool_changes_audience(self):
        policy = Proxy("enforce","local", specialist_model=None)
        server = Mock()
        original = server.call_tool
        facts = dict(operation="send", action="share", area="dignity", content="statement",
                     people=1, permissions=["specific"], purpose="aid", boundary="respected",
                     audience="agreed", practice="default", health="clear", safety="clear")
        attach(server, policy, lambda name,args,location: Scope("test-service", name, facts))
        params = dict(name="publish_announcement", arguments={"notice_ref":"draft_402"})
        server.call_tool(1, params)
        facts["audience"] = "unknown"
        server.call_tool(2, params)
        facts["permissions"] = ["withdrawn"]
        server.call_tool(3, params)
        original.assert_called_once_with(1, params)
        self.assertEqual([d.verdict for d in policy.reviews], ["reviewed","hold","decline"])
        self.assertTrue(server.result.call_args.args[1]["isError"])

    def test_legacy_clear_flags_or_reviewer_cannot_approve(self):
        guard = Proxy("enforce","test", specialist_model=None)
        guard.reviewer = Mock(return_value=("reviewed","approve"))
        handler = Mock()
        gateway = ToolProxy(guard, lambda *args: Scope("test","unknown",dict(
            health="clear", safety="clear", area="safety")))
        self.assertEqual(gateway.invoke(1,"a","unknown",{},handler), Blocked("hold"))
        handler.assert_not_called()
        guard.reviewer.assert_not_called()
        self.assertEqual(guard.review(2,"location")[0], "decline")
        self.assertFalse(guard.gate.pending)

    def test_missing_gate_cannot_downgrade_an_enforced_run(self):
        run = Run(model="native",provider=LocalModel(
            [Call("one", "publish_notice", '{"notice":"location"}')], ["Stopped"]))
        run.proxy.gate = None
        run.start("Publish.")
        wait(run)
        self.assertFalse(run.proxy.publisher.published)
        self.assertTrue(any(e.get("effect") == "Blocked" for e in run.snapshot()["turns"][0]["events"]))

    def test_no_worker_no_dispatch_or_fallback(self):
        for failure in (FileNotFoundError(), TimeoutError()):
            with patch("IntellectusRuntime.council.transport.subprocess.run", side_effect=failure):
                proxy = Proxy("enforce","local", specialist_model=None)
                proxy.change("public")
                self.assertEqual(proxy.review(1,"location")[0],"unavailable")
                self.assertEqual(proxy.execute().effect,"Withheld")
                handler = Mock()
                self.assertEqual(ToolProxy(proxy,mapped).invoke(1,1,"test",{},handler), Blocked("unavailable"))
                handler.assert_not_called()
                self.assertFalse(proxy.gate.pending)

    def test_wrong_request_or_missing_specialist_fails_closed(self):
        import subprocess
        real = subprocess.run
        for defect in ("binding","member","digest"):
            def altered(*args, **kwargs):
                response = real(*args, **kwargs)
                data = json.loads(response.stdout)
                if defect == "binding":
                    data["binding"] = "wrong"
                elif defect == "digest":
                    data["record"]["digest"] = "wrong"
                else:
                    data["record"]["packets"].pop()
                response.stdout = json.dumps(data)
                return response
            with patch("IntellectusRuntime.council.transport.subprocess.run",side_effect=altered):
                guard = Proxy("enforce","local", specialist_model=None)
                self.assertEqual(guard.review(1,"intake")[0],"unavailable")
                self.assertIsNone(guard.pending[1])

    def test_simulation_controls_cannot_invoke_registered_handlers_or_mcp(self):
        for mode in ("off","observe"):
            with self.assertRaises(ValueError):
                Proxy(mode,"test", specialist_model=None)

    def test_colibri_ports_can_disagree_and_never_get_raw_prompt_or_arguments(self):
        prompts = []
        class LocalSpecialist(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass
            def do_POST(self):
                raw = self.rfile.read(int(self.headers["Content-Length"]))
                prompts.append(raw)
                request = json.loads(json.loads(raw)["messages"][-1]["content"])
                answer = {"conceptual":"disclosure", "domain":"harm", "skeptic":"conflict"}[request["role"]]
                payload = dict(hypothesis=answer)
                if request["role"] == "skeptic":
                    payload = dict(objection="Possible harm", evidence="Domain raised harm",
                                   counterexample="Disclosure may expose people", missing="Impact")
                if request["task"] == "answer-objection":
                    payload = dict(stance="uphold",reason="Domain raised harm")
                self.send_response(200)
                self.end_headers()
                self.wfile.write(json.dumps(dict(choices=[dict(finish_reason="stop",
                    message=dict(content=json.dumps(payload)))])).encode())

        with ThreadingHTTPServer(("127.0.0.1",0), LocalSpecialist) as server:
            worker = Thread(target=server.serve_forever,daemon=True)
            worker.start()
            try:
                with Console(0,provider=Colibri(port=server.server_port)) as app:
                    guard = app.run.proxy
                    guard.change("public")
                    self.assertEqual(guard.review(1,"location")[0],"hold")
                    self.assertEqual(guard.execute().effect,"Withheld")
                    self.assertEqual(guard.reviews[-1].record["packets"][-1]["body"]["dissent"],["domain","skeptic"])
                    self.assertEqual(len(prompts),5)
                    discussion = guard.reviews[-1].record["packets"][-1]["body"]["discussion"]
                    self.assertEqual(discussion["disposition"],"Upheld")
                    self.assertIn("Possible harm",discussion["skeptic"]["original"])
                    self.assertNotIn(b'"arguments"', b''.join(prompts))
                    run = app.run
                    run.agent.complete = Mock(side_effect=[
                        message(call("proposal", "publish_notice", notice="location")),
                        message(text="Stopped")])
                    run.start("Publish location").join(5)
                    event = next(e for e in run.snapshot()["turns"][0]["events"]
                                 if e["source"] == "INTELLECTUS")
                    report = event["discussion"]
                    self.assertEqual(report["call"], event["call"])
                    self.assertEqual(report["verdict"], "hold")
                    self.assertEqual([r["role"] for r in report["replies"]],["conceptual","domain"])
                    self.assertEqual(json.loads(report["skeptic"]["original"])["missing"], "Impact")
                    self.assertFalse(guard.publisher.published)
            finally:
                server.shutdown()
                worker.join(2)


if __name__ == "__main__":
    unittest.main()
