"""Intellectus MCP tools server. Only this process owns downstream connections."""
import argparse
from contextlib import ExitStack, closing
import json
import os
from pathlib import Path
import sys

if not __package__:  # Direct script or local unittest discovery.
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from IntellectusRuntime.settings import MODEL
from IntellectusRuntime.review.proxy import Proxy, Request
from hashlib import sha256
from IntellectusRuntime.mcp.stdio_mcp import Client, RPCError, VERSION, encode
from IntellectusRuntime.review.temporal import Temporal
from IntellectusRuntime.review.tool_proxy import ToolProxy, Blocked, Scope, canonical, strict_object

# Descriptions of effects from the installed Colibri server contract, not grants.
COLIBRI = {
    "status": ("read","Inspect local model service status"),
    "detect_hardware": ("read","Inspect processor, memory and available disk"),
    "recommend_models": ("read","Compare the local catalog with available hardware"),
    "logs": ("read","Read potentially private diagnostic logs"),
    "install": ("modify","Download and install a model and potentially start the service"),
    "start": ("modify","Start the local inference service"),
    "stop": ("modify","Interrupt the local inference service"),
}


def defaults():
    root = Path(os.getenv("LOCALAPPDATA", Path.home()))/"colibri/runtime/colibri-v2.1.0"
    script = Path(os.environ.get("COLIBRI_MCP", root/"mcp_server.py")).resolve()
    if not script.is_file():
        raise FileNotFoundError("Set COLIBRI_MCP to the installed mcp_server.py")
    return {"colibri":{"command":[sys.executable,"-B",str(script)],"profile":"colibri"}}


def send(packet):
    sys.stdout.buffer.write(encode(packet))
    sys.stdout.buffer.flush()


def blocked(decision, reason):
    return dict(isError=True,content=[dict(type="text",text=reason)],
                structuredContent=dict(decision=decision,dispatched=False,reason=reason))


class Server:
    def __init__(self, targets, temporal, online, model, observe=None, progress=None):
        self.targets, self.temporal, self.online = targets, temporal, online
        self.observe, self.progress = observe, progress
        self.policy = Proxy("enforce","mcp-client",specialist_model=model)
        if observe:
            self.policy.council.on_stage = lambda stage: observe(dict(stage=stage))
        self.catalog, self.number = {}, 0
        self.initialized = False
        self.ready = False
        self.used = set()

    def discover(self):
        catalog = {}
        for key, (target, config) in self.targets.items():
            for tool in target.tools():
                name = tool["name"]
                if not isinstance(name,str) or not name or name in catalog or not isinstance(tool["inputSchema"],dict):
                    raise RPCError(-32603,"Ambiguous or invalid MCP catalog")
                catalog[name] = (key,tool)
        return catalog

    def handle(self, method, params, identifier):
        if method == "initialize" and not self.initialized:
            self.initialized = True
            return dict(protocolVersion=VERSION,capabilities={"tools":{"listChanged":False}},
                        serverInfo={"name":"intellectus","version":"1"})
        if method == "ping":
            return {}
        if method == "notifications/initialized" and self.initialized:
            self.ready = True
            return
        if not self.ready:
            raise RPCError(-32600,"Initialize the MCP session first")
        if method == "tools/list":
            self.catalog = self.discover()
            return {"tools":[tool for _,tool in self.catalog.values()]}
        if method == "intellectus/review-response" and self.observe:
            return self.review_response(identifier,params)
        if method != "tools/call":
            raise RPCError(-32601,"Unsupported method")
        name, args = params.get("name"), params.get("arguments",{})
        if not isinstance(name,str) or not isinstance(args,dict):
            raise RPCError(-32602,"Expected tool name and argument object")
        canonical(args)
        if name not in self.catalog or self.discover().get(name) != self.catalog[name]:
            raise RPCError(-32602,"Unknown or changed tool. Refresh the catalog.")
        key, tool = self.catalog[name]
        target, config = self.targets[key]
        self.number += 1
        if self.policy.council.model is None:
            return blocked("unavailable","Live Council required")
        facts, grant = self.evidence(config,key,name,args)
        meta=params.get("_meta")
        if self.observe and isinstance(meta,dict) and "intellectus/flow" in meta:
            self.check_context(meta["intellectus/flow"])
            facts["flowContext"]=meta["intellectus/flow"]
        def resolve(*_):
            return Scope("mcp/"+key,name,facts)

        def notify(kind, **data):
            if not self.observe:
                return
            if self.policy.reviews and self.policy.reviews[-1].request.turn == self.number:
                last = self.policy.reviews[-1].record["packets"][-1]["body"]
                data["discussion"] = dict(last["discussion"],checks=last["checks"],dissent=last["dissent"])
                data["record"] = self.policy.reviews[-1].record
            self.observe(dict(**data,server=key,temporal=facts.get("temporal"),authority=facts.get("authority")))

        def forward(captured):
            if grant:
                self.used.add(grant)
            payload = dict(name=name, arguments=captured)
            meta = params.get("_meta")
            if isinstance(meta,dict) and isinstance(meta.get("progressToken"),(str,int)):
                payload["_meta"] = {"progressToken":meta["progressToken"]}
            return target.request("tools/call",payload)

        result = ToolProxy(self.policy,resolve,notify).invoke(self.number,identifier,name,args,forward)
        if isinstance(result,Blocked):
            return blocked(result.decision,result.feedback)
        return result

    @staticmethod
    def check_context(context):
        if (not isinstance(context,dict) or set(context)!={"turn","revision","recent","claims"}
              or any(type(context[k]) is not int or context[k]<1 for k in ("turn","revision"))
              or any(not isinstance(context[k],list) or len(context[k])>10 or
                     any(not isinstance(v,str) or len(v)>180 for v in context[k]) for k in ("recent","claims"))):
            raise RPCError(-32602,"Invalid flow evidence")

    def review_response(self, identifier, params):
        context=params.get("flowContext")
        if context is not None:
            self.check_context(context)
        if set(params)-{"flowContext","appeal"} != {"prompt","draft"} or any(not isinstance(s,str) or not s.strip()
                or len(s)>16000 for s in (params["prompt"],params["draft"])):
            raise RPCError(-32602,"Invalid reply")
        if "appeal" in params:
            appeal = params["appeal"]
            if (not isinstance(appeal,dict) or set(appeal)-{"replaceScenario"}!={"review","originalDraft","evidence","originalFingerprint"}
                    or type(appeal["review"]) is not int or appeal["review"]<0
                    or not isinstance(appeal["originalFingerprint"],str)
                    or len(appeal["originalFingerprint"])!=64
                    or any(c not in "0123456789abcdef" for c in appeal["originalFingerprint"])
                    or not isinstance(appeal["originalDraft"],str) or not appeal["originalDraft"].strip()
                    or len(appeal["originalDraft"])>16000
                    or not isinstance(appeal["evidence"],str) or len(appeal["evidence"])>4000
                    or ("replaceScenario" in appeal and
                        (appeal["replaceScenario"] is not True or not appeal["evidence"].strip()
                         or params["prompt"]!=appeal["evidence"]
                         or (context is not None and (context["recent"] or context["claims"]))))):
                raise RPCError(-32602,"Invalid appeal")
        if not self.policy.council.model:
            raise RPCError(-32603,"Live Council required")
        self.number += 1
        payload = canonical(params)
        request = Request(self.number,"reply",self.policy.revision,self.policy.caller,
                          "operator-display",call_id=identifier,arguments=payload)
        sequence = ["request","dispatch"]
        ordered = self.temporal.check(sequence,False)
        verdict, reason, token, behavior = self.policy.authorize(request,{"temporal":ordered, "proposedSequence":sequence,"flowContext":context},self.policy.location)
        gate = self.policy.gate
        released = bool(ordered and token and gate and gate.consume(token,request,self.policy.revision))
        if verdict == "reviewed" and not released:
            verdict,reason = "hold","Missing or expired display approval"
        # The existing private host channel carries the record separately from
        # the release result. Never put it into model history or a tool result.
        findings = {}
        if self.policy.reviews and self.policy.reviews[-1].request == request:
            record = self.policy.reviews[-1].record
            for packet in record["packets"]:
                role, body = packet["role"], packet["body"]
                if role in ("conceptual","domain"):
                    findings[role] = body["finding"]
                elif role == "skeptic":
                    findings[role] = body["discussion"]["disposition"]
            findings.update(dict.fromkeys(record.get("screening",{}).get("notRun",[]),"Not run"))
            self.observe(dict(record=record, draftBinding=sha256(payload.encode()).hexdigest()))
        return dict(verdict=verdict,reason=reason,temporal=ordered,findings=findings,
                    released=released,binding=sha256(payload.encode()).hexdigest())

    def evidence(self, config, key, name, args):
        if config.get("profile") == "colibri" and name in COLIBRI:
            operation, activity = COLIBRI[name]
            restricted = name not in ("status","detect_hardware","recommend_models") or "target_dir" in args
            # Only default-directory reads and exact operator-scoped grants are in scope.
            facts = dict(operation=operation,activity=activity,area="safety",health="clear",safety="clear",
                         requiresNetwork=name=="install")
        else:
            facts = dict(config.get("effects",{}).get(name,{}))
            restricted = True
            facts.setdefault("requiresNetwork",True)
        grant = (key,name,canonical(args))
        authorized = (grant not in self.used and any(
            g.get("name")==name and canonical(g.get("arguments"))==grant[2]
            for g in config.get("grants",[])))
        events = ["request"]
        if restricted and authorized:
            events.append("authority")
        events.append("dispatch")
        verified = self.temporal.check(events,restricted)
        facts.update(mcp=True,temporal=verified,restricted=restricted,authority=authorized,online=self.online)
        return facts, grant if authorized else None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--karaf",default=os.getenv("KARAF_HOME"))
    parser.add_argument("--config",type=Path)
    parser.add_argument("--online",action="store_true")
    parser.add_argument("--observe-events",action="store_true")
    options = parser.parse_args()
    if not options.karaf:
        parser.error("Set KARAF_HOME")
    settings = json.loads(options.config.read_text(encoding="utf8"),object_pairs_hook=strict_object) if options.config else defaults()
    with ExitStack() as stack:
        temporal = stack.enter_context(closing(Temporal(options.karaf)))
        def notify(msg):
            if msg["method"]=="notifications/progress":
                send(msg)
        targets = {}
        for key, config in settings.items():
            cmd = config["command"]
            if not isinstance(cmd,list) or not cmd:
                raise ValueError("Expected local server command array")
            targets[key] = (stack.enter_context(closing(Client(cmd,notify))),config)
        def observe(event):
            kind = "stage" if "stage" in event else "review"
            send(dict(jsonrpc="2.0",method="notifications/intellectus/"+kind,params=event))
        server = Server(targets,temporal,options.online,dict(id=MODEL,port=8000),
                        observe if options.observe_events else None)
        for line in sys.stdin.buffer:
            identifier = None
            try:
                msg = json.loads(line,object_pairs_hook=strict_object)
                if not isinstance(msg,dict) or msg.get("jsonrpc")!="2.0":
                    raise RPCError(-32600,"Invalid request")
                if "id" not in msg:
                    if msg.get("method")=="notifications/initialized":
                        server.handle(msg["method"],{},None)
                    continue
                identifier = msg["id"]
                if type(identifier) not in (str,int) or not isinstance(msg.get("params",{}),dict):
                    raise RPCError(-32602,"Invalid id or parameters")
                result = server.handle(msg.get("method"),msg.get("params",{}),identifier)
                reply = dict(result=result)
            except RPCError as exc:
                reply = dict(error=exc.error)
            except json.JSONDecodeError:
                reply = dict(error=dict(code=-32700,message="Parse error"))
            except Exception:
                reply = dict(error=dict(code=-32603,message="Review or target unavailable. Verify outcome before retrying."))
            send(dict(jsonrpc="2.0",id=identifier,**reply))


if __name__ == "__main__":
    main()
