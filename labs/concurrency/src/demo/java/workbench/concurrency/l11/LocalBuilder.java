package workbench.concurrency.l11;

import java.util.concurrent.atomic.AtomicInteger;

/**
 * Eight threads each make 100,000 receipt lines such as "bread;250".
 * First with one StringBuilder in a static field, then with a new StringBuilder in a local variable.
 */
public class LocalBuilder {
    static final StringBuilder SHARED = new StringBuilder();

    static String sharedLine(String item, int cents) {
        SHARED.setLength(0);                                           // all eight threads use this one builder
        SHARED.append(item).append(';').append(cents);
        return SHARED.toString();
    }

    static String localLine(String item, int cents) {
        StringBuilder sb = new StringBuilder();                        // on the stack of this thread only
        sb.append(item).append(';').append(cents);
        return sb.toString();                                          // only the immutable String leaves
    }

    public static void main(String[] args) throws InterruptedException {
        run("one shared builder", true);
        run("a local builder   ", false);
    }

    static void run(String name, boolean shared) throws InterruptedException {
        AtomicInteger wrong = new AtomicInteger(), threw = new AtomicInteger();
        Thread[] tills = new Thread[8];
        for (int t = 0; t < tills.length; t++) {
            String item = "item" + t;
            tills[t] = new Thread(() -> {
                for (int cents = 0; cents < 100_000; cents++) {
                    try {
                        String line = shared ? sharedLine(item, cents) : localLine(item, cents);
                        if (!line.equals(item + ";" + cents)) wrong.incrementAndGet();
                    } catch (RuntimeException e) {
                        threw.incrementAndGet();                       // a builder that two threads change can throw
                    }
                }
            });
            tills[t].start();
        }
        for (Thread t : tills) t.join();
        System.out.printf("%s: 800,000 lines, %,d wrong, %,d exceptions%n", name, wrong.get(), threw.get());
    }
}
