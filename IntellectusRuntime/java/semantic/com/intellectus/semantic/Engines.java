package com.intellectus.semantic;

import com.intellectus.api.KnowledgeStore;
import com.intellectus.api.SemanticService;
import static com.intellectus.semantic.Json.*;

/** Shared entry point for direct tests and OSGi dispatch. */
public final class Engines {
    private Engines() {}

    public static String invoke(String engine, String request, SemanticService validator) throws Exception {
        return invoke(engine,request,validator,null);
    }

    public static String invoke(String engine, String request, SemanticService validator,
                                SemanticService causal) throws Exception {
        return invoke(engine,request,validator,causal,null);
    }

    public static String invoke(String engine, String request, SemanticService validator,
                                SemanticService causal, KnowledgeStore store) throws Exception {
        var body=parse(request);
        try {
            var response=switch (engine) {
                case "temporal" -> {
                    fields(body,"schema trace packet");
                    yield new Temporal(body.getAsJsonObject("schema"),body.getAsJsonObject("packet"))
                            .replay(body.getAsJsonObject("trace"));
                }
                case "outcomes" -> new OutcomeRecorder(store,validator).invoke(body);
                case "alternatives" -> new Alternatives(body,validator,causal).run();
                case "simulation" -> "tree/1".equals(str(body,"version"))
                        ? new TreeSimulation(body).run() : new Simulation(body,causal).run(validator);
                case "causal" -> Causal.invoke(body);
                case "composition" -> Composition.compose(body,validator);
                case "decision" -> Decision.compare(body);
                case "council" -> Council.assess(body);
                default -> throw new IllegalArgumentException("Unknown engine");
            };
            return GSON.toJson(response);
        } catch (ClassCastException | NullPointerException | IndexOutOfBoundsException e) {
            throw new IllegalArgumentException("invalid request", e);
        }
    }
}
