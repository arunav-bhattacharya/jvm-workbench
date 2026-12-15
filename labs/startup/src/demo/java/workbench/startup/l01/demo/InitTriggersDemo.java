package workbench.startup.l01.demo;

import java.nio.file.Path;
import java.util.List;

/**
 * Eight ways to touch a class. A second JVM does each one to a class of its own, with a log of the class loads
 * and of the static initializers. The table shows what each way did.
 */
public class InitTriggersDemo {
    static class A { static { tick(); } }
    static class B { static { tick(); } }
    static class C { static { tick(); } }
    static class D { static { tick(); } static final String VERSION = "v1"; }
    static class E { static { tick(); } static String version() { return "v1"; } }
    static class F { static { tick(); } static String version = "v1"; }
    static class G { static { tick(); } }
    static class H { static { tick(); } }
    static class SubH extends H { static { tick(); } }

    static int initialized;
    static void tick() { initialized++; }

    static final List<String> USES = List.of(
            "A  A a = null", "B  B.class", "C  new C[3]", "D  D.VERSION, a constant",
            "E  E.version()", "F  F.version, a field", "G  new G()", "H  new SubH()");

    /** The eight uses, in the order of the list. */
    static void use() {
        A a = null;
        Class<?> b = B.class;
        C[] c = new C[3];
        String d = D.VERSION;
        String e = E.version();
        String f = F.version;
        G g = new G();
        SubH h = new SubH();
    }

    public static void main(String[] args) throws Exception {
        if (args.length > 0) { use(); return; }
        String java = Path.of(System.getProperty("java.home"), "bin", "java").toString();
        String self = InitTriggersDemo.class.getName();
        Process child = new ProcessBuilder(java, "-Xlog:class+load,class+init", "-cp", System.getProperty("java.class.path"), self, "use")
                .redirectErrorStream(true).start();
        List<String> log = child.inputReader().lines().toList();
        System.out.printf("%-30s %-8s %s%n", "use", "loaded", "static code ran");
        for (String use : USES) {
            String name = self + "$" + use.charAt(0);
            boolean loaded = log.stream().anyMatch(l -> l.contains(name + " source:"));
            boolean ran = log.stream().anyMatch(l -> l.contains("Initializing '" + name.replace('.', '/') + "'"));
            System.out.printf("%-30s %-8s %s%n", use, loaded ? "yes" : "no", ran ? "yes" : "no");
        }
    }
}
