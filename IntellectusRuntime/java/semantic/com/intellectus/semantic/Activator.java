package com.intellectus.semantic;

import com.intellectus.api.KnowledgeStore;
import com.intellectus.api.SemanticService;
import org.osgi.framework.*;
import java.util.Hashtable;
import java.util.List;

/** Each feature has its own registration and in-process provider. Resolve dependencies per request. */
public final class Activator implements BundleActivator {
    private ServiceRegistration<SemanticService> registration;

    public void start(BundleContext context) {
        String engine = context.getBundle().getHeaders().get("Intellectus-Engine");
        if (!List.of("temporal","composition","decision","council","causal","simulation","alternatives","outcomes").contains(engine))
            throw new IllegalArgumentException("Unknown engine");
        Hashtable<String,Object> props = new Hashtable<>();
        props.put("engine", engine);
        props.put("contract", "1");
        SemanticService service = switch(engine) {
            case "outcomes" -> request -> record(context,request);
            case "composition" -> request -> Engines.invoke(engine,request,dependency(context,"temporal"));
            case "alternatives" -> request -> Engines.invoke(engine,request,dependency(context,"simulation"),
                                                              dependency(context,"causal"));
            case "simulation" -> request -> Engines.invoke(engine,request,dependency(context,"composition"),
                                                             dependency(context,"causal"));
            default -> request -> Engines.invoke(engine,request,null);
        };
        registration = context.registerService(SemanticService.class, service, props);
    }

    private String record(BundleContext context, String request) throws Exception {
        var ref=context.getServiceReference(KnowledgeStore.class);
        var store=ref==null ? null:context.getService(ref);
        if (store==null) throw new IllegalStateException("store unavailable");
        try {
            return Engines.invoke("outcomes",request,dependency(context,"alternatives"),null,store);
        } finally {
            context.ungetService(ref);
        }
    }

    private SemanticService dependency(BundleContext context, String name) {
        String label = name.equals("temporal") ? "Temporal validation" : name;
        return input -> {
            var ref = context.getServiceReferences(SemanticService.class,
                "(&(engine="+name+")(contract=1))").stream().max(ServiceReference::compareTo)
                .orElseThrow(() -> new IllegalStateException(label+" unavailable"));
            SemanticService provider = context.getService(ref);
            if (provider == null) throw new IllegalStateException(label+" unavailable");
            try {
                String result=provider.invoke(input);
                if (ref.getBundle() == null) throw new IllegalStateException(name+" service stopped");
                return result;
            } finally {
                context.ungetService(ref);
            }
        };
    }

    public void stop(BundleContext context) {
        registration.unregister();
    }
}
