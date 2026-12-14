package com.intellectus.persistence;

import com.google.gson.*;
import com.intellectus.api.*;
import org.osgi.framework.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;

public final class Activator implements BundleActivator {
    public void start(BundleContext context) {
        var props=new Hashtable<String,Object>();
        props.put("osgi.command.scope","knowledge");
        props.put("osgi.command.function",new String[]{"learn","recall","compare"});
        context.registerService(Object.class,new Commands(context),props);
    }
    public void stop(BundleContext context) {}

    public static final class Commands {
        private static final String SOURCE="def eligible(total):\n    if total > 100:\n        return 1\n    return 0\n";
        private final BundleContext context;

        public Commands(BundleContext context) { this.context=context; }

        private JsonObject encode() throws Exception {
            for (var ref:context.getServiceReferences(LinguisticAdapter.class,"(language=python)")) {
                var adapter=context.getService(ref);
                if (adapter==null) continue;
                try {
                    var result=JsonParser.parseString(adapter.encode(SOURCE)).getAsJsonObject();
                    var f=result.getAsJsonArray("executables").get(0).getAsJsonObject();
                    if (!"eligible".equals(f.get("name").getAsString()) ||
                            !"e65298394ded8fe272f143ba".equals(f.get("fingerprint").getAsString()))
                        throw new IllegalStateException("Encoder mismatch");
                    return f;
                } finally { context.ungetService(ref); }
            }
            throw new IllegalStateException("Python adapter inactive");
        }

        private String facts(JsonObject f) {
            var gt=f.getAsJsonObject("ir").getAsJsonArray("body").get(0).getAsJsonObject().getAsJsonObject("predicate");
            if (!"GT".equals(gt.get("op").getAsString())) throw new IllegalStateException("Expected GT");
            var le=gt.deepCopy();
            le.addProperty("op","LE");
            return "{\"name\":"+f.get("name")+"}\n{\"fingerprint\":"+f.get("fingerprint")+"}\n"+gt+"\n"+le+"\n";
        }

        private void run(String mode) throws Exception {
            var ref=context.getServiceReference(KnowledgeStore.class);
            var store=ref==null?null:context.getService(ref);
            if (store==null) throw new IllegalStateException("Store unavailable");
            try {
                if (mode.equals("learn")) store.put("trial",facts(encode()));
                if (mode.equals("recall") && !context.getServiceReferences(LinguisticAdapter.class,"(language=python)").isEmpty())
                    throw new IllegalStateException("Python must be inactive");
                String saved=store.read("trial");
                if (mode.equals("compare") && !saved.equals(facts(encode()))) throw new IllegalStateException("Changed facts");
                var lines=saved.lines().map(x->JsonParser.parseString(x).getAsJsonObject()).toList();
                if (lines.size()!=4 || !lines.get(0).get("name").getAsString().equals("eligible")
                        || !lines.get(1).get("fingerprint").getAsString().equals("e65298394ded8fe272f143ba"))
                    throw new IllegalStateException("Missing facts");
                for (int i=2;i<=3;i++) {
                    var rule=lines.get(i);
                    int t=rule.getAsJsonObject("right").getAsJsonObject("literal").get("value").getAsInt();
                    if (!rule.get("op").getAsString().equals(i==2?"GT":"LE") || 100>t || 101<=t)
                        throw new IllegalStateException("Predicate mismatch");
                }
                var hash=MessageDigest.getInstance("SHA-256").digest(saved.getBytes(StandardCharsets.UTF_8));
                System.out.println("INTELLECTUS_PERSIST_PASS "+mode+" journalHash="+HexFormat.of().formatHex(hash));
            } finally { context.ungetService(ref); }
        }

        public void learn() throws Exception { run("learn"); }
        public void recall() throws Exception { run("recall"); }
        public void compare() throws Exception { run("compare"); }
    }
}
