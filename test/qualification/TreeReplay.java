import com.intellectus.semantic.Engines;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import static java.nio.file.StandardOpenOption.CREATE_NEW;

/** Repeat only the frozen queries. Neither result keys nor partitions go to the service. */
public class TreeReplay {
    public static void main(String[] args) throws Exception {
        var dir=Path.of(args[0]);
        try (var stream=Files.newBufferedWriter(dir.resolve("trees.direct"),StandardCharsets.UTF_8,CREATE_NEW)) {
            for (var query:Files.readAllLines(dir.resolve("trees.in"))) {
                stream.write("OK "+Engines.invoke("simulation",query,null));
                stream.newLine();
            }
        }
    }
}
