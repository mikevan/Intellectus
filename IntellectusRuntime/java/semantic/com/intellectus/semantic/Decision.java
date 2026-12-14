package com.intellectus.semantic;

import com.google.gson.*;
import java.util.*;
import static com.intellectus.semantic.Json.*;

final class Decision {
    private Decision() {}

    private static final Set<String> OPTIONS=Set.of("action","alternative","inaction");

    static JsonObject compare(JsonObject input) {
        fields(input,"original revision");
        var original=input.getAsJsonObject("original");
        var first=validate(original,null);
        var next=validate(input.getAsJsonObject("revision"),original);
        return obj("choices",List.of(first,next),"linked",true);
    }

    private static String validate(JsonObject record,JsonObject prior) {
        fields(record,"version mode case unit scope policy evidence options forecast recommendation previous");
        check(str(record,"version").equals("1.0") && str(record,"mode").equals("synthetic"),"scope");
        check(str(record,"case").equals("public-library") &&
                str(record,"unit").equals("minutes-after-midnight"),"context");
        check(str(record,"policy").equals("library-v1"),"policy");
        check(record.get("scope").equals(GSON.toJsonTree(List.of("mobile","branch"))),"parties");
        var evidence=record.getAsJsonObject("evidence");
        check(evidence.has("booking") && evidence.has("van") &&
                evidence.entrySet().stream().allMatch(e -> text(e.getValue())),"evidence");
        if (prior==null) check(record.get("previous").isJsonNull(),"history");
        else {
            check(digest(prior).equals(str(record,"previous")),"history");
            check(evidence.entrySet().containsAll(prior.getAsJsonObject("evidence").entrySet()),"lost evidence");
        }
        var options=record.getAsJsonObject("options");
        var forecast=record.getAsJsonObject("forecast");
        check(options.keySet().equals(OPTIONS) && forecast.keySet().equals(OPTIONS),"options");
        for (String option:OPTIONS) {
            var slots=new HashSet<Integer>();
            var schedule=options.getAsJsonObject(option);
            var predictions=forecast.getAsJsonObject(option);
            check(schedule.keySet().equals(Set.of("mobile","branch")) &&
                    predictions.keySet().equals(schedule.keySet()),"parties");
            for (String party:schedule.keySet()) {
                var slot=schedule.get(party);
                if (!slot.isJsonNull()) {
                    int minute=number(slot,"slot");
                    check(minute==540 || minute==900,"slot");
                    check(slots.add(minute),"capacity");
                }
                var p=predictions.get(party);
                check(p.isJsonPrimitive() && p.getAsJsonPrimitive().isNumber()
                        && p.getAsDouble()>=0 && p.getAsDouble()<=1,"probability");
            }
        }
        var rec=record.getAsJsonObject("recommendation");
        fields(rec,"choice reasons conflict reconsider dissent execute");
        check(new JsonPrimitive(false).equals(rec.get("execute")),"execution");
        var choice=str(rec,"choice");
        check(OPTIONS.contains(choice) || Set.of("decline","clarify").contains(choice),"choice");
        var reasons=rec.getAsJsonArray("reasons");
        check(!reasons.isEmpty(),"reference");
        for (var reason:reasons) check(text(reason) && evidence.has(reason.getAsString()),"reference");
        check(text(rec.get("conflict")) && text(rec.get("reconsider")),"rationale");
        for (var dissent:rec.getAsJsonArray("dissent")) check(text(dissent),"rationale");
        return choice;
    }
}
