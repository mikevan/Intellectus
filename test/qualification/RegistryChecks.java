import com.intellectus.api.*;
import com.intellectus.provider.NodeAdapter;
import com.intellectus.store.FileStore;
import org.osgi.framework.*;
import java.io.*;
import java.lang.reflect.Proxy;
import java.nio.file.*;
import java.util.*;

// Deterministic service faults that a healthy Karaf instance cannot produce on demand.
final class RegistryChecks {
    private interface Dispatch { Object call(String method, Object[] args); }

    private static <T> T proxy(Class<T> type, Dispatch dispatch) {
        return type.cast(Proxy.newProxyInstance(type.getClassLoader(), new Class<?>[]{type},
            (self, method, args) -> dispatch.call(method.getName(), args)));
    }

    private static ServiceReference<?> reference(String name) {
        return proxy(ServiceReference.class, (method,args) -> switch (method) {
            case "getProperty" -> name;
            default -> throw new AssertionError(method);
        });
    }

    private static BundleContext registry(KnowledgeStore store, LinguisticAdapter adapter) {
        var storage = reference("store");
        var python = reference("python");
        var semantic = reference("decision");
        SemanticService service = request -> "accepted " + request;
        return proxy(BundleContext.class, (method,args) -> switch (method) {
            case "getServiceReference" -> storage;
            case "getServiceReferences" -> {
                if (args[0] == SemanticService.class) yield List.of(semantic);
                yield adapter == null ? List.of() : List.of(python);
            }
            case "getService" -> {
                if (args[0] == storage) yield store;
                if (args[0] == python) yield adapter;
                if (args[0] == semantic) yield service;
                throw new AssertionError("Unknown reference");
            }
            case "ungetService" -> true;
            default -> throw new AssertionError(method);
        });
    }

    private static void output(String expected, Direct.Check command) throws Exception {
        var original = System.out;
        var buffer = new ByteArrayOutputStream();
        try (var capture = new PrintStream(buffer)) {
            System.setOut(capture);
            command.run();
        } finally { System.setOut(original); }
        if (!buffer.toString().strip().equals(expected)) throw new AssertionError(buffer.toString());
    }

    private static void unavailable(String expected, Direct.Check command) throws Exception {
        try { command.run(); }
        catch (IllegalStateException ex) {
            if (expected.equals(ex.getMessage())) return;
            throw ex;
        }
        throw new AssertionError("Expected " + expected);
    }

    static void run(Path work) throws Exception {
        var adapter = new LinguisticAdapter() {
            public String language() { return "python"; }
            public String encode(String source) { return "{\"executables\":[{\"name\":\"other\"}]}"; }
        };
        var store = new FileStore(Files.createTempDirectory(work,"registry"));
        var on = registry(store,adapter);
        var off = registry(store,null);
        var probe = new com.intellectus.probe.Activator.Commands(on);
        var live = new com.intellectus.persistence.Activator.Commands(on);
        var offline = new com.intellectus.persistence.Activator.Commands(off);
        Direct.test("probe:list", () -> output("python",probe::adapters));
        Direct.test("probe:dispatch", () -> output("accepted {}", () -> probe.invoke("decision","{}")));
        Direct.test("probe:encode", () -> output(adapter.encode("x"), () -> probe.encode("python","x")));
        Direct.test("probe:missing", () -> unavailable("No active adapter: ruby", () -> probe.encode("ruby","x")));
        Direct.test("provider:language", () -> {
            if (!new NodeAdapter("typescript").language().equals("typescript")) throw new AssertionError();
        });
        Direct.test("journal:bad-encoder", () -> unavailable("Encoder mismatch", live::learn));
        Direct.test("journal:offline", () -> unavailable("Python adapter inactive", offline::learn));
        Direct.test("journal:recall-online", () -> unavailable("Python must be inactive", live::recall));
        Direct.test("journal:missing-facts", () -> {
            var broken = new FileStore(Files.createTempDirectory(work,"missing"));
            broken.put("trial", "{}");
            var commands = new com.intellectus.persistence.Activator.Commands(registry(broken,null));
            unavailable("Missing facts", commands::recall);
        });
        Direct.test("journal:wrong-boundary", () -> {
            var changed = Files.readString(work.resolve("trial.ndjson")).replace("\"100\"", "\"101\"");
            store.put("trial", changed);
            unavailable("Predicate mismatch", offline::recall);
        });
        Direct.test("registry:causal", () -> {
            var headers = new Hashtable<String,String>();
            headers.put("Intellectus-Engine","causal");
            var bundle = proxy(Bundle.class, (m,a) -> headers);
            var registered = new boolean[1];
            var registration = proxy(ServiceRegistration.class, (m,a) -> {
                if (!m.equals("unregister")) throw new AssertionError(m);
                registered[0] = false;
                return null;
            });
            var context = proxy(BundleContext.class, (m,a) -> {
                if (m.equals("getBundle")) return bundle;
                if (!m.equals("registerService")) throw new AssertionError(m);
                var props = (Dictionary<?,?>) a[2];
                if (a[0] != SemanticService.class || !"causal".equals(props.get("engine"))
                        || !"1".equals(props.get("contract"))) throw new AssertionError(props);
                registered[0] = true;
                return registration;
            });
            var provider = new com.intellectus.semantic.Activator();
            provider.start(context);
            if (!registered[0]) throw new AssertionError();
            provider.stop(context);
            if (registered[0]) throw new AssertionError();
        });
        Direct.test("registry:unsupported-engine", () -> {
            var headers = new Hashtable<String,String>();
            headers.put("Intellectus-Engine","other");
            var bundle = proxy(Bundle.class, (m,a) -> headers);
            var context = proxy(BundleContext.class, (m,a) -> bundle);
            Direct.rejects(IllegalArgumentException.class, () -> new com.intellectus.semantic.Activator().start(context));
        });
    }
}
