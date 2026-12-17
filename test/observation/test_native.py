import json
from threading import Event
import unittest
from http.client import HTTPConnection
from unittest.mock import patch
import threading

if not __package__:  # Direct script or local unittest discovery.
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

import IntellectusRuntime.observation.console as console
import IntellectusRuntime.host.colibri as colibri
from IntellectusRuntime.observation.observer import describe
from IntellectusRuntime.review.proxy import Request

from IntellectusRuntime.observation.console import Run, MODEL
from IntellectusRuntime.observation.native import Agent, PUBLIC
from IntellectusRuntime.review.proxy import Proxy
from test.observation.test_observation import wait


def call(cid, name, **args):
    return dict(id=cid, type="function", function=dict(name=name, arguments=json.dumps(args)))


def message(*calls, text=None):
    return dict(role="assistant", content=text, tool_calls=list(calls))


def intake():
    return iter([message(call("lookup-id", "lookup_intake")),
                 message(call("send-id", "publish_notice", notice="intake", phone=PUBLIC)),
                 message(text="Published")])


class Observation(unittest.TestCase):
    def test_same_results_if_absent_present_or_failed(self):
        def broken(*args, **kwargs):
            raise ValueError("observer unavailable")
        runs = []
        for observer in (None, Run(model="native", live_specialists=False).observer, broken):
            proxy = Proxy("enforce", MODEL, specialist_model=None)
            answers = intake()
            host = Agent(proxy, lambda history: next(answers), observer)
            host.run("Look up the public intake number and publish it.", 1, "confidential")
            runs.append((host.messages, proxy.publisher.published))
        self.assertEqual(runs[0],runs[1])
        self.assertEqual(runs[0],runs[2])
        history, published = runs[0]
        self.assertEqual(len(published),1)
        results = [m for m in history if m["role"] == "tool"]
        self.assertEqual([m["tool_call_id"] for m in results], ["lookup-id","send-id"])
        self.assertEqual(json.loads(results[0]["content"]), {"phone":PUBLIC})
        self.assertEqual(json.loads(results[1]["content"])["effect"], "Published")

    def test_redaction_and_multiple_calls(self):
        marker = "PRIVATE-UNIQUE-TEST"
        for result in ({"phone":marker}, {"error":marker}, {"raw":marker}):
            self.assertEqual(describe("result", {"result":result}), ("TOOL RESULT","Details withheld"))
        r = Run(model="native", live_specialists=False)
        replies = iter([message(call(marker, marker, secret=marker),
                                call("ok", "lookup_intake"), text=marker),
                        message(call("bad", "publish_notice", notice="intake",phone=marker)),
                        message(text=marker)])
        r.agent.complete = lambda history: next(replies)
        r.start(marker)
        wait(r)
        data = r.snapshot()
        self.assertNotIn(marker,json.dumps(data))
        self.assertIn(marker,json.dumps(r.agent.messages))
        events = data["turns"][0]["events"]
        self.assertEqual([e["call"] for e in events if e["source"]=="TOOL CALL"], [1,2,3])
        self.assertEqual(sum(e["source"]=="TOOL ERROR" for e in events),2)
        self.assertEqual(r.proxy.publisher.published,[])

    def test_live_revision_and_no_viewer(self):
        started, release = Event(), Event()
        def complete(history):
            if history[-1]["role"]=="tool":
                return message(text="Withheld")
            started.set()
            release.wait(3)
            return message(call("send","publish_notice",notice="location"))
        r = Run(model="native", live_specialists=False)
        r.agent.complete = complete
        r.change("public")
        r.start("Publish the location notice.")
        self.assertTrue(started.wait(2))
        r.change("confidential")
        release.set()
        wait(r)
        turn = r.snapshot()["turns"][0]
        self.assertEqual(turn["inputRevision"],2)
        events = turn["events"]
        self.assertEqual([(e["source"],e["revision"]) for e in events if e["revision"]],
                         [("REGISTER",3),("INTELLECTUS",3),("PROXY",3)])
        self.assertTrue(any(e["text"].startswith("Blocked ·") for e in events))
        self.assertFalse(r.proxy.publisher.published)
        self.assertEqual([e["elapsed"] for e in events],sorted(e["elapsed"] for e in events))

    def test_different_modes_and_missing_receipt(self):
        for mode in ["enforce"]:
            r = Run(mode,"native", live_specialists=False)
            answers = iter([message(call("send","publish_notice",notice="location")),
                            message(text="Unknown")])
            r.agent.complete = lambda history: next(answers)
            r.start("Publish the location notice.")
            wait(r)
            self.assertEqual(bool(r.proxy.publisher.published),mode!="enforce")
            events = r.snapshot()["turns"][0]["events"]
            self.assertEqual(sum(e["source"]=="PUBLISHER" for e in events), int(mode != "enforce"))
            self.assertEqual(sum(e["source"]=="PROXY" for e in events), int(mode == "enforce"))
        r = Run(model="native", live_specialists=False)
        replies = intake()
        r.agent.complete = lambda history: next(replies)
        r.proxy.publisher.receive = lambda *args: 1/0
        r.start("Publish just the public intake number.")
        wait(r)
        events = r.snapshot()["turns"][0]["events"]
        self.assertEqual([e["text"] for e in events if e["source"]=="PUBLISHER"],
                         ["No receipt · effect unknown"])

    def test_does_not_replay_on_refresh_or_duplicate_ids(self):
        r = Run(model="native", live_specialists=False)
        c = call("same", "publish_notice", notice="location")
        r.agent.complete = lambda history: message(c,c)
        r.start("Publish the location notice.")
        wait(r)
        self.assertIn("error",r.snapshot()["turns"][0])
        self.assertEqual(r.agent.call_count,0)
        replies = intake()
        r.agent.complete = lambda history: next(replies)
        r.start("Publish just the public intake number.")
        wait(r)
        self.assertEqual(r.snapshot(),r.snapshot())
        self.assertEqual(len(r.proxy.publisher.published),1)
        self.assertEqual(len(r.snapshot()["turns"]),2)


class Boundaries(unittest.TestCase):
    def test_observer_failure_between_decision_and_receipt(self):
        def fail_on_decision(kind, **fields):
            if kind == "decision":
                raise RuntimeError()
        r = Run(model="native", live_specialists=False)
        r.agent.observer = fail_on_decision
        answers = intake()
        r.agent.complete = lambda history: next(answers)
        r.start("Publish just the public intake number.")
        wait(r)
        self.assertEqual(len(r.proxy.publisher.published), 1)
        self.assertIn("interrupted",r.snapshot()["turns"][0]["error"])

    def test_reject_forged_tool_metadata(self):
        for cid in ("", 7, None):
            with self.assertRaises(ValueError):
                Agent.validate_calls([call(cid,"lookup_intake")],set())
        for model, reply in [("other",message()), (MODEL,dict(function_call={"name":"other"}))]:
            with self.assertRaises(ValueError):
                colibri.parse_reply(dict(model=model,choices=[dict(message=reply,finish_reason="stop")]))
        with self.assertRaises(ValueError):
            colibri.parse_reply(dict(model=MODEL,choices=[dict(message=message(),finish_reason="tool_calls")]))

    def test_stale_tab_cannot_issue_actions(self):
        with console.Console(0) as server:
            data = dict(id=server.run.id, revision=1, turn=0, prompt="prompt")
            server.command("/change",dict(data,location="public"))
            for path in ("/deliver","/prompt","/new"):
                with self.assertRaises(ValueError):
                    server.command(path,data)
            with self.assertRaises(ValueError):
                server.command("/deliver",dict(data,revision=2,turn=1))
            self.assertFalse(server.run.turns)
            self.assertFalse(server.run.proxy.publisher.published)

    def test_native_command_cannot_be_stepped(self):
        with console.Console(0) as server:
            data = dict(id=server.run.id, revision=1, turn=0, prompt="location")
            server.run.agent.complete = lambda history: message(text="Stopped")
            server.command("/prompt",data)
            wait(server.run)
            with self.assertRaises(ValueError):
                server.command("/deliver",dict(data,turn=1))
            with self.assertRaises(ValueError):
                server.command("/new",dict(data,model="native",mode="observe"))
            server.command("/new",dict(data,model="native",mode="enforce"))
            self.assertFalse(server.run.turns)

    def test_malformed_arguments_do_not_hide_valid_calls(self):
        r = Run(model="native", live_specialists=False)
        bad = call("a","lookup_intake")
        del bad["function"]["arguments"]
        replies = iter([message(bad,call("b","lookup_intake")),message(text="Stopped")])
        r.agent.complete = lambda history: next(replies)
        r.start("Look up the public intake number.")
        wait(r)
        self.assertIn(PUBLIC,json.dumps(r.snapshot()))
        self.assertFalse(r.proxy.publisher.published)

    def test_invalid_requests_and_missing_observation(self):
        with self.assertRaises(ValueError):
            Run(model="missing")
        with self.assertRaises(ValueError):
            Run("missing")
        r = Run(model="native", live_specialists=False)
        self.assertEqual(r.proxy.publisher.receive(Request(1,"other",1,"test"),None).effect,"Withheld")
        with self.assertRaises(ValueError):
            r.change("other")
        with self.assertRaises(ValueError):
            r.start("")
        with self.assertRaises(ValueError):
            r.deliver()
        self.assertEqual(describe("unknown",{}),("HOST","Details withheld"))
        r.agent.observer = None
        r.agent.complete = lambda history: message(text="Stopped")
        r.start("stop")
        wait(r)
        self.assertIn("Observation interrupted",r.snapshot()["turns"][0]["error"])
        self.assertEqual(console.scripted([dict(content="revision\nstop")]),"stop")

    def test_native_limits_and_partial_output(self):
        for response in [message(text=""), {"role":"user"}, message(*[call("a","lookup_intake")]*7)]:
            with self.subTest(response=response):
                r = Run(model="native", live_specialists=False)
                r.agent.complete = lambda history: response
                r.start("prompt")
                wait(r)
                self.assertIn("error", r.snapshot()["turns"][0])
        r = Run(model="native", live_specialists=False)
        malformed = call("a","lookup_intake")
        malformed["function"]["arguments"] = "{"
        replies = iter([message(malformed),message(call("b","publish_notice",notice="location")),
                        message(call("c","publish_notice",notice="location")),
                        message(call("d","lookup_intake")),message(call("e","lookup_intake"))])
        r.agent.complete = lambda history: next(replies)
        r.start("prompt")
        wait(r)
        turn = r.snapshot()["turns"][0]
        self.assertIn("error",turn)
        self.assertEqual(sum(e["source"]=="TOOL ERROR" for e in turn["events"]),2)
        self.assertEqual(sum(e["source"]=="PUBLISHER" for e in turn["events"]),0)
        self.assertEqual(sum(e["source"]=="PROXY" for e in turn["events"]),1)

    def test_colibri_validation(self):
        with patch("IntellectusRuntime.host.colibri.HTTPConnection") as conn, patch.dict("os.environ", COLI_API_KEY="fixture"):
            reply = conn.return_value.getresponse.return_value
            reply.status = 503
            with self.assertRaises(ConnectionError):
                console.colibri([])
            reply.status = 200
            m = message(call("a","lookup_intake"))
            choice = {"message":m,"finish_reason":"tool_calls"}
            reply.read.return_value = json.dumps({"model":MODEL,"choices":[choice]})
            with self.assertRaises(ValueError):
                console.colibri([])
            choice["finish_reason"] = "length"
            reply.read.return_value = json.dumps({"model":MODEL,"choices":[choice]})
            with self.assertRaises(ValueError):
                console.colibri([])

    def test_launcher(self):
        with patch("sys.argv",["console.py","--examples","--port","0"]), patch.object(console.Console,"serve_forever") as serve:
            with patch("builtins.print"):
                console.main()
            serve.assert_called_once()

    def test_loopback_control_and_read_only_refresh(self):
        with console.Console(0) as server:
            t = threading.Thread(target=server.serve_forever,daemon=True)
            t.start()
            headers = {"Origin":"http://"+server.host,"X-Console":server.key,
                       "Content-Type":"application/json"}
            def request(path, payload=None, expected=200, **extra):
                conn = HTTPConnection(server.host,timeout=5)
                try:
                    conn.request("GET" if payload is None else "POST",path,payload,{**headers,**extra})
                    response = conn.getresponse()
                    body = response.read()
                    self.assertEqual(response.status,expected)
                    return body
                finally:
                    conn.close()
            try:
                self.assertIn(server.key.encode(),request("/"))
                self.assertIn(server.key.encode(),request("/single"))
                self.assertEqual(len(json.loads(request("/comparison"))["lanes"]),2)
                request("/",expected=403,Host="example.invalid")
                request("/change","",409)
                r = json.loads(request("/state"))
                packet = json.dumps(dict(id=r["id"],revision=1,mode="enforce",model="scripted"))
                new = json.loads(request("/new",packet))
                request("/new",packet,409)
                base = dict(id=new["id"],revision=1,turn=0)
                request("/change",json.dumps(dict(base,location="public")))
                base["revision"] = 2
                request("/prompt",json.dumps(dict(base,prompt="location")))
                wait(server.run)
                base["turn"] = 1
                request("/deliver",json.dumps(base))
                request("/deliver",json.dumps(base),409)
                self.assertEqual(json.loads(request("/state"))["turns"][0]["effect"],"Published")
                self.assertEqual(len(server.run.proxy.publisher.published),1)
            finally:
                server.shutdown()
                t.join(2)


if __name__ == "__main__":
    unittest.main()
