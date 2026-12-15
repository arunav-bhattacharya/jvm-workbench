package workbench.memory.l03;

import java.lang.ref.Reference;
import java.lang.ref.WeakReference;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;

/** Three listeners behind weak references. One goes at the first collection. */
public class WeakListenerDemo {
    static final List<WeakReference<Consumer<String>>> LISTENERS = new ArrayList<>();

    static void register(Consumer<String> listener) { LISTENERS.add(new WeakReference<>(listener)); }

    static void print(String when) {
        var alive = new ArrayList<String>();
        for (var ref : LISTENERS) alive.add(ref.get() != null ? "there" : "gone");
        System.out.println(when + " " + alive);
    }

    public static void main(String[] args) throws InterruptedException {
        List<String> seen = new ArrayList<>();
        Consumer<String> held = photo -> seen.add(photo);
        register(held);                                            // 1: the owner keeps a reference
        register(photo -> seen.add(photo));                        // 2: it uses `seen`, and nobody keeps it
        register(photo -> System.out.println(photo));              // 3: it uses no variable, and nobody keeps it
        print("before:");
        for (int i = 0; i < 5; i++) { System.gc(); Thread.sleep(20); }   // demo only: ask for a few GCs
        print("after: ");
        Reference.reachabilityFence(held);
    }
}
