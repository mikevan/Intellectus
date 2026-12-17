package com.intellectus.semantic;

import com.google.gson.*;
import java.util.*;
import java.math.BigInteger;
import java.io.*;
import static com.intellectus.semantic.Json.*;

/** Check proposed rules against the immutable two-language observation set from 1.1. */
final class Council {
    private Council() {}

    private static final String CONTRACT = "6a5ed12aac0839fc15fd623d76585839efe241543bc7c80b4f14866dced6fe64";
    private static final String SOURCE = "d57343eddc8b08bb7950c560d7e5193748bee18105749496dc9707b15cff93a7";

    static JsonObject assess(JsonObject input) throws IOException {
        fields(input,"candidates");
        var candidates=input.getAsJsonArray("candidates");
        check(!candidates.isEmpty() && candidates.size()<=6,"invalid candidates");
        try (var stream=Council.class.getResourceAsStream("/observations.json")) {
            var rows=parse(new String(Objects.requireNonNull(stream).readAllBytes(),java.nio.charset.StandardCharsets.UTF_8));
            var revisions=new JsonArray();
            var result=obj("revisions",revisions);
            String previous=null;
            for (var element:candidates) {
                var candidate=element.getAsJsonObject();
                fields(candidate,"type intercept coefficients");
                var coefficients=candidate.getAsJsonArray("coefficients");
                check(str(candidate,"type").equals("affine-integer-v1") && coefficients.size()==2,"invalid candidates");
                BigInteger base=integer(candidate.get("intercept")), x=integer(coefficients.get(0)), y=integer(coefficients.get(1));
                var claim=obj("role","conceptual","status","proposed","hypothesis","candidate","candidate",candidate,
                        "rawHypothesis",GSON.toJson(obj("hypothesis","candidate","candidate",candidate)));
                if (previous!=null) claim.addProperty("revisionOf",previous);
                var checks=new JsonArray();
                for (String source:List.of("python","typescript"))
                    checks.add(compare(source,rows.getAsJsonArray(source),base,x,y));
                var first=checks.get(0).getAsJsonObject();
                var assessment=obj("role","conceptual","claimDigest",hash(GSON.toJson(claim)),
                        "original",claim,"status",first.get("status"),"checks",checks);
                if (first.has("counterexample")) assessment.add("counterexample",first.get("counterexample"));
                if (previous==null) result.add("initial",assessment);
                else result.getAsJsonArray("revisions").add(assessment);
                if (!first.has("counterexample")) break;
                previous=str(assessment,"claimDigest");
            }
            return result;
        }
    }

    private static BigInteger integer(JsonElement value) {
        check(text(value) && value.getAsString().matches("0|-?[1-9][0-9]{0,15}"),"invalid candidates");
        return new BigInteger(value.getAsString());
    }

    private static String identity(JsonArray rows) {
        return hash(GSON.toJson(obj("schema","finite-behavior-v1","contract",CONTRACT,"observations",rows)));
    }

    private static JsonObject compare(String source,JsonArray rows,BigInteger base,BigInteger x,BigInteger y) {
        if (!hash(GSON.toJson(rows)).equals(SOURCE)) throw new IllegalStateException("Observation digest mismatch");
        var actual=new JsonArray();
        var expected=new JsonArray();
        JsonObject failure=null;
        for (var element:rows) {
            var row=element.getAsJsonObject();
            var point=row.getAsJsonArray("input");
            String observed=str(row.getAsJsonObject("outcome"),"value");
            String predicted=base.add(x.multiply(integer(point.get(0)))).add(y.multiply(integer(point.get(1)))).toString();
            actual.add(obj("input",point,"value",observed));
            expected.add(obj("input",point,"value",predicted));
            if (failure==null && !predicted.equals(observed))
                failure=obj("input",point,"predicted",predicted,"observed",observed);
        }
        var result=obj("source",source,"artifact",SOURCE,"status",failure==null?"verified-in-scope":"contradicted",
                "checker","finite-exact-v1","contractId",CONTRACT,"expected",identity(expected),"actual",identity(actual));
        if (failure!=null) result.add("counterexample",failure);
        return result;
    }
}
