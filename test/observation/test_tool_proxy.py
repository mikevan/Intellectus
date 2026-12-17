"""Native execution, adapter and direct host comparison tests. Offline fixtures."""
from copy import deepcopy
import json
import unittest
from unittest.mock import Mock, patch

if not __package__:  # Direct script or local unittest discovery.
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from IntellectusRuntime.host.colibri import MODEL, Colibri, decode, encode
from IntellectusRuntime.observation.console import Run
from IntellectusRuntime.mcp.mcp_bridge import attach
from IntellectusRuntime.host.model_api import Call, Tool, Turn
from IntellectusRuntime.host.model_session import ModelSession
from IntellectusRuntime.observation.native import PUBLIC
from IntellectusRuntime.review.proxy import Proxy
from test.observation.test_observation import wait
from IntellectusRuntime.review.tool_proxy import Blocked, Scope, ToolProxy, arguments

CLEAR = dict(operation="read", area="safety", health="clear", safety="clear")


def mapped(name, args, location):
    return Scope("test-host", name, CLEAR.copy())


def packet(delta, finish=None):
    return b"data: " + json.dumps(dict(model=MODEL, choices=[
        dict(index=0, delta=delta, finish_reason=finish)])).encode() + b"\n"


END = b"data: [DONE]\n"
CALL = packet({"tool_calls":[{"index":0,"type":"function","id":"abc",
                              "function":{"name":"lookup_intake","arguments":"{}"}}]})


class LocalModel:
    model_id = "local-test"

    def __init__(self, *answers):
        self.answers = iter(answers)
        self.inputs = []

    def stream(self, history, tools):
        self.inputs.append((history,tools))
        yield from next(self.answers)


class ProviderContract(unittest.TestCase):
    def test_provider_failure_after_visible_text_and_call(self):
        chunks = []
        stream = LocalModel(["Checking", Call("p","publish_notice",'{"notice":"location"}'), b"invalid"])
        r = Run(model="native",provider=stream)
        r.agent.complete.on_text = chunks.append
        r.change("public")
        r.start("Publish the location notice.")
        wait(r)
        self.assertEqual(chunks, ["Checking"])
        self.assertFalse(r.proxy.publisher.published)
        self.assertEqual(r.agent.call_count,0)

    def test_stale_approval_feedback_in_native_session(self):
        model = LocalModel([Call("p","publish_notice",'{"notice":"location"}')],["Withheld"])
        r = Run(model="native",provider=model)
        r.change("public")
        def change(kind, **fields):
            if kind == "decision":
                r.change("confidential")
        r.agent.observer = change
        r.start("Publish the location notice.")
        wait(r)
        feedback = json.loads(model.inputs[-1][0][-1].text)
        self.assertEqual(feedback["decision"],"stale")
        self.assertIn("fresh review",feedback["error"])
        self.assertFalse(r.proxy.publisher.published)

    def test_fresh_catalog_between_calls(self):
        m = LocalModel(["Stopped"], [Call("b","added","{}")],["Stopped"])
        r = Run(model="native",provider=m)
        r.start("first")
        wait(r)
        handler = Mock(return_value={"ok":True})
        r.agent.register({"function":{"name":"added","description":"New tool","parameters":{}}},
                         handler,lambda args,location:CLEAR)
        r.start("second")
        wait(r)
        self.assertEqual(len(m.inputs[1][1]),len(m.inputs[0][1])+1)
        handler.assert_called_once_with({})

    def test_colibri_round_trip_after_tool(self):
        seen = []
        history = [dict(role="assistant",tool_calls=[dict(id="x",type="function",
                   function=dict(name="hours",arguments="{}"))]),
                   dict(role="tool",tool_call_id="x",content="[]")]
        with patch("IntellectusRuntime.host.colibri.HTTPConnection") as conn, patch.dict("os.environ",COLI_API_KEY="fixture"):
            reply = conn.return_value.getresponse.return_value
            reply.status = 200
            reply.__iter__.return_value = [b":ping",packet({"content":"one"}),
                packet({"content":" two"},"stop"),b'data: {"model":"intellectus-qwen36","choices":[]}',END]
            session = ModelSession(Colibri(),lambda:[],seen.append)
            self.assertEqual(session(history)["content"],"one two")
            self.assertEqual(seen,["one"," two"])
            body = json.loads(conn.return_value.request.call_args.args[2])
            self.assertEqual(body["messages"][0]["tool_calls"],history[0]["tool_calls"])
            self.assertEqual(body["messages"][1],history[1])

    def test_no_effect_on_foreign_choice(self):
        bad = [packet({"function_call":{"name":"publish_notice"}}),
               packet({"tool_calls":[{"index":False}]}),
               b'data: {"model":"intellectus-qwen36","choices":[{"index":1}]}',
               b'data: {"error":"bad response"}']
        for frame in bad:
            with self.assertRaises(ValueError):
                list(decode([CALL,frame,END],MODEL))

    def test_empty_result_and_invalid_chunk(self):
        model = LocalModel([Call("a","hours","{}")],[None])
        r = Run(model="native",provider=model)
        r.agent.register({"function":{"name":"hours","description":"Public hours","parameters":{}}},
                         lambda args: [],lambda args,location:CLEAR)
        r.start("hours")
        wait(r)
        self.assertFalse(model.inputs[1][0][-1].failed)
        self.assertEqual(model.inputs[1][0][-1].text,"[]")
        self.assertIn("error",r.snapshot()["turns"][0])
        self.assertIn("Details withheld",json.dumps(r.snapshot()))

    def test_new_tool_and_provider(self):
        schema = {"type":"function","function":{"name":"hours","description":"Public hours",
                  "parameters":{"type":"object","properties":{"day":{"type":"string"}}}}}
        model = LocalModel([Call("c-1","hours",'{"day":"Mon"}')],["Open ", "today"],
                           [Call("c-2","hours",'{"day":"Tue"}')],["Stopped"])
        r = Run(model="native", provider=model)
        calls = []
        def hours(args):
            calls.append(args)
            return {"hours":"9–5"}
        r.agent.register(schema,hours,lambda args,location:CLEAR)
        with self.assertRaises(ValueError):
            r.agent.register(schema,hours,mapped)
        for prompt in ("Monday?", "Tuesday?"):
            r.start(prompt)
            wait(r)
        self.assertEqual(calls,[{"day":"Mon"},{"day":"Tue"}])
        self.assertEqual(r.snapshot()["provider"],"local-test")
        self.assertEqual(model.inputs[0][1][-1],Tool("hours","Public hours",schema["function"]["parameters"]))
        self.assertEqual(model.inputs[1][0][-1], Turn("tool",json.dumps({"hours":"9–5"}),call_id="c-1"))
        self.assertEqual(model.inputs[2][0][-2], Turn("assistant","Open today"))
        self.assertNotIn("9–5",json.dumps(r.snapshot()))
        self.assertNotIn("QWEN",json.dumps(r.snapshot()))

    def test_alternative_model_observes_refusal(self):
        m = LocalModel([Call("a","publish_notice",'{"notice":"location"}')],["Withheld"])
        r = Run(model="native",provider=m)
        r.start("Publish the location notice.")
        wait(r)
        result = m.inputs[-1][0][-1]
        self.assertTrue(result.failed)
        self.assertIn("safe alternative",result.text)
        self.assertEqual(result.call_id,"a")
        self.assertFalse(r.proxy.publisher.published)

    def test_partial_text_and_wrong_event(self):
        observed = []
        session = ModelSession(LocalModel(["A","B"],[42]),lambda:[],observed.append)
        self.assertEqual(session([])["content"],"AB")
        self.assertEqual(observed,["A","B"])
        with self.assertRaises(ValueError):
            session([])

    def test_fragment_order_and_history(self):
        chunks = [b": alive\n",b'data: {"model":"intellectus-qwen36","choices":[]}\n',
                  packet({"content":"Hi"}),CALL,
                  packet({"tool_calls":[{"index":1,"id":"b","function":{"name":"pub","arguments":"{"}}]}),
                  packet({"tool_calls":[{"index":1,"function":{"name":"lish","arguments":"}"}}]}),
                  packet({},"tool_calls"),END]
        text, first, second = list(decode(chunks,MODEL))
        self.assertEqual((text,first,second),("Hi",Call("abc","lookup_intake","{}"),Call("b","publish","{}")))
        self.assertEqual(encode(Turn("assistant",text,(first,second)))["tool_calls"][1]["id"],"b")
        self.assertEqual(encode(Turn("tool","done",call_id="b"))["tool_call_id"],"b")

    def test_stream_adapter(self):
        with patch("IntellectusRuntime.host.colibri.HTTPConnection") as conn, patch.dict("os.environ",COLI_API_KEY="test-only"):
            response = conn.return_value.getresponse.return_value
            response.status = 200
            response.__iter__.return_value = [CALL,packet({},"tool_calls"),END]
            model = Colibri()
            tools = [Tool("lookup_intake","Lookup",{"type":"object"})]
            self.assertEqual(list(model.stream([Turn("user","lookup")],tools)),[Call("abc","lookup_intake","{}")])
            payload = json.loads(conn.return_value.request.call_args.args[2])
            self.assertTrue(payload["stream"])
            self.assertEqual(payload["tools"][0]["function"]["parameters"],tools[0].schema)
            conn.return_value.close.assert_called_once()
            response.status = 503
            with self.assertRaises(ConnectionError):
                list(model.stream([],[]))

    def test_incomplete_stream_never_dispatches(self):
        failures = [
            [CALL], [CALL,END], [packet({},"length"),END], [packet({},"tool_calls"),END],
            [packet({"tool_calls":[{"index":-1}]})], [packet({"role":"user"})],
            [packet({},"stop"),packet({"content":"more"})], [b"data: {}"],
            [b'data: {"model":"intellectus-qwen36","choices":[{},{}]}'],[b"x"*4194305]]
        for frames in failures:
            with self.subTest(length=len(frames)),self.assertRaises((ConnectionError,ValueError)):
                list(decode(frames,MODEL))
        class Interrupted:
            model_id = "local"
            def stream(self, history, tools):
                yield Call("a","publish_notice",'{"notice":"location"}')
                raise ConnectionError()
        r = Run(model="native",provider=Interrupted())
        r.change("public")
        r.start("Publish the location notice.")
        wait(r)
        self.assertEqual(r.agent.call_count,0)
        self.assertIn("error",r.snapshot()["turns"][0])

    def test_no_wrong_lookup(self):
        m = LocalModel([Call("a","lookup_intake","{}")],["Stopped"])
        r = Run(model="native",provider=m)
        r.proxy.council.review = Mock(side_effect=RuntimeError("Council down"))
        r.start("Look up the public intake number.")
        wait(r)
        result = m.inputs[-1][0][-1]
        self.assertTrue(result.failed)
        self.assertNotIn(PUBLIC,result.text)


class Dispatch(unittest.TestCase):
    def test_missing_tool_name_never_reaches_original(self):
        host = Mock()
        original = host.call_tool
        attach(host,Proxy("enforce","test", specialist_model=None),mapped)
        host.call_tool("a",None)
        original.assert_not_called()
        host.error.assert_called_once_with("a",-32602,"tools/call needs a tool name")

    def test_mcp_unsupported_name_type(self):
        host = Mock()
        original = host.call_tool
        attach(host,Proxy("enforce","test", specialist_model=None),mapped)
        host.call_tool(2,dict(name=123))
        host.error.assert_called_once()
        original.assert_not_called()

    def test_binding_at_publisher(self):
        policy = Proxy("enforce","test", specialist_model=None)
        captured = []
        def receive(req, token, verdict):
            captured.append(req)
            return policy.publisher.receive(req,token)
        def scope(name, args, state):
            return Scope("outbox","intake",CLEAR)
        gateway = ToolProxy(policy,scope,destinations={"outbox":receive})
        receipt = gateway.invoke(3,"abc","send",dict(b=2,a=1),None)
        self.assertEqual(receipt.effect,"Published")
        self.assertEqual(captured[0].arguments,'{"a":1,"b":2}')
        self.assertEqual((captured[0].tool,captured[0].call_id),("send","abc"))

    def setUp(self):
        self.policy = Proxy("enforce","host", specialist_model=None)
        self.gateway = ToolProxy(self.policy,mapped)

    def test_error_and_result_parity(self):
        args = {"b":[1,False,None],"a":"café"}
        for value in (None,False,{"native":[3]},["text"]):
            handler = Mock(return_value=value)
            self.assertIs(self.gateway.invoke(7,"id","host_tool",args,handler),value)
            handler.assert_called_once_with(args)
        failure = RuntimeError("native failure")
        with self.assertRaises(RuntimeError) as caught:
            self.gateway.invoke(8,"id","host_tool",args,Mock(side_effect=failure))
        self.assertIs(caught.exception,failure)

    def test_argument_binding(self):
        args = {"text":"original"}
        def mutate(*a,**kw):
            args["text"] = "changed"
        gateway = ToolProxy(self.policy, mapped, mutate)
        self.assertEqual(gateway.invoke(1,"a","test",args,dict),{"text":"original"})
        self.assertIsNone(arguments('{"nested":{"a":1,"a":2}}'))
        self.assertIsNone(arguments('{"n":NaN}'))

    def test_state_and_expiry(self):
        for expired in [True,False]:
            now = [0]
            policy = Proxy("enforce","host",clock=lambda:now[0], specialist_model=None)
            def change(*a,**kw):
                if expired:
                    now[0] = 61
                else:
                    policy.change("unverified")
            forward = Mock()
            self.assertEqual(ToolProxy(policy,mapped,change).invoke(1,"a","test",{},forward),Blocked("stale"))
            forward.assert_not_called()
            self.assertFalse(policy.gate.pending)

    def test_missing_mapping_or_broken_reviewer(self):
        for resolver in (lambda *args: None,lambda *args: 1/0):
            handler = Mock()
            result = ToolProxy(self.policy,resolver).invoke(1,"a","new",{},handler)
            self.assertEqual(result,Blocked("hold"))
            self.assertIn("hold", result.feedback)
            handler.assert_not_called()

    def test_stream(self):
        events = [b'a',b'b',b'c']
        stream = self.gateway.stream(1,"x","read",{},lambda _:iter(events))
        self.assertEqual(list(stream),events)
        self.gateway.resolve = lambda *args: Scope("test-host", "read", dict(CLEAR, safety="harm"))
        self.assertEqual(list(self.gateway.stream(2,"y","read",{},lambda _:iter(events))),[Blocked("decline")])

    def test_stream_revocation(self):
        closed = []
        def source(args):
            try:
                yield "one"
                self.fail("resumed stale stream")
            finally:
                closed.append(True)
        stream = self.gateway.stream(1,"x","read",{},source)
        self.assertEqual(next(stream),"one")
        self.policy.change("public")
        self.assertEqual(list(stream),[Blocked("stale")])
        self.assertEqual(closed,[True])

    def test_observer_outage(self):
        gateway = ToolProxy(self.policy,mapped,Mock(side_effect=RuntimeError()))
        self.assertEqual(gateway.invoke(1,1,"test",{},lambda args:5),5)
        self.assertIsNone(gateway.notify)

    def test_mcp_identity_and_progress(self):
        host = Mock()
        params = dict(name="new",arguments={"value":[2,3]},_meta={"progressToken":"p"})
        saved = deepcopy(params)
        result = object()
        original = host.call_tool
        original.return_value = result
        evidence = CLEAR.copy()
        attach(host, self.policy, lambda name, args, location: Scope("test-host", name, evidence))
        self.assertIs(host.call_tool(7,params),result)
        original.assert_called_once_with(7,saved)
        self.assertEqual(params,saved)
        host.call_tool("call",dict(name="new"))
        original.assert_called_with("call",dict(name="new"))
        host.call_tool(8,{})
        host.error.assert_called_once()
        evidence["safety"] = "unknown"
        host.call_tool(9,params)
        self.assertEqual(original.call_count,2)
        self.assertTrue(host.result.call_args.args[1]["isError"])


if __name__ == "__main__":
    unittest.main()
