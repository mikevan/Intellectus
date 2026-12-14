package com.intellectus.semantic;

import com.intellectus.api.SemanticService;
import static com.intellectus.semantic.Json.*;

/** Shared entry point for direct tests and OSGi dispatch. */
public final class Engines {
    private Engines() {}

    public static String invoke(String engine, String request, SemanticService validator) throws Exception {
        var body=parse(request);
        try {
            var response=switch (engine) {
                case "temporal" -> {
                    fields(body,"schema trace packet");
                    yield new Temporal(body.getAsJsonObject("schema"),body.getAsJsonObject("packet"))
                            .replay(body.getAsJsonObject("trace"));
                }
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
