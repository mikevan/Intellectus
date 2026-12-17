package com.intellectus.semantic;

import com.google.gson.*;
import java.util.*;
import static com.intellectus.semantic.Json.*;

final class Temporal {
    final JsonObject schema, initial, ops;
    private final Map<String,Integer> capacity = new HashMap<>();

    Temporal(JsonObject schema, JsonObject packet) {
        this.schema = schema;
        fields(schema,"version case unit packet source initial resources operations");
        check(str(schema,"version").equals("temporal/1"),"version");
        check(str(schema,"packet").equals(digest(packet)) && schema.get("case").equals(packet.get("case"))
                && schema.get("unit").equals(packet.get("unit")), "packet");
        check(str(schema,"source").equals("DECLARED"),"source");
        initial = schema.getAsJsonObject("initial");
        var parties = new HashSet<String>();
        packet.getAsJsonArray("scope").forEach(x -> parties.add(x.getAsString()));
        check(!parties.isEmpty() && initial.keySet().equals(parties) &&
                initial.entrySet().stream().allMatch(e -> text(e.getValue())), "scope");
        for (var entry : schema.getAsJsonObject("resources").entrySet()) {
            int units = number(entry.getValue(),"capacity");
            check(!entry.getKey().isBlank() && units > 0,"capacity");
            capacity.put(entry.getKey(),units);
        }
        check(!capacity.isEmpty(),"capacity");
        ops = schema.getAsJsonObject("operations");
        check(!ops.isEmpty(),"operations");
        for (var e : ops.entrySet()) {
            JsonObject op = e.getValue().getAsJsonObject();
            fields(op,"parties pre uses return throw evidence");
            check(!op.getAsJsonArray("parties").isEmpty(),"scope");
            for (var party : op.getAsJsonArray("parties"))
                check(text(party) && parties.contains(party.getAsString()),"scope");
            check(!e.getKey().isBlank() && text(op.get("pre")) && !op.getAsJsonObject("uses").isEmpty(),"operation");
            for (var demand : op.getAsJsonObject("uses").entrySet()) {
                int units = number(demand.getValue(),"demand");
                check(units>0 && units<=capacity.getOrDefault(demand.getKey(),0),"demand");
            }
            check(packet.getAsJsonObject("evidence").has(str(op,"evidence")),"provenance");
            for (var error : op.getAsJsonObject("throw").entrySet())
                check(!error.getKey().isBlank() && text(error.getValue()),"exception");
            int previous = -1;
            for (var item : op.getAsJsonArray("return")) {
                var branch = item.getAsJsonObject();
                fields(branch,"through post");
                int bound = number(branch.get("through"),"branches");
                check(previous < bound && text(branch.get("post")),"branches");
                previous = bound;
            }
            check(previous == 1440,"branches");
        }
    }

    static int time(JsonObject event,String field) { return number(event.get(field),"interval"); }

    static void interval(JsonObject event) {
        int start=time(event,"start"), end=time(event,"end");
        check(0<=start && start<end && end<=1440,"interval");
    }

    static JsonElement post(JsonObject op, JsonObject event) {
        var error = event.get("exception");
        if (str(event,"outcome").equals("return")) {
            check(error.isJsonNull(),"exception");
            for (var b : op.getAsJsonArray("return")) {
                var branch = b.getAsJsonObject();
                if (time(event,"end")<=branch.get("through").getAsInt()) return branch.get("post");
            }
        }
        check(str(event,"outcome").equals("throw") && text(error)
                && op.getAsJsonObject("throw").has(error.getAsString()),"exception");
        return op.getAsJsonObject("throw").get(error.getAsString());
    }

    private record Endpoint(int time, boolean opening, String id, JsonObject event) {}

    JsonObject replay(JsonObject trace) {
        fields(trace,"schema events final");
        check(str(trace,"schema").equals(digest(schema)),"schema");
        var timeline = new ArrayList<Endpoint>();
        var ids = new HashSet<String>();
        for (var element : trace.getAsJsonArray("events")) {
            var event = element.getAsJsonObject();
            fields(event,"id party operation start end before after outcome exception evidence");
            String id = str(event,"id"), action = str(event,"operation");
            check(ids.add(id) && initial.has(str(event,"party")) && ops.has(action),"identity");
            var op = ops.getAsJsonObject(action);
            check(op.getAsJsonArray("parties").contains(event.get("party")),"scope");
            check(op.get("evidence").equals(event.get("evidence")),"provenance");
            interval(event);
            timeline.add(new Endpoint(time(event,"start"),true,id,event));
            timeline.add(new Endpoint(time(event,"end"),false,id,event));
        }
        check(!timeline.isEmpty(),"events");
        timeline.sort(Comparator.comparingInt(Endpoint::time).thenComparing(Endpoint::opening)
                .thenComparing(Endpoint::id));
        var state=initial.deepCopy();
        var free=new HashMap<>(capacity);
        var active=new HashSet<String>();
        for (var endpoint : timeline) {
            var event=endpoint.event();
            String party=str(event,"party");
            var op=ops.getAsJsonObject(str(event,"operation"));
            if (endpoint.opening()) {
                check(active.add(party),"concurrent write");
                check(state.get(party).equals(op.get("pre")) && op.get("pre").equals(event.get("before")),"precondition");
            } else {
                check(post(op,event).equals(event.get("after")),"postcondition");
                state.add(party,event.get("after"));
                active.remove(party);
            }
            for (var demand : op.getAsJsonObject("uses").entrySet()) {
                int delta = demand.getValue().getAsInt() * (endpoint.opening() ? -1 : 1);
                check(free.merge(demand.getKey(),delta,Integer::sum)>=0,"over capacity");
            }
        }
        check(state.equals(trace.get("final")),"final state");
        return state;
    }
}
