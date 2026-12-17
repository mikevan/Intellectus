package com.intellectus.semantic;

import com.google.gson.*;
import com.intellectus.api.SemanticService;
import java.util.*;
import static com.intellectus.semantic.Json.*;

/** Public library scheduling profile. A caller supplies a policy, never a completed trace. */
final class Simulation {
    private final JsonObject schema, packet, model, world;
    private final String option;
    private final EventQueue queue;
    private final SemanticService causal;
    private final JsonArray links = new JsonArray();
    private final JsonObject gates = new JsonObject();
    private final int branchMinutes, branchReady;
    private boolean retryPending;
    private int branchEnd;

    Simulation(JsonObject request, SemanticService causal) {
        fields(request,"version packet schema model world option");
        check(str(request,"version").equals("simulation/1"),"version");
        packet=request.getAsJsonObject("packet");
        schema=request.getAsJsonObject("schema");
        model=request.getAsJsonObject("model");
        world=request.getAsJsonObject("world");
        option=str(request,"option");
        check(Set.of("action","alternative","inaction").contains(option),"option");
        Decision.validate(packet,null);
        new Temporal(schema,packet);
        new Causal(model,packet);
        fields(world,"failed authorized branch_minutes repair release_delay");
        int delay=number(world.get("release_delay"),"release delay");
        check(delay>=0 && delay<750,"release delay");
        branchReady=690+delay;
        Causal.validateValue("boolean",world.get("failed"),"failure flag");
        Causal.validateValue("boolean",world.get("authorized"),"permission");
        branchMinutes=number(world.get("branch_minutes"),"duration");
        check(branchMinutes>0 && branchMinutes<=1440,"duration");
        if (!world.get("repair").isJsonNull()) {
            int repair=number(world.get("repair"),"repair minute");
            check(repair>=540 && repair<=1410,"repair minute");
        }
        this.causal=causal;
        queue=new EventQueue(schema);
    }

    private boolean dispatch(String step, boolean primary, boolean backup) throws Exception {
        var change=obj("van",obj("unit","boolean","value",primary),
                       "backup",obj("unit","boolean","value",backup));
        var request=obj("operation","evaluate","packet",packet,"model",model,"intervention",change);
        var response=parse(causal.invoke(GSON.toJson(request)));
        check(digest(model).equals(str(response,"model")) && digest(packet).equals(str(response,"packet"))
              && change.equals(response.get("intervention")),"gate context");
        var values=response.getAsJsonObject("values");
        var gate=new JsonObject();
        for (var key : List.of("booked","van","backup","closed","release","dispatch")) {
            Causal.validateValue("boolean",values.get(key),"gate value");
            gate.add(key,values.get(key));
        }
        gates.add(step,gate);
        return gate.get("dispatch").getAsBoolean();
    }

    private void delivery(String id, String predecessor, int ready, int duration, String error) {
        boolean branch=id.equals("branch");
        links.add(obj("producer","route/"+predecessor,"consumer","route/"+id,"state","ready",
                      "outcome",predecessor.equals("primary") ? "throw":"return"));
        queue.submit(new EventQueue.Job(id,branch ? "branch":"mobile",
                branch ? "branch-delivery":"van-delivery",ready,duration,error));
    }

    private void failed(int now) throws Exception {
        if (option.equals("inaction")) return;
        if (option.equals("action") && dispatch("fallback",false,world.get("authorized").getAsBoolean())) {
            delivery("fallback","primary",now,180,null);
        } else retryPending=!world.get("repair").isJsonNull();
    }

    private void completed(EventQueue.Job job,int now) throws Exception {
        switch (job.id()) {
            case "m1" -> delivery("primary","m1",now,30,world.get("failed").getAsBoolean() ? "unavailable":null);
            case "b1" -> delivery("branch","b1",Math.max(branchReady,now),branchMinutes,null);
            case "primary" -> { if (job.error()!=null) failed(now); }
            case "branch" -> branchEnd=now;
        }
        if (retryPending && branchEnd>0) {
            retryPending=false;
            if (dispatch("repair",true,false))
                delivery("repair","primary",Math.max(now,world.get("repair").getAsInt()),30,null);
        }
    }

    JsonObject run(SemanticService composition) throws Exception {
        queue.submit(new EventQueue.Job("m1","mobile","prepare",480,30,null));
        queue.submit(new EventQueue.Job("b1","branch","prepare",480,30,null));
        queue.run(this::completed);
        var goals=obj("mobile","served","branch","served");
        var contract=obj("schema",digest(schema),"modules",obj("route",queue.bindings),"links",links,"goals",goals);
        var request=obj("schema",schema,"packet",packet,"contract",contract,"modules",obj("route",queue.calls));
        var result=parse(composition.invoke(GSON.toJson(request)));
        var trace=result.getAsJsonObject("trace");
        check(digest(contract).equals(str(result,"contract")) && digest(trace).equals(str(result,"trace_digest"))
            && digest(queue.calls).equals(str(result.getAsJsonObject("inputs"),"route")),"composition context");
        return obj("trace",trace,"unmet",result.get("unmet"),"decisions",gates,
                   "ledger",queue.ledger,"waits",queue.waits);
    }
}
