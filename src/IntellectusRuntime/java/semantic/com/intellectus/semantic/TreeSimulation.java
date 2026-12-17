package com.intellectus.semantic;

import com.google.gson.*;
import java.util.*;
import static com.intellectus.semantic.Json.*;

/** Each child waits for its parent. Leaf parties share a final processing pool. */
final class TreeSimulation {
    private final List<List<Integer>> children=new ArrayList<>();
    private final int[] delays;
    private final JsonObject plans;
    private final int duration;

    TreeSimulation(JsonObject request) {
        fields(request,"version parents delays plans duration");
        var parents=request.getAsJsonArray("parents");
        var times=request.getAsJsonArray("delays");
        check(parents.size()>0 && parents.size()<=32 && parents.size()==times.size(),"tree size");
        delays=new int[parents.size()+1];
        children.add(new ArrayList<>());
        for (int i=1;i<delays.length;i++) {
            int parent=number(parents.get(i-1),"parent");
            check(parent>=0 && parent<i,"parent");
            children.add(new ArrayList<>());
            children.get(parent).add(i);
            delays[i]=number(times.get(i-1),"delay");
            check(delays[i]>0 && delays[i]<=5,"delay");
        }
        duration=number(request.get("duration"),"duration");
        check(duration>0 && duration<=5,"duration");
        plans=request.getAsJsonObject("plans");
        fields(plans,"action alternative inaction");
    }

    JsonObject run() throws Exception {
        var results=new JsonObject();
        for (String option:List.of("action","alternative","inaction")) {
            var plan=plans.getAsJsonObject(option);
            fields(plan,"capacity defer");
            int capacity=number(plan.get("capacity"),"capacity");
            int defer=number(plan.get("defer"),"defer");
            check(capacity>0 && capacity<=32 && defer>=0 && defer<delays.length,"pool");
            results.add(option,schedule(capacity,defer));
        }
        return results;
    }

    private JsonObject schedule(int capacity,int defer) throws Exception {
        var ops=obj("edge",obj("uses",obj("link",1)),"serve",obj("uses",obj("pool",1)));
        var queue=new EventQueue(obj("resources",obj("pool",capacity,"link",32),"operations",ops));
        var arrivals=new JsonObject();
        submit(queue,0,0,defer);
        queue.run((job,end) -> {
            if (job.operation().equals("serve")) arrivals.addProperty(job.party(),end);
            else submit(queue,Integer.parseInt(job.party()),end,defer);
        });
        return obj("arrivals",arrivals,"ledger",queue.ledger,"waits",queue.waits);
    }

    private void submit(EventQueue queue,int node,int time,int defer) {
        if (children.get(node).isEmpty()) {
            String party="p"+node;
            queue.submit(new EventQueue.Job(party,party,"serve",time,duration,null));
        }
        for (int child:children.get(node)) {
            queue.submit(new EventQueue.Job("e"+child,Integer.toString(child),"edge",
                         time+(child==defer ? 6:0),delays[child],null));
        }
    }
}
