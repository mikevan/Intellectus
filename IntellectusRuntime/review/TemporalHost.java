import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import org.apache.karaf.main.Main;
import org.osgi.framework.*;

// Minimal local Karaf profile. The only public channel is this child process's pipes.
public final class TemporalHost {
    public static void main(String[] args) throws Exception {
        PrintStream output = System.out;
        System.setOut(System.err);
        Main main = new Main(new String[0]);
        try {
            main.launch();
            BundleContext context = main.getFramework().getBundleContext();
            for (String path : args) {
                context.installBundle(Path.of(path).toUri().toString()).start();
            }
            var input = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8));
            output.println("READY");
            for (String line; (line = input.readLine()) != null;) {
                var refs = context.getAllServiceReferences("com.intellectus.api.SemanticService",
                    "(&(engine=temporal)(contract=1))");
                if (refs == null || refs.length != 1) throw new IllegalStateException("Missing temporal service");
                var ref = refs[0];
                try {
                    var service = context.getService(ref);
                    var api = ref.getBundle().loadClass("com.intellectus.api.SemanticService");
                    output.println(api.getMethod("invoke",String.class).invoke(service,line));
                } catch (ReflectiveOperationException e) {
                    output.println("null");
                } finally {
                    context.ungetService(ref);
                }
            }
        } catch (Throwable t) {
            t.printStackTrace();
            throw t;
        } finally {
            main.destroy();
        }
    }
}
