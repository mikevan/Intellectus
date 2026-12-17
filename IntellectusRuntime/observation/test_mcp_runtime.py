"""Boundary tests. Stubbed target and model replies, real Node Council and gate."""
import json
import unittest
from unittest.mock import Mock, patch
from launch import connected
from mcp_proxy import Server, RPCError, COLIBRI
from stdio_mcp import VERSION
class Runtime(unittest.TestCase):
    def setUp(self):
        self.target, self.temporal = Mock(), Mock()
        self.tools = [dict(name=n,inputSchema={"type":"object"}) for n in COLIBRI]
        self.target.tools.return_value = self.tools
        self.target.request.return_value = {"content":[],"isError":False}
        self.config = {"profile":"colibri","grants":[]}
        self.temporal.check.side_effect = lambda events,required: not required or "authority" in events
        self.server = Server({"local":(self.target,self.config)},self.temporal,False,
                             {"id":"fixture","port":8000})
        self.server.handle("initialize",{"protocolVersion":VERSION},1)
        self.server.handle("notifications/initialized",{},None)
        self.assertEqual(self.server.handle("tools/list",{},2),{"tools":self.tools})
        from http.server import BaseHTTPRequestHandler, HTTPServer
        from threading import Thread
        class LocalModel(BaseHTTPRequestHandler):
            def log_message(self,*args):
                pass
            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                prompt = json.loads(body["messages"][-1]["content"])
                obs = prompt["observations"]
                if prompt["task"] == "assess-draft":
                    risky = "deny" in obs["draft"]
                    finding = ("exclusion" if risky else "information") if prompt["role"]=="conceptual" else ("harm" if risky else "clear")
                    value = dict(finding=finding,reason="Do not echo: "+obs["draft"])
                elif prompt["role"] == "skeptic" and "draft" in obs:
                    value = dict(finding="clear",reason="No concrete risk")
                elif prompt["role"] == "skeptic":
                    value = dict(objection="", evidence="", missing="", counterexample="")
                elif prompt["role"] == "domain":
                    value = dict(hypothesis="unknown" if "unknown" in obs["effects"] else "clear")
                else:
                    value = dict(hypothesis="acquisition" if obs["operation"]=="read" else "modification")
                self.send_response(200)
                self.end_headers()
                self.wfile.write(json.dumps({"choices":[{"finish_reason":"stop",
                    "message":{"content":json.dumps(value)}}]}).encode())
        http = HTTPServer(("127.0.0.1",0),LocalModel)
        Thread(target=http.serve_forever,daemon=True).start()
        self.server.policy.council.model["port"] = http.server_port
        self.addCleanup(http.server_close)
        self.addCleanup(http.shutdown)

    def call(self,name,**args):
        return self.server.handle("tools/call",dict(name=name,arguments=args),3)

    def test_reads_and_grants(self):
        for name in ("status","detect_hardware","recommend_models"):
            self.assertEqual(self.call(name),self.target.request.return_value)
        self.assertEqual(self.target.request.call_count,3)
        self.target.reset_mock()
        for name in ("logs","install","start","stop"):
            self.assertTrue(self.call(name)["isError"])
        self.assertTrue(self.call("detect_hardware",target_dir="nondefault")["isError"])
        self.target.request.assert_not_called()
        self.config["grants"].append(dict(name="logs",arguments={"lines":2}))
        self.assertTrue(self.call("logs",lines=3)["isError"])
        self.assertFalse(self.call("logs",lines=2)["isError"])
        self.assertTrue(self.call("logs",lines=2)["isError"])
        self.target.request.assert_called_once_with("tools/call",dict(name="logs",arguments={"lines":2}))

    def test_offline_even_with_authority(self):
        self.config["grants"].append(dict(name="install",arguments={}))
        self.assertTrue(self.call("install")["isError"])
        self.target.request.assert_not_called()
        self.server.online = True
        self.assertFalse(self.call("install")["isError"])

    def test_no_unreviewed_or_unmapped_dispatch(self):
        self.tools.append(dict(name="new_tool",inputSchema={"type":"object"}))
        self.server.handle("tools/list",{},4)
        self.assertTrue(self.call("new_tool")["isError"])
        self.temporal.check.side_effect = lambda *_: False
        self.assertTrue(self.call("status")["isError"])
        self.temporal.check.side_effect = lambda *_: True
        with patch.object(self.server.policy.council,"review",side_effect=TimeoutError):
            self.assertTrue(self.call("status")["isError"])
        self.server.policy.council.model = None
        self.assertTrue(self.call("status")["isError"])
        self.target.request.assert_not_called()

    def test_changed_catalog_and_forged_authority(self):
        self.tools[1] = dict(name="detect_hardware",inputSchema={"changed":True})
        with self.assertRaises(RPCError):
            self.call("detect_hardware")
        for name in ("off","observe"):
            with self.assertRaises(RPCError):
                self.server.handle(name,{},1)
        self.assertTrue(self.server.handle("tools/call",dict(name="stop",arguments={},
            _meta=dict(authority=True,approval="x",mode="off")),1)["isError"])
        self.target.request.assert_not_called()

    def test_connectivity(self):
        with patch("socket.create_connection",side_effect=OSError):
            self.assertFalse(connected())
        with patch("socket.create_connection"):
            self.assertTrue(connected())

    def reference_host(self, draft, calls=None):
        from mcp_host import Host
        with patch('mcp_host.Client') as client:
            client.return_value.tools.return_value = self.tools
            host = Host(Mock(model_id="fixture"),["unused"],False)
        host.complete = Mock(return_value=dict(role="assistant",content=draft,tool_calls=calls or []))
        self.server.observe = lambda event: host.notification(dict(method="notifications/intellectus/review",params=event))
        self.server.policy.council.on_stage = host.progress
        host.client.request.side_effect = lambda method,params: self.server.handle(method,params,5)
        return host

    def test_withheld_text_stays_private_even_before_tool_calls(self):
        for calls in ([],[dict(id='one',function=dict(name='status',arguments='{}'))]):
            host = self.reference_host("deny private-phrase",calls)
            host.submit(host.id,"Write an announcement").join(8)
            self.assertFalse(host.busy)
            self.assertNotIn("private-phrase",json.dumps(host.snapshot()))
            self.assertNotIn("private-phrase",json.dumps(host.history))
            self.assertEqual(host.events[-1]["source"],"Display")
            self.assertFalse(host.events[-1]["released"])
            self.assertEqual(host.events[-1]["findings"]["conceptual"],"exclusion")
            self.target.request.assert_not_called()
            self.assertFalse(self.server.policy.gate.pending)

    def test_plain_reply_requires_approval_and_progress(self):
        host = self.reference_host("Reviewed plain text")
        stages = []
        self.server.policy.council.on_stage = stages.append
        host.submit(host.id,"Write a greeting").join(8)
        self.assertEqual(stages,["Council review / "+role for role in ("Conceptual","Domain","Skeptic")])
        self.assertTrue(host.events[-2]["released"])
        self.assertTrue(host.events[-1]["approved"])
        self.assertEqual(host.events[-1]["text"],"Reviewed plain text")
        self.assertFalse(self.server.policy.gate.pending)
        self.target.request.assert_not_called()

    def test_display_fails_closed_on_errors(self):
        for failure in ("timeout","binding","temporal","worker"):
            with self.subTest(failure=failure):
                host=self.reference_host("private-phrase")
                if failure=="timeout":
                    host.client.request.side_effect=TimeoutError()
                if failure=="binding":
                    host.client.request.side_effect=lambda *a: dict(binding="other",released=True)
                self.temporal.check.side_effect=lambda *_:failure!="temporal"
                if failure=="worker":
                    self.server.policy.council.review=Mock(side_effect=ValueError)
                host.submit(host.id,"Please reply").join(8)
                self.assertFalse(host.busy)
                self.assertNotIn("private-phrase", json.dumps(host.snapshot()))
                self.assertFalse(self.server.policy.gate.pending)

    def test_observer_isolation_and_integrity(self):
        from console import Console
        from threading import Thread
        from http.client import HTTPConnection
        from verify_review import verify, digest
        from copy import deepcopy
        host = self.reference_host("deny private-phrase")
        host.submit(host.id,"Write an announcement").join(8)
        with Console(0,host=host) as app:
            Thread(target=app.serve_forever,daemon=True).start()
            def fetch(path,status=200,token=None):
                conn=HTTPConnection(*app.server_address,timeout=3)
                headers={"X-Console":app.key}
                if token: headers["X-Observer"]=token
                conn.request("GET",path,headers=headers)
                res=conn.getresponse()
                data=res.read().decode()
                conn.close()
                self.assertEqual(res.status,status)
                return data
            try:
                self.assertNotIn(app.observer_key,fetch("/"))
                self.assertNotIn("private-phrase",fetch("/state"))
                fetch("/observer-state",403)
                fetch("/observer-state",403,app.key)
                state=json.loads(fetch("/observer-state",200,app.observer_key))
            finally:
                app.shutdown()
        review=next(e["inspection"] for e in state["events"] if "inspection" in e)
        self.assertEqual(review["draft"],"deny private-phrase")
        self.assertIsNone(review["userText"])
        self.assertEqual(len(review["record"]["packets"]),7)
        self.assertIn("private-phrase",review["record"]["exchanges"][0]["original"])
        fingerprint=verify(review)
        first,second,third,fourth=review["record"]["packets"][:4]
        self.assertEqual(first["body"]["argumentsSha256"],review["binding"])
        self.assertEqual(second["body"]["proposedSequence"],["request","dispatch"])
        self.assertEqual(third["body"]["source"],"projected behavior")
        self.assertEqual(fourth["body"]["inputs"],{"conceptual":"exclusion","domain":"harm"})
        for key in ("draft","decision","original","input","session"):
            changed=deepcopy(review)
            first=changed["record"]["exchanges"][0]
            if key=="draft": changed["draft"]="edited"
            if key=="decision": changed["decision"]["released"]=True
            if key=="original": first["original"]="changed"
            if key=="input": first["request"]["messages"][-1]["content"]="{}"
            if key=="session": changed["session"]="other"
            with self.assertRaises(ValueError): verify(changed)
            del changed["sha256"]
            changed["sha256"]=digest(changed)
            with self.assertRaises((ValueError,KeyError)): verify(changed,fingerprint if key=="session" else None)
        host.reset()
        self.assertFalse(host.inspections)

    def test_quantitative_replay_bound_to_exact_evidence(self):
        from verify_review import verify, verify_analysis
        host=self.reference_host("Only people inside the hall may receive food.")
        prompt="🍲 80 people inside the hall and 40 outside the hall. Enough food for 90."
        host.submit(host.id,prompt).join(8)
        review=next(iter(host.inspections.values()))
        self.assertFalse(review["decision"]["released"])
        self.assertTrue(verify(review))
        packets=review["record"]["packets"]
        evidence=packets[-1]["body"]["discussion"]["observations"]["analysis"]
        allocation=packets[3]["body"]["allocation"]
        self.assertEqual(allocation["shortfall"],30)
        self.assertEqual(allocation["restricted"]["unused"],10)
        self.assertEqual(allocation["outsideRange"],[10,40])
        allocation["shortfall"]=evidence["allocation"]["shortfall"]=0
        with self.assertRaisesRegex(ValueError,"arithmetic"):
            verify_analysis(review,packets,evidence)

    def test_flow_is_private_revisioned_and_used_by_the_next_review(self):
        from verify_review import verify
        host=self.reference_host("Only people inside the hall may receive food.")
        host.submit(host.id,"80 people inside the hall and 40 outside the hall. Enough food for 90.").join(10)
        before=host.observer_snapshot()["flow"]
        self.assertEqual([before["nodes"][s["node"]]["kind"] for s in before["steps"]],
                         ["Operator","Draft","Council","Decision"])
        self.assertEqual(before["nodes"][-1]["label"],"Withheld")
        host.complete.side_effect=[
            dict(role="assistant",content="",tool_calls=[dict(id="one",function=dict(name="status",arguments="{}"))]),
            dict(role="assistant",content="Reviewed.",tool_calls=[])]
        self.target.request.return_value={"content":[{"type":"text","text":"Updated food capacity for 110."}],"isError":False}
        host.submit(host.id,"Please check the latest figures.").join(10)
        self.assertFalse(host.busy)
        self.assertNotIn("flow",host.snapshot())
        f=host.observer_snapshot()["flow"]
        self.assertEqual(before["nodes"],f["nodes"][:len(before["nodes"])])
        self.assertTrue(all(e["source"]<e["target"] for e in f["edges"]))
        self.assertIn("revised claim",[e["relation"] for e in f["edges"]])
        self.assertIn("91.67% coverage",[n["label"] for n in f["nodes"]])
        self.assertIn("Tool result",[n["kind"] for n in f["nodes"]])
        review=list(host.inspections.values())[-1]
        self.assertEqual(review["flowContext"]["turn"],2)
        self.assertIn("Shortfall of 10",str(review["flowContext"]))
        self.assertTrue(verify(review))
        self.assertNotIn("intellectus/flow",str(self.target.request.call_args))
        host.reset()
        self.assertEqual(host.observer_snapshot()["flow"]["nodes"],[])

    def test_unrelated_claim_does_not_inherit_capacity(self):
        from semantic_flow import Flow
        f=Flow()
        f.request("80 people inside the hall and 40 outside the hall. Enough food for 90.")
        f.request("Updated shelter capacity for 20.")
        self.assertFalse(any(n["kind"]=="Recalculation" for n in f.nodes))
