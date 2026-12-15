package workbench.startup.l04.demo;

import java.lang.ref.WeakReference;
import java.util.ArrayList;
import java.util.List;

/**
 * A context that holds its hooks with weak references, as the global context of CRaC does. One pool keeps its hook in a
 * field, and the other one does not. Then a garbage collection runs, and the context calls the hooks.
 */
public class WeakHookDemo {
    interface Resource { void beforeCheckpoint(); }

    static final List<WeakReference<Resource>> context = new ArrayList<>();

    static class PoolWithField {
        boolean open = true;
        private final Resource hook = new Resource() {
            @Override public void beforeCheckpoint() { open = false; }
        };
        PoolWithField() { context.add(new WeakReference<>(hook)); }
    }

    static class PoolWithNoField {
        boolean open = true;
        PoolWithNoField() {
            context.add(new WeakReference<>(new Resource() {
                @Override public void beforeCheckpoint() { open = false; }
            }));
        }
    }

    public static void main(String[] args) {
        PoolWithField a = new PoolWithField();
        PoolWithNoField b = new PoolWithNoField();
        System.out.println("hooks in the context:           " + hooks().size());
        System.gc();
        System.out.println("hooks after a collection:       " + hooks().size());
        hooks().forEach(Resource::beforeCheckpoint);
        System.out.println("pool with the hook in a field:  " + (a.open ? "still open" : "closed"));
        System.out.println("pool with no field:             " + (b.open ? "still open" : "closed"));
    }

    static List<Resource> hooks() { return context.stream().map(WeakReference::get).filter(h -> h != null).toList(); }
}
