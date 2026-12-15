package workbench.bytecode.l07;

import net.bytebuddy.agent.ByteBuddyAgent;

import java.lang.instrument.ClassFileTransformer;
import java.lang.instrument.Instrumentation;
import java.security.ProtectionDomain;

/** A transformer that comes after the class: it sees nothing until retransformClasses asks for the class again. */
public class LateTransformerDemo {
    static class SeatMap {
        int free() { return 42; }
    }

    static class Watcher implements ClassFileTransformer {
        private final String name;
        Watcher(String name) { this.name = name; }

        @Override
        public byte[] transform(ClassLoader loader, String className, Class<?> redefined, ProtectionDomain domain, byte[] bytes) {
            if (className != null && className.endsWith("$SeatMap")) {
                System.out.println("  " + name + " sees SeatMap, " + bytes.length + " bytes, loaded before: " + (redefined != null));
            }
            return null;
        }
    }

    public static void main(String[] args) throws Exception {
        System.out.println("SeatMap is loaded: " + new SeatMap().free());
        Instrumentation inst = ByteBuddyAgent.install();

        inst.addTransformer(new Watcher("watcher 1"));
        System.out.println("after addTransformer: " + new SeatMap().free());

        inst.addTransformer(new Watcher("watcher 2"), true);     // true: it can retransform
        inst.retransformClasses(SeatMap.class);
        System.out.println("after retransformClasses: " + new SeatMap().free());
    }
}
