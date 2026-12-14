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
    static FileStore storeForOutcomes;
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
    private static String invoke(String engine,String input) throws Exception {
        String downstream = switch (engine) {
            case "outcomes" -> "alternatives";
            case "alternatives" -> "simulation";
            case "simulation" -> "composition";
            default -> "temporal";
        };
        return Engines.invoke(engine,input, request -> invoke(downstream,request),
                              request -> Engines.invoke("causal",request,null),storeForOutcomes);
    }

    public static void main(String[] args) throws Exception {
        Path work=Path.of(args[0]);
        storeForOutcomes=new FileStore(Files.createTempDirectory(work,"outcomes"));
        dir=Files.createDirectories(work.resolve("per-test"));
        for (String engine : List.of("temporal","composition","decision","council","causal","simulation","alternatives","outcomes")) {
            var records = new JsonObject();
            var inputs = Files.readAllLines(work.resolve(engine+".in")).iterator();
            var expected = JsonParser.parseString(Files.readString(work.resolve(engine+".expected.json")));
            for (var entry : expected.getAsJsonObject().entrySet()) {
                String input=inputs.next();
                String id=engine+":"+entry.getKey();
                test(id, () -> {
                    JsonElement actual;
                    try {
                        actual=JsonParser.parseString(invoke(engine,input));
                    } catch (IllegalArgumentException e) { actual=new JsonPrimitive(e.getMessage()); }
                    records.add(entry.getKey(),actual);
                    if (!actual.equals(entry.getValue())) throw new AssertionError(id+" "+actual);
                });
            }
            Files.writeString(work.resolve(engine+".direct.json"),records.toString());
            if (inputs.hasNext()) throw new AssertionError(engine);
        }
        test("outcomes:no-store", () -> rejects(IllegalStateException.class, () ->
            Engines.invoke("outcomes","{}",null)));
        test("outcomes:integrity", () -> {
            var saved=JsonParser.parseString(storeForOutcomes.read("outcome-run-matched")).getAsJsonObject();
            saved.getAsJsonObject("record").addProperty("horizon",0);
            storeForOutcomes.put("outcome-corrupt",saved.toString());
            rejects(IllegalArgumentException.class, () -> invoke("outcomes",
                "{\"version\":\"outcomes/1\",\"operation\":\"read\",\"id\":\"corrupt\"}"));
        });
        for (int minute : List.of(719,721)) {
            test("outcomes:inconsistent-arrival-"+minute, () -> {
                var input=JsonParser.parseString(Files.readAllLines(work.resolve("outcomes.in")).get(0)).getAsJsonObject();
                input.addProperty("id","inconsistent");
                var saved=JsonParser.parseString(storeForOutcomes.read("outcome-run-matched")).getAsJsonObject();
                var batch=saved.getAsJsonObject("record").getAsJsonObject("comparison");
                batch.getAsJsonArray("rows").get(0).getAsJsonObject().getAsJsonObject("options")
                     .getAsJsonObject("action").getAsJsonObject("arrivals").addProperty("mobile",minute);
                try {
                    Engines.invoke("outcomes",input.toString(),q -> batch.toString(),null,storeForOutcomes);
                    throw new AssertionError("inconsistent trace accepted");
                } catch (IllegalArgumentException e) {
                    if (!(minute==719 ? "arrival mismatch":"deadline state").equals(e.getMessage())) throw e;
                }
                rejects(NoSuchFileException.class, () -> storeForOutcomes.read("outcome-inconsistent"));
            });
        }
        String matched=Files.readAllLines(work.resolve("alternatives.in")).get(0);
        test("alternatives:wrong-context", () -> rejects(IllegalArgumentException.class, () ->
            Engines.invoke("alternatives",matched,null,request -> "{\"inputs\":{}}")));
        test("alternatives:missing-arrival", () -> rejects(IllegalArgumentException.class, () ->
            Engines.invoke("alternatives",matched,request -> "{\"trace\":{\"events\":[]}}",
                           request -> Engines.invoke("causal",request,null))));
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
