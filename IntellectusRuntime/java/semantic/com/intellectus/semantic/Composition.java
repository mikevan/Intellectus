package com.intellectus.semantic;

import com.google.gson.*;
import com.intellectus.api.SemanticService;
import java.util.*;
import static com.intellectus.semantic.Json.*;
import static com.intellectus.semantic.Temporal.time;

final class Composition {
    private Composition() {}

    private record Link(String producer,String consumer) {}

    private static Map<String,JsonObject> bind(Temporal model,JsonObject declarations,JsonObject modules) {
        check(!modules.isEmpty() && modules.keySet().equals(declarations.keySet()),"modules");
        var calls = new HashMap<String,JsonObject>();
        for (String module:modules.keySet()) {
            var entries = modules.getAsJsonArray(module);
            var specs = declarations.getAsJsonObject(module);
            check(!module.isBlank() && !module.contains("/") && !entries.isEmpty(),"module");
            for (var item:entries) {
                var call = item.getAsJsonObject();
                fields(call,"id start end exception");
                String id=str(call,"id"), key=module+"/"+id;
                check(!id.contains("/") && !calls.containsKey(key),"identity");
                check(specs.has(id),"undeclared call");
                var spec=specs.getAsJsonObject(id);
                fields(spec,"party operation");
                var op=model.ops.getAsJsonObject(str(spec,"operation"));
                check(op!=null && op.getAsJsonArray("parties").contains(spec.get("party")),"binding");
                Temporal.interval(call);
                var event=call.deepCopy();
                event.addProperty("id",key);
                event.add("party",spec.get("party"));
                event.add("operation",spec.get("operation"));
                event.add("before",op.get("pre"));
                event.add("evidence",op.get("evidence"));
                event.addProperty("outcome",event.get("exception").isJsonNull() ? "return" : "throw");
                event.add("after",Temporal.post(op,event));
                calls.put(key,event);
            }
            check(entries.size()==specs.size(),"missing call");
        }
        return calls;
    }

    static JsonObject compose(JsonObject input, SemanticService validator) throws Exception {
        fields(input,"schema contract modules packet");
        var packet=input.getAsJsonObject("packet");
        var model=new Temporal(input.getAsJsonObject("schema"),packet);
        var contract=input.getAsJsonObject("contract");
        fields(contract,"schema modules links goals");
        check(digest(model.schema).equals(str(contract,"schema")),"schema");
        var goals=contract.getAsJsonObject("goals");
        check(goals.keySet().equals(model.initial.keySet()) &&
                goals.entrySet().stream().allMatch(e -> text(e.getValue())),"goals");
        var modules=input.getAsJsonObject("modules");
        var calls=bind(model,contract.getAsJsonObject("modules"),modules);
        var links=contract.getAsJsonArray("links");
        var edges=new HashSet<Link>();
        for (var element:links) {
            var link=element.getAsJsonObject();
            fields(link,"producer consumer state outcome");
            var edge=new Link(str(link,"producer"),str(link,"consumer"));
            var a=calls.get(edge.producer());
            var b=calls.get(edge.consumer());
            check(a!=null && b!=null && a!=b,"dependency");
            check(edges.add(edge),"duplicate link");
            check(time(a,"end")<=time(b,"start"),"dependency order");
            check(a.get("outcome").equals(link.get("outcome")),"dependency outcome");
            check(a.get("after").equals(link.get("state")),"dependency state");
        }
        var events=new ArrayList<>(calls.values());
        events.sort(Comparator.comparingInt((JsonObject e)->time(e,"start")).thenComparing(e->str(e,"id")));
        var last=new HashMap<String,String>();
        var state=model.initial.deepCopy();
        var commits=new HashMap<String,TreeMap<Integer,String>>();
        for (var e:events) {
            String party=str(e,"party"),id=str(e,"id");
            String prior=last.put(party,id);
            check(prior==null || edges.contains(new Link(prior,id)),"missing handoff");
            commits.computeIfAbsent(party,k->new TreeMap<>()).put(time(e,"end"),id);
            state.add(party,e.get("after"));
        }
        var trace=obj("schema",contract.get("schema"),"events",events,"final",state);
        var request=obj("schema",model.schema,"packet",packet,"trace",trace);
        if (!state.equals(parse(validator.invoke(GSON.toJson(request)))))
            throw new IllegalStateException("Temporal state mismatch");
        for (var edge:edges) {
            var a=calls.get(edge.producer());
            var b=calls.get(edge.consumer());
            var current=commits.get(str(a,"party")).floorEntry(time(b,"start"));
            check(edge.producer().equals(current.getValue()),"stale dependency");
        }
        var unmet=new JsonObject();
        for (var goal:goals.entrySet())
            if (!state.get(goal.getKey()).equals(goal.getValue())) unmet.add(goal.getKey(),goal.getValue());
        var inputs=new JsonObject();
        modules.entrySet().forEach(e->inputs.addProperty(e.getKey(),digest(e.getValue())));
        return obj("trace",trace,"unmet",unmet,"links",links,"contract",digest(contract),
                   "inputs",inputs,"trace_digest",digest(trace));
    }
}
