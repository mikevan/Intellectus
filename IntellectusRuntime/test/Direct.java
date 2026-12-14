import com.google.gson.*;
import com.intellectus.semantic.Engines;
import com.intellectus.store.FileStore;
import org.jacoco.agent.rt.RT;
import java.nio.file.*;
import java.util.*;

public class Direct {
    interface Check { void run() throws Exception; }
    static final Map<String,String> names = new LinkedHashMap<>();
    static Path dir;
    static void test(String name, Check check) throws Exception {
        RT.getAgent().reset();
        check.run();
        String file = names.size()+".exec";
        Files.write(dir.resolve(file), RT.getAgent().getExecutionData(true));
        names.put(file,name);
    }
    static void rejects(Class<? extends Exception> type, Check action) throws Exception {
        try { action.run(); }
        catch (Exception e) { if (type.isInstance(e)) return; throw e; }
        throw new AssertionError(type);
    }
    public static void main(String[] args) throws Exception {
        Path work=Path.of(args[0]);
        dir=Files.createDirectories(work.resolve("per-test"));
        for (String engine : List.of("temporal","composition","decision","council","causal")) {
            var records = new JsonObject();
            var inputs = Files.readAllLines(work.resolve(engine+".in")).iterator();
            var expected = JsonParser.parseString(Files.readString(work.resolve(engine+".expected.json")));
            for (var entry : expected.getAsJsonObject().entrySet()) {
                String input=inputs.next();
                String id=engine+":"+entry.getKey();
                test(id, () -> {
                    JsonElement actual;
                    try {
                        actual=JsonParser.parseString(Engines.invoke(engine,input,
                                request -> Engines.invoke("temporal",request,null)));
                    } catch (IllegalArgumentException e) { actual=new JsonPrimitive(e.getMessage()); }
                    records.add(entry.getKey(),actual);
                    if (!actual.equals(entry.getValue())) throw new AssertionError(id+" "+actual);
                });
            }
            Files.writeString(work.resolve(engine+".direct.json"),records.toString());
            if (inputs.hasNext()) throw new AssertionError(engine);
        }
        String plan=Files.readAllLines(work.resolve("composition.in")).get(0);
        test("composition:disagreement", () -> {
            try { Engines.invoke("composition",plan,request -> "{}"); }
            catch (IllegalStateException e) {
                if ("Temporal state mismatch".equals(e.getMessage())) return;
                throw e;
            }
            throw new AssertionError("Accepted inconsistent state");
        });
        test("input:duplicate", () -> rejects(IllegalArgumentException.class,
                () -> Engines.invoke("council","{\"candidates\":[],\"candidates\":[]}",null)));
        test("input:malformed", () -> rejects(IllegalArgumentException.class,
                () -> Engines.invoke("council","{",null)));
        test("input:unknown-service", () -> rejects(IllegalArgumentException.class,
                () -> Engines.invoke("unknown","{}",null)));
        test("input:wrong-shape", () -> rejects(IllegalArgumentException.class,
                () -> Engines.invoke("council","{\"candidates\":17}",null)));
        Path base=Files.createTempDirectory(work,"controls");
        test("store:reopen", () -> {
            new FileStore(base).put("first","α");
            if (!new FileStore(base).read("first").equals("α")) throw new AssertionError();
        });
        test("store:duplicate", () -> {
            var store=new FileStore(base);
            store.put("second","original");
            rejects(FileAlreadyExistsException.class, () -> store.put("second","replacement"));
            if (!store.read("second").equals("original")) throw new AssertionError();
        });
        test("store:escape", () -> rejects(IllegalArgumentException.class, () -> new FileStore(base).put("../other","x")));
        test("store:missing", () -> rejects(NoSuchFileException.class, () -> new FileStore(base).read("missing")));
        RegistryChecks.run(work);
        Files.writeString(work.resolve("tests.json"),new Gson().toJson(names));
        System.out.println(names.size()+" direct tests passed");
    }
}
