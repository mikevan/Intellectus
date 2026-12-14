package com.intellectus.semantic;

import com.google.gson.*;
import com.intellectus.api.SemanticService;
import java.util.*;
import static com.intellectus.semantic.Json.*;

/** Matched counterfactuals for the public library. No model weights or selected winner. */
final class Alternatives {
    private static final int MAX_ROWS = 64;
    private final JsonObject request;
    private final SemanticService simulation, causal;

    Alternatives(JsonObject request, SemanticService simulation, SemanticService causal) {
        fields(request,"version packet schema model evidence uncertainty scenarios");
        check(str(request,"version").equals("alternatives/1"),"version");
        this.request=request;
        this.simulation=simulation;
        this.causal=causal;
    }

    private JsonObject explore() throws Exception {
        var spec=request.getAsJsonObject("uncertainty");
        fields(spec,"hold authorized remaining");
        var input=spec.deepCopy();
        input.addProperty("wait",0);
        // A prior booking was released but its dispatch was cancelled.
        input.add("set",obj("dispatch",false,"van",true,"backup",false,"closed",false,"booked",true));
        var query=obj("operation","explore","packet",request.get("packet"),"model",request.get("model"),
                      "evidence",request.get("evidence"),"case",input);
        var result=parse(causal.invoke(GSON.toJson(query)));
        check(result.get("inputs").equals(input) && digest(request.get("packet")).equals(str(result,"packet"))
              && digest(request.get("model")).equals(str(result,"model")),"exploration context");
        return result;
    }

    JsonObject run() throws Exception {
        var scenarios=request.getAsJsonArray("scenarios");
        check(!scenarios.isEmpty() && scenarios.size()<=MAX_ROWS,"scenario count");
        var exploration=explore();
        var variants=exploration.getAsJsonArray("traces");
        check(!variants.isEmpty() && variants.size()<=MAX_ROWS/scenarios.size(),"comparison limit");
        var seen=new HashSet<String>();
        var rows=new JsonArray();
        for (var item:scenarios) {
            var scenario=item.getAsJsonObject();
            fields(scenario,"id failed branch_minutes repair release_delay");
            check(seen.add(str(scenario,"id")),"duplicate scenario");
            for (var variant:variants) rows.add(compare(scenario,variant.getAsJsonObject()));
        }
        return obj("unresolved",exploration.get("unresolved"),"rows",rows);
    }

    private JsonObject compare(JsonObject scenario, JsonObject variant) throws Exception {
        var setting=variant.getAsJsonObject("setting");
        int slots=number(variant.getAsJsonObject("values").get("remaining"),"slots");
        var world=scenario.deepCopy();
        world.remove("id");
        world.add("authorized",setting.get("authorized"));
        var options=new JsonObject();
        for (String option:List.of("action","alternative","inaction"))
            options.add(option,runOption(option,world,slots));
        return obj("scenario",scenario.get("id"),"setting",setting,"available",slots,
                   "active",variant.get("active"),"options",options);
    }

    private JsonObject runOption(String option, JsonObject world, int slots) throws Exception {
        // With no slot the fallback policy takes its repair branch. Preserve authorization.
        String effective=option.equals("action") && slots==0 ? "alternative" : option;
        var query=obj("version","simulation/1","schema",request.get("schema"),"model",request.get("model"),
                      "packet",request.get("packet"),"world",world,"option",effective);
        var result=parse(simulation.invoke(GSON.toJson(query)));
        var trace=result.getAsJsonObject("trace");
        String response="no retry";
        var arrivals=obj("mobile",null,"branch",null);
        for (var item:trace.getAsJsonArray("events")) {
            var event=item.getAsJsonObject();
            if (str(event,"operation").equals("prepare") || str(event,"outcome").equals("throw")) continue;
            String party=str(event,"party");
            arrivals.add(party,event.get("end"));
            if (party.equals("mobile")) response=Map.of("route/primary","primary","route/fallback","fallback","route/repair","repair").get(str(event,"id"));
        }
        check(response!=null && !arrivals.get("branch").isJsonNull(),"simulation response");
        var status=availability(option,world,slots,response);
        return obj("response",response,"availability",status,"arrivals",arrivals,"run",result);
    }

    private static String availability(String option,JsonObject world,int slots,String response) {
        if (!world.get("failed").getAsBoolean()) return "unneeded";
        if (option.equals("inaction")) return "available";
        if (option.equals("action")) {
            if (slots==0) return "no slot";
            if (!world.get("authorized").getAsBoolean()) return "not authorized";
            if (response.equals("fallback")) return "available";
        } else {
            if (world.get("repair").isJsonNull()) return "no repair";
            if (response.equals("repair")) return "available";
        }
        return "dispatch denied";
    }
}
