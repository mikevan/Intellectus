package com.intellectus.semantic;

import com.google.gson.*;
import java.util.*;
import static com.intellectus.semantic.Json.*;

/** uncertainty/1 public library profile. A null dimension explicitly requests its full domain. */
final class Exploration {
    private static final String BACKUP="backup:enables:release";
    private static final String CURRENT="dispatch:consumes:remaining";
    private static final String OTHER="release:consumes:remaining";
    private static final List<String> OUTPUTS=List.of("release","dispatch","notice","remaining","pickup");
    private static final int LIMIT=10_000;
    private final JsonObject packet, model, evidence, input, records;
    private final Map<String,JsonObject> edges=new HashMap<>();
    private final JsonObject changes=new JsonObject(), unresolved=new JsonObject();
    private final Map<String,List<JsonElement>> domains=new LinkedHashMap<>();
    private int combinations=1;

    Exploration(JsonObject request) {
        packet=request.getAsJsonObject("packet");
        model=request.getAsJsonObject("model");
        evidence=request.getAsJsonObject("evidence");
        input=request.getAsJsonObject("case");
        fields(evidence,"version basis sources edges missing alternatives ranges");
        fields(input,"hold authorized wait remaining set");
        check(str(evidence,"version").equals("uncertainty/1") &&
              str(evidence,"basis").equals("causal/1"),"version");
        check(evidence.get("sources").equals(packet.get("evidence")),"source text");
        records=evidence.getAsJsonObject("edges");
        validateEdges();
        gaps();
        configure();
    }

    private void validateEdges() {
        for (var item : model.getAsJsonArray("edges")) {
            var edge=item.getAsJsonObject();
            edges.put(Causal.key(edge),edge);
        }
        check(edges.containsKey(CURRENT) && edges.containsKey(BACKUP) && !edges.containsKey(OTHER),"basis");
        var alternative=edges.get(CURRENT).deepCopy();
        alternative.addProperty("source","release");
        edges.put(OTHER,alternative);
        check(edges.keySet().equals(records.keySet()),"edge inventory");
        for (String key : edges.keySet()) {
            var record=records.getAsJsonObject(key);
            fields(record,"source status when claim");
            check(record.get("source").equals(edges.get(key).get("evidence")),"wrong source");
            check(str(record,"status").equals(key.equals(OTHER) ? "alternative":"assumed"),"unsupported evidence status");
            str(record,"claim");
            var condition=switch(key) {
                case BACKUP -> obj("authorized",true);
                case CURRENT -> obj("hold","dispatch");
                case OTHER -> obj("hold","release");
                default -> new JsonObject();
            };
            check(condition.equals(record.get("when")),"condition");
        }
    }

    private void gaps() {
        var missing=evidence.getAsJsonObject("missing");
        fields(missing,"hold authorized");
        for (String name : missing.keySet()) {
            var item=missing.getAsJsonObject(name);
            fields(item,"edge question");
            check(str(item,"edge").equals(name.equals("hold") ? CURRENT:BACKUP),"gap link");
            str(item,"question");
            if (input.get(name).isJsonNull()) unresolved.add(name,item);
        }
    }

    private void configure() {
        var models=evidence.getAsJsonArray("alternatives");
        var dispatch=new JsonPrimitive("dispatch");
        var release=new JsonPrimitive("release");
        check(models.size()==2 && models.contains(dispatch) && models.contains(release),"models");
        select("hold",models.asList());
        select("authorized",List.of(new JsonPrimitive(false),new JsonPrimitive(true)));
        fields(evidence.getAsJsonObject("ranges"),"wait remaining");
        range("wait","van",0);
        range("remaining","booking",1);
        var overrides=input.getAsJsonObject("set");
        check(Set.of("dispatch","van","backup","booked","closed").containsAll(overrides.keySet()),"intervention");
        overrides.entrySet().forEach(e -> changes.add(e.getKey(),obj("unit","boolean","value",e.getValue())));
    }

    private void select(String key, List<JsonElement> options) {
        var requested=input.get(key);
        if (!requested.isJsonNull()) {
            check(options.contains(requested),"invalid "+key);
            options=List.of(requested);
        }
        check(options.size()<=LIMIT/combinations,"public replay limit");
        combinations*=options.size();
        domains.put(key,options);
    }

    private void range(String key,String source,int minimum) {
        var spec=evidence.getAsJsonObject("ranges").getAsJsonObject(key);
        var nodes=model.getAsJsonObject("nodes");
        var node=nodes.getAsJsonObject(key);
        fields(spec,"unit min max status source");
        check(spec.get("unit").equals(node.get("unit")),"range unit");
        check(str(spec,"source").equals(source) && str(spec,"status").equals("assumed"),"range provenance");
        int lo=number(spec.get("min"),"integer bounds"), hi=number(spec.get("max"),"integer bounds");
        check(lo>=minimum && lo<=hi,"invalid bounds");
        int base=node.get("base").getAsInt();
        check(lo<=base && base<=hi,"baseline outside range");
        if (key.equals("wait"))
            check(hi<=1440-nodes.getAsJsonObject("pickup").get("base").getAsInt(),"day overflow");
        if (!input.get(key).isJsonNull()) {
            int fixed=number(input.get(key),"invalid "+key);
            check(fixed>=lo && fixed<=hi,"invalid "+key);
            lo=hi=fixed;
        }
        check((long)hi-lo+1<=LIMIT/combinations,"public replay limit");
        List<JsonElement> values=new ArrayList<>();
        for (long i=lo;i<=hi;i++) values.add(new JsonPrimitive(i));
        select(key,values);
    }

    private JsonObject row(JsonObject setting) {
        var graph=model.deepCopy();
        var links=new JsonArray();
        var active=new JsonArray();
        for (String key : records.keySet()) {
            var condition=records.getAsJsonObject(key).getAsJsonObject("when");
            if (setting.entrySet().containsAll(condition.entrySet())) {
                links.add(edges.get(key));
                active.add(key);
            }
        }
        graph.add("edges",links);
        for (String key : List.of("wait","remaining"))
            graph.getAsJsonObject("nodes").getAsJsonObject(key).add("base",setting.get(key));
        var values=new Causal(graph,packet).evaluate(changes);
        return obj("setting",setting,"active",active,"values",values);
    }

    JsonObject run() {
        var traces=new JsonArray();
        for (int i=0;i<combinations;i++) {
            int stride=combinations;
            var setting=new JsonObject();
            for (var entry : domains.entrySet()) {
                var options=entry.getValue();
                stride/=options.size();
                setting.add(entry.getKey(),options.get((i/stride)%options.size()));
            }
            traces.add(row(setting));
        }
        var possible=new JsonObject();
        for (String key : OUTPUTS) {
            var values=new TreeSet<JsonElement>(Comparator.comparingInt(Exploration::rank));
            for (var trace : traces)
                values.add(trace.getAsJsonObject().getAsJsonObject("values").get(key));
            possible.add(key,GSON.toJsonTree(values));
        }
        return obj("inputs",input,"unresolved",unresolved,"possible",possible,"traces",traces);
    }

    private static int rank(JsonElement value) {
        if (value.getAsJsonPrimitive().isBoolean()) return Boolean.compare(value.getAsBoolean(),false);
        return value.getAsInt();
    }
}
