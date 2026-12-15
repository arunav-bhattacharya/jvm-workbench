package workbench.memory.l01;

import org.openjdk.jol.vm.VM;
import workbench.memory.Jvm;

import java.util.Arrays;

/** Prints the mark word of one object: new, after a call of identityHashCode, and inside a synchronized block. */
public class MarkWordDemo {
    static void show(String when, Object o) {
        System.out.printf("%-24s 0x%016x%n", when, VM.current().getLong(o, 0));     // the first 8 bytes of the object
    }

    public static void main(String[] args) {
        if (args.length > 0) {                                   // flags given: run in a JVM that has them
            Jvm.run(Arrays.asList(args), MarkWordDemo.class.getName());
            return;
        }
        System.setProperty("jol.skipHotspotSAAttach", "true");   // see LayoutDemo
        Object box = new Object();
        show("new", box);
        System.out.printf("identityHashCode         0x%x%n", System.identityHashCode(box));
        show("after the hash", box);
        synchronized (box) {
            show("inside synchronized", box);
        }
        show("after synchronized", box);
    }
}
