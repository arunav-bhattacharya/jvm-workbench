package workbench.functional.l01.demo;

import java.time.Clock;
import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;

/** Java twin of CoreAndShell.kt: a pure core with the rule, and a thin shell that reads and writes. */
public class CoreAndShellJava {

    record Bag(int sizeGrams, int leftGrams, LocalDate bestBefore) {}

    // The globals that the shell reads and writes.
    static Bag flour = new Bag(1_000, 700, LocalDate.of(2026, 3, 31));
    static final List<String> shoppingList = new ArrayList<>();

    /** The core. Each input is a parameter, and the return value is the only output. */
    static int gramsToBuy(int neededGrams, Bag bag, LocalDate today) {
        int usable = today.isAfter(bag.bestBefore()) ? 0 : bag.leftGrams();
        int missing = Math.max(neededGrams - usable, 0);
        int bags = (missing + bag.sizeGrams() - 1) / bag.sizeGrams();     // round up to whole bags
        return bags * bag.sizeGrams();
    }

    /** Also the core: it decides the text of the line. It does not write the line. */
    static String shoppingLine(String ingredient, int grams, LocalDate today) {
        return today + ": buy " + grams + " g " + ingredient;
    }

    /** The shell: read the inputs, call the core, do the effect. It has no `if` and no arithmetic. */
    static int flourToBuy(int neededGrams, Clock clock) {
        Bag bag = flour;                                                  // 1. read the inputs
        LocalDate today = LocalDate.now(clock);
        int grams = gramsToBuy(neededGrams, bag, today);                  // 2. decide
        shoppingList.add(shoppingLine("flour", grams, today));            // 3. do the effect
        return grams;
    }

    static Clock clockOn(String date) {
        return Clock.fixed(Instant.parse(date + "T10:00:00Z"), ZoneOffset.UTC);
    }

    public static void main(String[] args) throws InterruptedException {
        Bag bag = new Bag(1_000, 700, LocalDate.of(2026, 3, 31));
        LocalDate march31 = LocalDate.of(2026, 3, 31);
        LocalDate april1 = LocalDate.of(2026, 4, 1);

        // The core, with plain values: no clock, no cupboard, no list.
        System.out.println("gramsToBuy(1500, bag, 2026-03-31) = " + gramsToBuy(1_500, bag, march31));
        System.out.println("gramsToBuy(1500, bag, 2026-04-01) = " + gramsToBuy(1_500, bag, april1));
        System.out.println("gramsToBuy(1700, bag, 2026-03-31) = " + gramsToBuy(1_700, bag, march31));
        System.out.println("gramsToBuy(500, bag, 2026-03-31)  = " + gramsToBuy(500, bag, march31));

        // The core on 8 threads at the same time. No lock: the calls share nothing that changes.
        AtomicInteger wrong = new AtomicInteger();
        List<Thread> threads = new ArrayList<>();
        for (int t = 0; t < 8; t++) {
            threads.add(new Thread(() -> {
                for (int i = 0; i < 100_000; i++) if (gramsToBuy(1_500, bag, april1) != 2_000) wrong.incrementAndGet();
            }));
        }
        for (Thread t : threads) t.start();
        for (Thread t : threads) t.join();
        System.out.println("8 threads, 100000 calls each: " + wrong.get() + " wrong answers");
        System.out.println("lines on the shopping list after the calls of the core: " + shoppingList.size());

        // The shell, one time, with a fixed clock.
        System.out.println("flourToBuy(1500, clockOn(\"2026-04-01\")) = " + flourToBuy(1_500, clockOn("2026-04-01")));
        System.out.println("shopping list: " + shoppingList);
    }
}
