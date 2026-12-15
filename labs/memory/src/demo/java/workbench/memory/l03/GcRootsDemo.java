package workbench.memory.l03;

import java.lang.ref.Reference;
import java.lang.ref.WeakReference;

/** The GC keeps what a root can reach. Three albums that refer to each other go, when no root leads to them. */
public class GcRootsDemo {
    static class Album {
        final String name;
        Album next;                                                // a reference to another album
        Album(String name) { this.name = name; }
    }

    static Album front;                                            // a static field is a root

    public static void main(String[] args) throws InterruptedException {
        front = new Album("front");
        front.next = new Album("holiday");                         // reachable through the static field
        Album open = new Album("open");                            // a local variable of a live thread is a root

        Album a = new Album("ring 1"), b = new Album("ring 2"), c = new Album("ring 3");
        a.next = b;
        b.next = c;
        c.next = a;                                                // the ring: each album has a reference to it
        var probes = new Object[][] {
                {"static field", new WeakReference<>(front)}, {"through the static field", new WeakReference<>(front.next)},
                {"local variable", new WeakReference<>(open)}, {"ring of three", new WeakReference<>(a)}};
        a = b = c = null;                                          // no root leads to the ring now
        for (int i = 0; i < 5; i++) { System.gc(); Thread.sleep(20); }   // demo only: ask for a few GCs

        for (Object[] p : probes) {
            System.out.printf("%-26s %s%n", p[0], ((WeakReference<?>) p[1]).get() != null ? "kept" : "collected");
        }
        Reference.reachabilityFence(open);                         // `open` is in use until this line
    }
}
