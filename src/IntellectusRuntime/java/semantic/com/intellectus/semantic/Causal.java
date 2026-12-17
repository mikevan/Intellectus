package com.intellectus.semantic;

import com.google.gson.*;
import java.util.*;
import static com.intellectus.semantic.Json.*;

/** Request-local causal/1 graph. Validate the entire graph before applying overrides. */
final class Causal {
    private static final Set<String> FLAGS = Set.of("fact","switch","gate");
    private static final Map<String,String> UNITS = Map.of(
        "fact","boolean","switch","boolean","gate","boolean","observation","boolean",
        "clock","minutes-after-midnight","duration","minutes","balance","slots");
    private static final Map<String,String> TARGET = Map.of(
        "requires","gate","enables","gate","inhibits","gate","controls","switch",
        "informs","observation","delays","clock","consumes","balance");
    private final JsonObject nodes;
    private final Map<String,Map<String,JsonObject>> inputs = new LinkedHashMap<>();
    private final List<String> order = new ArrayList<>();
    private final JsonObject units = new JsonObject();
    private final List<String> active = new ArrayList<>();

    static JsonObject invoke(JsonObject request) {
        String operation = str(request,"operation");
        var model = request.getAsJsonObject("model");
        var packet = request.getAsJsonObject("packet");
        Decision.validate(packet,null);
        var graph = new Causal(model,packet);
        JsonObject result;
        if (operation.equals("evaluate")) {
            fields(request,"operation packet model intervention");
            var change = request.getAsJsonObject("intervention");
            result = obj("values",graph.evaluate(change),"active",graph.active,"intervention",change);
        } else {
            check(operation.equals("explore"),"operation");
            fields(request,"operation packet model evidence case");
            result = new Exploration(request).run();
        }
        result.add("units",graph.units);
        result.addProperty("packet",digest(packet));
        result.addProperty("model",digest(model));
        return result;
    }

    Causal(JsonObject model, JsonObject packet) {
        fields(model,"version packet nodes edges");
        check(str(model,"version").equals("causal/1"),"version");
        check(str(model,"packet").equals(digest(packet)),"packet digest");
        nodes = model.getAsJsonObject("nodes");
        Set<String> parties = new HashSet<>();
        for (String id : nodes.keySet()) {
            var node = nodes.getAsJsonObject(id);
            validateNode(id,node);
            parties.add(str(node,"party"));
            inputs.put(id,new LinkedHashMap<>());
        }
        check(parties.equals(Set.of("mobile","branch")),"scope coverage");
        for (var item : model.getAsJsonArray("edges")) bind(item.getAsJsonObject(),packet);
        sort();
    }

    private void validateNode(String id, JsonObject node) {
        fields(node,"kind unit party base");
        check(!id.isBlank() && id.equals(id.strip()) && !id.contains(":"),"node id");
        String kind = str(node,"kind"), unit = str(node,"unit");
        check(unit.equals(UNITS.get(kind)),"node unit");
        units.addProperty(id,unit);
        if (Set.of("gate","switch","observation").contains(kind))
            check(node.get("base").isJsonNull(),"derived base");
        else validateValue(unit,node.get("base"),"base value");
    }

    static void validateValue(String unit, JsonElement value, String error) {
        if (unit.equals("boolean")) {
            check(value.isJsonPrimitive() && value.getAsJsonPrimitive().isBoolean(),error);
        } else {
            int n = number(value,error);
            check(n>=0 && (unit.equals("slots") || n<=1440),error);
        }
    }

    String kind(String id) { return str(nodes.getAsJsonObject(id),"kind"); }

    static String key(JsonObject edge) {
        return str(edge,"source")+":"+str(edge,"relation")+":"+str(edge,"target");
    }

    private void bind(JsonObject edge, JsonObject packet) {
        fields(edge,"source target relation unit amount evidence");
        String from = str(edge,"source"), to = str(edge,"target"), relation = str(edge,"relation");
        check(nodes.has(from) && nodes.has(to),"endpoint");
        check(TARGET.containsKey(relation),"relation");
        boolean source = relation.equals("delays") ? kind(from).equals("duration") : FLAGS.contains(kind(from));
        check(source && kind(to).equals(TARGET.get(relation)),"direction");
        String unit = relation.equals("delays") ? "minutes" : UNITS.get(kind(to));
        check(str(edge,"unit").equals(unit),"edge unit");
        check(packet.getAsJsonObject("evidence").has(str(edge,"evidence")),"evidence");
        if (relation.equals("consumes")) check(number(edge.get("amount"),"slot amount")>0,"slot amount");
        else check(edge.get("amount").isJsonNull(),"unexpected amount");
        check(inputs.get(to).put(from,edge)==null,"duplicate dependency");
        active.add(key(edge));
    }

    private void sort() {
        Map<String,Integer> count = new HashMap<>();
        Map<String,List<String>> next = new HashMap<>();
        for (var entry : inputs.entrySet()) {
            String id = entry.getKey();
            var links = entry.getValue();
            if (Set.of("switch","observation").contains(kind(id))) check(links.size()==1,"single source");
            if (kind(id).equals("gate"))
                check(links.values().stream().anyMatch(e -> !str(e,"relation").equals("inhibits")),"positive input");
            count.put(id,links.size());
            if (links.isEmpty()) order.add(id);
            for (String from : links.keySet()) next.computeIfAbsent(from,k -> new ArrayList<>()).add(id);
        }
        for (int i=0; i<order.size(); i++)
            for (String id : next.getOrDefault(order.get(i),List.of()))
                if (count.merge(id,-1,Integer::sum)==0) order.add(id);
        check(order.size()==nodes.size(),"cycle");
    }

    private static boolean gate(Map<String,JsonObject> links, JsonObject values) {
        boolean enabled = false, alternatives = false;
        for (var entry : links.entrySet()) {
            boolean flag = values.get(entry.getKey()).getAsBoolean();
            switch (str(entry.getValue(),"relation")) {
                case "requires" -> { if (!flag) return false; }
                case "inhibits" -> { if (flag) return false; }
                case "enables" -> { alternatives=true; enabled |= flag; }
            }
        }
        return !alternatives || enabled;
    }

    private JsonElement compute(String id, JsonObject values) {
        var links = inputs.get(id);
        var base = nodes.getAsJsonObject(id).get("base");
        if (links.isEmpty()) return base;
        if (kind(id).equals("gate")) return new JsonPrimitive(gate(links,values));
        if (base.isJsonNull()) return values.get(links.keySet().iterator().next());
        long total = base.getAsLong();
        for (var entry : links.entrySet()) {
            var value = values.get(entry.getKey());
            if (kind(id).equals("clock")) total += value.getAsInt();
            else if (value.getAsBoolean()) total -= entry.getValue().get("amount").getAsInt();
        }
        return new JsonPrimitive(total);
    }

    JsonObject evaluate(JsonObject changes) {
        check(nodes.keySet().containsAll(changes.keySet()),"unknown target");
        var values = new JsonObject();
        for (String id : order) {
            var unit = str(units,id);
            JsonElement value;
            if (changes.has(id)) {
                var change = changes.getAsJsonObject(id);
                fields(change,"unit value");
                check(str(change,"unit").equals(unit),"intervention unit");
                value = change.get("value");
            } else value = compute(id,values);
            validateValue(unit,value,"invalid result: "+id);
            values.add(id,value);
        }
        return values;
    }
}
