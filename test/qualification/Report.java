import com.google.gson.*;
import com.sun.source.tree.*;
import com.sun.source.util.*;
import javax.tools.ToolProvider;
import org.jacoco.cli.internal.core.tools.ExecFileLoader;
import org.jacoco.cli.internal.core.analysis.*;
import java.nio.file.*;
import java.util.*;

public class Report {
    static class Line {
        Set<String> tests = new TreeSet<>();
        int depth, branches, coveredBranches;
        boolean live, hit;
    }
    static Map<String, Map<Integer,Line>> rows = new TreeMap<>();
    static void measure(Path work, ExecFileLoader data, String name) throws Exception {
        var builder = new CoverageBuilder();
        var analyzer = new Analyzer(data.getExecutionDataStore(),builder);
        for (var part: List.of("api","provider","semantic","store","probe","persistence"))
            analyzer.analyzeAll(work.resolve("bundles/"+part).toFile());
        if (!builder.getNoMatchClasses().isEmpty()) throw new AssertionError("Class mismatch");
        for (var file: builder.getSourceFiles()) {
            var lines=rows.computeIfAbsent(file.getPackageName()+"/"+file.getName(), k -> new TreeMap<>());
            for(int i=file.getFirstLine();i<=file.getLastLine();i++) {
                var counter=file.getLine(i);
                if (counter.getInstructionCounter().getTotalCount()==0) continue;
                Line line=lines.computeIfAbsent(i,k->new Line());
                boolean hit=counter.getInstructionCounter().getCoveredCount()>0;
                if (name==null) {
                    line.hit=hit;
                    if (hit!=(line.live||!line.tests.isEmpty())) throw new AssertionError("Union mismatch");
                    line.branches=counter.getBranchCounter().getTotalCount();
                    line.coveredBranches=counter.getBranchCounter().getCoveredCount();
                } else if (name.equals("karaf")) line.live=hit;
                else if (hit) line.tests.add(name);
            }
        }
    }
    // Experimental Java approximation of decision nesting, using source positions.
    static void depths(Path root) throws Exception {
        var compiler=ToolProvider.getSystemJavaCompiler();
        try(var manager=compiler.getStandardFileManager(null,null,null);
            var paths=Files.walk(root)) {
            var sources=manager.getJavaFileObjectsFromPaths(paths.filter(p->p.toString().endsWith(".java")
                && p.toString().replace('\\','/').contains("/java/")).toList());
            var task=(JavacTask)compiler.getTask(null,manager,null,List.of("-proc:none"),null,sources);
            var positions=Trees.instance(task).getSourcePositions();
            for (var unit:task.parse()) {
                var path=unit.getPackageName().toString().replace('.','/')+"/"+Path.of(unit.getSourceFile().toUri()).getFileName();
                var lines=rows.get(path);
                if (lines==null) continue;
                new TreeScanner<Void,Integer>() {
                    public Void scan(Tree tree,Integer d) {
                        if(tree==null) return null;
                        int depth=switch(tree.getKind()) {
                            case METHOD,LAMBDA_EXPRESSION -> 0;
                            case IF,FOR_LOOP,ENHANCED_FOR_LOOP,WHILE_LOOP,DO_WHILE_LOOP,CATCH,CASE,
                                CONDITIONAL_EXPRESSION,CONDITIONAL_AND,CONDITIONAL_OR -> d+1;
                            default -> d;
                        };
                        long pos=positions.getStartPosition(unit,tree);
                        if(pos>=0) {
                            var line=lines.get((int)unit.getLineMap().getLineNumber(pos));
                            if(line!=null) line.depth=Math.max(depth,line.depth);
                        }
                        return super.scan(tree,depth);
                    }
                }.scan(unit,0);
            }
        }
    }
    public static void main(String[] args) throws Exception {
        Path work=Path.of(args[0]);
        var tests=JsonParser.parseString(Files.readString(work.resolve("tests.json"))).getAsJsonObject();
        tests.addProperty("../karaf.exec","karaf");
        var merged=new ExecFileLoader();
        for(var entry:tests.entrySet()) {
            var file=work.resolve("per-test").resolve(entry.getKey()).normalize().toFile();
            var single=new ExecFileLoader();
            single.load(file);
            merged.load(file);
            measure(work,single,entry.getValue().getAsString());
        }
        measure(work,merged,null);
        depths(Path.of("IntellectusRuntime").toAbsolutePath());
        Files.writeString(work.resolve("java-lines.json"),new Gson().toJson(rows));
    }
}
