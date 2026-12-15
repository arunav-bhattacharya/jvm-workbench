package workbench.concurrency.l11;

import java.util.HashMap;
import java.util.Map;
import java.util.Objects;
import java.util.concurrent.ConcurrentHashMap;

/**
 * The price list of a shop. A refresher thread moves all four prices to one new version, again and again,
 * while main reads all four prices for one second. A read that sees two versions saw half of a refresh.
 */
public class SnapshotSwap {
    static final String[] ITEMS = {"bread", "milk", "eggs", "apples"};

    // 1. one shared map, changed in place (each put is thread-safe)
    static final Map<String, Long> live = new ConcurrentHashMap<>();
    // 2. an immutable map in a volatile field, replaced in one write
    static volatile Map<String, Long> snapshot = Map.of();

    static volatile boolean done;
    static volatile long published;

    public static void main(String[] args) throws InterruptedException {
        Thread refresher = new Thread(() -> {
            long version = 1;
            for (; !done; version++) {
                for (String p : ITEMS) live.put(p, version);          // four puts: a reader can see a mix
                Map<String, Long> fresh = new HashMap<>();
                for (String p : ITEMS) fresh.put(p, version);
                snapshot = Map.copyOf(fresh);                         // build the full map, then one write
            }
            published = version - 1;
        });
        refresher.start();

        long mixedLive = 0, mixedSnapshot = 0, reads = 0;
        long end = System.nanoTime() + 1_000_000_000L;
        while (System.nanoTime() < end) {
            reads++;
            if (mixed(live)) mixedLive++;
            if (mixed(snapshot)) mixedSnapshot++;                     // one read of the field: one version
        }
        done = true;
        refresher.join();
        System.out.printf("reads of all four prices: %,d%n", reads);
        System.out.printf("  one map, changed in place:      %,d reads saw two versions%n", mixedLive);
        System.out.printf("  immutable map, one write:       %,d reads saw two versions%n", mixedSnapshot);
        System.out.printf("new immutable maps in one second: %,d%n", published);
    }

    static boolean mixed(Map<String, Long> prices) {
        Long first = prices.get(ITEMS[0]);
        for (String p : ITEMS) if (!Objects.equals(prices.get(p), first)) return true;
        return false;
    }
}
