package workbench.jmm.l05;

/**
 * Two threads ask a double-checked lazy for one card table at the same moment, 2,097,152 times in each round.
 * Counts the callers that got a table with a field that still had its default value.
 * One lazy keeps the table in a plain field, and the other keeps it in a volatile field.
 */
public class BrokenDclDemo {
    static final class IssuerTable {
        int rows; String firstIssuer;                 // plain fields, not final
        IssuerTable() { rows = 3; firstIssuer = "Northwind Bank"; }
    }

    static final class PlainLazy {
        private IssuerTable table;                    // broken: a plain field

        IssuerTable get() {
            if (table == null) {                      // first check, no lock
                synchronized (this) {
                    if (table == null) {              // second check, under the lock
                        table = new IssuerTable();
                    }
                }
            }
            return table;                             // a plain read on the fast path
        }
    }

    static final class VolatileLazy {
        private volatile IssuerTable table;           // correct: a volatile field

        IssuerTable get() {
            IssuerTable t = table;                    // fast path: one volatile read
            if (t != null) return t;
            synchronized (this) {
                t = table;
                if (t == null) {
                    t = new IssuerTable();
                    table = t;                        // a volatile write publishes the complete table
                }
                return t;
            }
        }
    }

    interface Lazy { IssuerTable get(); }

    static final int TABLES = 1 << 21;                // 2,097,152 tables in each round
    static volatile int go;                           // thread A writes it before each call, and thread B waits for it
    static volatile String example;                   // the first half-built table that a caller got

    public static void main(String[] args) throws InterruptedException {
        for (int round = 1; round <= 5; round++) {
            Lazy[] plain = new Lazy[TABLES], safe = new Lazy[TABLES];
            for (int i = 0; i < TABLES; i++) {
                PlainLazy p = new PlainLazy();
                VolatileLazy v = new VolatileLazy();
                plain[i] = p::get;
                safe[i] = v::get;
            }
            System.out.printf("round %d: half-built tables  plain field: %,5d   volatile field: %d%n", round, race(plain), race(safe));
        }
        System.out.printf("each round: %,d tables, and two threads ask for each table at the same moment%n", TABLES);
        System.out.println("one half-built table: " + (example == null ? "none in this launch" : example));
    }

    static int race(Lazy[] lazies) throws InterruptedException {
        int[] halfBuilt = new int[2];
        go = -1;
        Thread a = new Thread(() -> {
            int n = 0;
            for (int i = 0; i < TABLES; i++) {
                go = i;                                        // release thread B for table i
                if (!complete(lazies[i].get())) n++;
            }
            halfBuilt[0] = n;
        }, "caller-a");
        Thread b = new Thread(() -> {
            int n = 0;
            for (int i = 0; i < TABLES; i++) {
                while (go < i) Thread.onSpinWait();            // wait until thread A starts on table i
                if (!complete(lazies[i].get())) n++;
            }
            halfBuilt[1] = n;
        }, "caller-b");
        b.start(); a.start();
        a.join(); b.join();
        return halfBuilt[0] + halfBuilt[1];
    }

    static boolean complete(IssuerTable t) {
        String issuer = t.firstIssuer;
        int rows = t.rows;
        if (issuer != null && rows == 3) return true;
        if (example == null) example = "rows=" + rows + " firstIssuer=" + issuer;
        return false;
    }
}
