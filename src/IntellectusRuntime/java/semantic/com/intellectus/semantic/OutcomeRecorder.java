package com.intellectus.semantic;

import com.google.gson.*;
import com.intellectus.api.KnowledgeStore;
import com.intellectus.api.SemanticService;
import java.nio.file.FileAlreadyExistsException;
import java.nio.file.NoSuchFileException;
import java.util.*;
import static com.intellectus.semantic.Json.*;

/** Public library records. Keep pre-run forecasts outside the simulator's request. */
final class OutcomeRecorder {
    private static final List<String> OPTIONS=List.of("action","alternative","inaction");
    private static final List<String> PARTIES=List.of("mobile","branch");
    private static final int HORIZON=1440;
    private final KnowledgeStore store;
    private final SemanticService alternatives;

    OutcomeRecorder(KnowledgeStore store, SemanticService alternatives) {
        if (store==null) throw new IllegalStateException("store unavailable");
        this.store=store;
        this.alternatives=alternatives;
    }

    JsonObject invoke(JsonObject input) throws Exception {
        check(str(input,"version").equals("outcomes/1"),"version");
        String id=str(input,"id");
        check(id.matches("[a-z][a-z0-9-]{0,54}"),"record id");
        String key="outcome-"+id;
        if (str(input,"operation").equals("read")) {
            fields(input,"version operation id");
            return read(key);
        }
        check(str(input,"operation").equals("record"),"operation");
        fields(input,"version operation id comparison forecasts");
        var request=input.getAsJsonObject("comparison");
        var forecasts=input.getAsJsonObject("forecasts");
        validate(request,forecasts);
        var observed=parse(alternatives.invoke(GSON.toJson(request)));
        var rows=observed.getAsJsonArray("rows");
        check(!rows.isEmpty(),"empty comparison");
        var outcomes=new JsonArray();
        for (var item:rows) outcomes.add(summarize(item.getAsJsonObject(),forecasts));
        var result=obj("input",input,"comparison",observed,"outcomes",outcomes,"horizon",HORIZON);
        var record=obj("digest",digest(result),"record",result);
        try { store.put(key,GSON.toJson(record)); }
        catch (FileAlreadyExistsException duplicate) { throw new IllegalArgumentException("duplicate record"); }
        return record;
    }

    private JsonObject read(String key) throws Exception {
        try {
            var envelope=parse(store.read(key));
            var record=envelope.getAsJsonObject("record");
            check(digest(record).equals(str(envelope,"digest")) &&
                  key.equals("outcome-"+str(record.getAsJsonObject("input"),"id")),"record integrity");
            return envelope;
        } catch (NoSuchFileException missing) {
            throw new IllegalArgumentException("missing record");
        }
    }

    private static void validate(JsonObject request, JsonObject forecasts) {
        var ops=request.getAsJsonObject("schema").getAsJsonObject("operations");
        checkWindow(ops,"van-delivery",720);
        checkWindow(ops,"branch-delivery",960);
        var ids=new HashSet<String>();
        for (var item:request.getAsJsonArray("scenarios")) ids.add(str(item.getAsJsonObject(),"id"));
        check(ids.equals(forecasts.keySet()),"forecast scenarios");
        for (String id:ids) {
            var byOption=forecasts.getAsJsonObject(id);
            fields(byOption,"action alternative inaction");
            for (String option:OPTIONS) validateParties(byOption.getAsJsonObject(option));
        }
    }

    private static void checkWindow(JsonObject ops,String name,int deadline) {
        var windows=ops.getAsJsonObject(name).getAsJsonArray("return");
        check(windows.size()==2 && number(windows.get(0).getAsJsonObject().get("through"),"deadline")==deadline
              && number(windows.get(1).getAsJsonObject().get("through"),"horizon")==HORIZON,"delivery window");
    }

    private static void validateParties(JsonObject parties) {
        fields(parties,"mobile branch");
        for (var p:parties.entrySet()) {
            var value=p.getValue();
            check(value.isJsonPrimitive() && value.getAsJsonPrimitive().isNumber(),"probability");
            var probability=value.getAsBigDecimal();
            check(probability.signum()>=0 && probability.compareTo(java.math.BigDecimal.ONE)<=0,"probability");
        }
    }

    private static JsonObject summarize(JsonObject row, JsonObject forecasts) {
        String scenario=str(row,"scenario");
        var byOption=forecasts.getAsJsonObject(scenario);
        var options=new JsonObject();
        for (String option:OPTIONS) {
            var actual=row.getAsJsonObject("options").getAsJsonObject(option);
            var trace=actual.getAsJsonObject("run").getAsJsonObject("trace");
            var parties=new JsonObject();
            var missed=new JsonArray();
            for (String party:PARTIES) {
                var record=outcome(actual,trace,party,byOption.getAsJsonObject(option).get(party));
                parties.add(party,record);
                if (!record.get("on_time").getAsBoolean()) missed.add(party);
            }
            options.add(option,obj("trace_digest",digest(trace),"parties",parties,"missed",missed));
        }
        return obj("scenario",scenario,"setting",row.get("setting"),"options",options);
    }

    private static Integer verifyEvents(JsonObject trace,String party,Integer expected) {
        Integer failure=null;
        Integer arrival=null;
        for (var item:trace.getAsJsonArray("events")) {
            var event=item.getAsJsonObject();
            if (!party.equals(str(event,"party")) || str(event,"operation").equals("prepare")) continue;
            if (str(event,"outcome").equals("throw")) failure=number(event.get("end"),"failure");
            else arrival=number(event.get("end"),"arrival");
        }
        check(Objects.equals(arrival,expected),"arrival mismatch");
        return failure;
    }

    private static JsonObject outcome(JsonObject actual, JsonObject trace, String party, JsonElement forecast) {
        int deadline=party.equals("mobile") ? 720:960;
        var time=actual.getAsJsonObject("arrivals").get(party);
        boolean open=time.isJsonNull();
        int end=open ? HORIZON:number(time,"arrival");
        boolean onTime=!open && end<=deadline;
        String state=open ? "ready":onTime ? "served":"missed";
        check(state.equals(str(trace.getAsJsonObject("final"),party)),"deadline state");
        Integer failure=verifyEvents(trace,party,open ? null:Integer.valueOf(end));
        return obj("probability",forecast,"deadline",deadline,"arrival",time,"on_time",onTime,
                   "severity",open ? "undelivered":onTime ? "on time":"late",
                   "loss_minutes",Math.max(0,end-deadline),"lower_bound",open,
                   "failure",failure,"recovery_minutes",failure==null || open ? null:end-failure,
                   "deadline_reversible",onTime ? null:false,
                   "access",open ? "unresolved":onTime ? "timely":"restored late");
    }
}
