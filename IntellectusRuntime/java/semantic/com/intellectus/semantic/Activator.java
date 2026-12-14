package com.intellectus.semantic;

import com.intellectus.api.SemanticService;
import org.osgi.framework.*;
import java.util.Hashtable;
import java.util.List;

/** Each feature has its own registration and in-process provider. Resolve dependencies per request. */
public final class Activator implements BundleActivator {
    private ServiceRegistration<SemanticService> registration;

    public void start(BundleContext context) {
        String engine = context.getBundle().getHeaders().get("Intellectus-Engine");
        if (!List.of("temporal","composition","decision","council","causal").contains(engine))
            throw new IllegalArgumentException("Unknown engine");
        Hashtable<String,Object> props = new Hashtable<>();
        props.put("engine", engine);
        props.put("contract", "1");
        SemanticService service = request -> {
            if (!engine.equals("composition")) return Engines.invoke(engine, request, null);
            var ref = context.getServiceReferences(SemanticService.class,
                "(&(engine=temporal)(contract=1))").stream().max(ServiceReference::compareTo)
                .orElseThrow(() -> new IllegalStateException("Temporal validation unavailable"));
            SemanticService temporal = context.getService(ref);
            if (temporal == null) throw new IllegalStateException("Temporal validation unavailable");
            try {
                String result = Engines.invoke(engine, request, temporal);
                if (ref.getBundle() == null) throw new IllegalStateException("Temporal service stopped");
                return result;
            } finally {
                context.ungetService(ref);
            }
        };
        registration = context.registerService(SemanticService.class, service, props);
    }

    public void stop(BundleContext context) {
        registration.unregister();
    }
}
