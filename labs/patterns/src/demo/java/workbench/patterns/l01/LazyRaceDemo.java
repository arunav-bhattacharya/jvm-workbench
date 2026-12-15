package workbench.patterns.l01;

import java.util.Collections;
import java.util.IdentityHashMap;
import java.util.Set;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.Supplier;

/**
 * Eight threads ask for a "singleton" at the same moment. How many get built?
 * With the argument `fast` the load takes no time, and the racy getter gets 1,000 rounds.
 */
public class LazyRaceDemo {
    static final AtomicInteger built = new AtomicInteger();
    static int loadMillis = 20;        // a slow load: reading the price file

    static final class PriceList {
        PriceList() {
            built.incrementAndGet();
            if (loadMillis == 0) return;
            try { Thread.sleep(loadMillis); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
        }
    }

    // broken: check-then-act on a plain static field
    static PriceList racy;
    static PriceList racyGet() {
        if (racy == null) racy = new PriceList();
        return racy;
    }

    // initialization-on-demand holder: the JVM runs Holder's static init once, under its class-init lock
    static final class Holder { static final PriceList INSTANCE = new PriceList(); }
    static PriceList holderGet() { return Holder.INSTANCE; }

    public static void main(String[] args) throws InterruptedException {
        if (args.length > 0 && args[0].equals("fast")) {
            fastRounds(1_000);
            return;
        }
        report("racy check-then-act", LazyRaceDemo::racyGet);
        report("holder idiom       ", LazyRaceDemo::holderGet);
    }

    static void report(String name, Supplier<PriceList> get) throws InterruptedException {
        int seen = race(get);
        System.out.printf("%s: constructor ran %d time(s), callers saw %d instance(s)%n", name, built.get(), seen);
    }

    static void fastRounds(int rounds) throws InterruptedException {
        loadMillis = 0;
        int wrong = 0;
        for (int i = 0; i < rounds; i++) {
            racy = null;
            race(LazyRaceDemo::racyGet);
            if (built.get() > 1) wrong++;
        }
        System.out.printf("racy, a load of 0 ms: %,d of %,d rounds built more than one price list%n", wrong, rounds);
    }

    /** Eight threads call get() together. Returns how many different objects they got. */
    static int race(Supplier<PriceList> get) throws InterruptedException {
        built.set(0);
        Set<Object> seen = Collections.synchronizedSet(Collections.newSetFromMap(new IdentityHashMap<>()));
        CountDownLatch go = new CountDownLatch(1);
        Thread[] ts = new Thread[8];
        for (int i = 0; i < ts.length; i++) {
            ts[i] = new Thread(() -> {
                try { go.await(); } catch (InterruptedException e) { return; }
                seen.add(get.get());
            });
            ts[i].start();
        }
        go.countDown();
        for (Thread t : ts) t.join();
        return seen.size();
    }
}
