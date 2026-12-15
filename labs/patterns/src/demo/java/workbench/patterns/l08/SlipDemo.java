package workbench.patterns.l08;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/** Stored commands: a job sends them again after a crash, so the receiver must know a second copy. */
public class SlipDemo {
    static final class Slip {
        final int order, loaves;
        boolean sent;
        Slip(int order, int loaves) { this.order = order; this.loaves = loaves; }
    }

    static final class Bakery {
        private final boolean checks;
        private final Set<Integer> done = new HashSet<>();
        int baked;
        Bakery(boolean checks) { this.checks = checks; }

        void bake(int order, int loaves) {
            if (checks && !done.add(order)) {
                System.out.println("  bakery: order " + order + " is done, skip it");
                return;
            }
            baked += loaves;
            System.out.println("  bakery: bake " + loaves + " for order " + order);
        }
    }

    /** Sends each slip that has no mark, and then marks it. crash: the program stops between the two steps. */
    static void job(List<Slip> table, Bakery bakery, boolean crash) {
        for (Slip slip : table) {
            if (slip.sent) continue;
            bakery.bake(slip.order, slip.loaves);                 // 1. send
            if (crash) throw new IllegalStateException("the job stopped before the mark");
            slip.sent = true;                                     // 2. mark
        }
    }

    static void day(String name, Bakery bakery) {
        System.out.println(name);
        List<Slip> table = new ArrayList<>(List.of(new Slip(7781, 2)));   // a table in the database
        try {
            job(table, bakery, true);
        } catch (IllegalStateException e) {
            System.out.println("  " + e.getMessage());
        }
        job(table, bakery, false);                                // the job starts again
        System.out.println("  loaves: " + bakery.baked);
    }

    public static void main(String[] args) {
        day("the bakery bakes each slip", new Bakery(false));
        day("the bakery checks the order number", new Bakery(true));
    }
}
