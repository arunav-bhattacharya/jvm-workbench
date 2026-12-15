package workbench.functional.l03.demo;

import java.io.IOException;
import java.util.concurrent.Callable;
import java.util.function.Supplier;

/** Java twin of Retry.kt. The work comes in as a Supplier<T>. */
public class RetryJava {

    /** A fake recipe site. It has a timeout on the first calls, and then it answers. */
    static final class FlakySite {
        private int failuresLeft;
        int calls = 0;
        FlakySite(int failuresLeft) { this.failuresLeft = failuresLeft; }

        String fetch(String recipe) {
            calls++;
            if (failuresLeft-- > 0) throw new IllegalStateException("site timeout on call " + calls);
            return "page:" + recipe;
        }
    }

    /** The wrong form: `page` is a value. The fetch runs before this method starts. */
    static String retryValue(int times, String page) {
        System.out.println("  the loop starts, with " + times + " tries");
        return page;
    }

    /** The work comes in as a function. The loop decides when to call it, and how many times. */
    static <T> T retry(int times, Supplier<T> block) {
        RuntimeException last = null;
        for (int attempt = 1; attempt <= times; attempt++) {
            try {
                return block.get();
            } catch (RuntimeException e) {
                last = e;
                System.out.println("  attempt " + attempt + " failed: " + e.getMessage());
            }
        }
        throw new IllegalStateException("gave up after " + times + " attempts", last);
    }

    /** A method that has a checked exception, as file and network code does. */
    static String readCard(String name) throws IOException {
        throw new IOException("no card: " + name);
    }

    // Wrong line: the `get` of a Supplier has no `throws`.
    // static String wrong() { return retry(3, () -> readCard("soup")); }

    /** For work with a checked exception, use a Callable, and write `throws Exception`. */
    static <T> T retryCallable(int times, Callable<T> block) throws Exception {
        Exception last = null;
        for (int attempt = 1; attempt <= times; attempt++) {
            try { return block.call(); } catch (Exception e) { last = e; }
        }
        throw new IllegalStateException("gave up after " + times + " attempts", last);
    }

    /** Runs the work one time, prints the time, and returns the result of the work. */
    static <T> T timed(String label, Supplier<T> block) {
        long start = System.nanoTime();
        try {
            return block.get();
        } finally {
            System.out.printf("  %s took %.2f ms%n", label, (System.nanoTime() - start) / 1e6);
        }
    }

    public static void main(String[] args) {
        FlakySite first = new FlakySite(2);
        try {
            retryValue(3, first.fetch("pancakes"));
        } catch (IllegalStateException e) {
            System.out.println("retryValue: " + e.getMessage() + ", calls: " + first.calls);
        }

        FlakySite site = new FlakySite(2);
        String page = timed("fetch with retry", () -> retry(3, () -> site.fetch("pancakes")));
        System.out.println("retry: " + page + ", calls: " + site.calls);

        FlakySite down = new FlakySite(5);
        try {
            retry(3, () -> down.fetch("waffles"));
        } catch (IllegalStateException e) {
            System.out.println("retry: " + e.getMessage() + ", cause: " + e.getCause().getMessage());
        }

        // The limit: the work runs again in full, with its side effects.
        int[] eggsTaken = {0};
        retry(3, () -> {
            eggsTaken[0]++;
            if (eggsTaken[0] == 1) throw new IllegalStateException("the egg fell");
            return eggsTaken[0];
        });
        System.out.println("eggs taken for one egg: " + eggsTaken[0]);

        try {
            retryCallable(2, () -> readCard("soup"));
        } catch (Exception e) {
            System.out.println("retryCallable: " + e.getMessage() + ", cause: " + e.getCause().getMessage());
        }
    }
}
