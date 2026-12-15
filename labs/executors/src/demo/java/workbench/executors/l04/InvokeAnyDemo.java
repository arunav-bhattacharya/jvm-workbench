package workbench.executors.l04;

import java.util.List;
import java.util.concurrent.Callable;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;

/** Three services for one exchange rate: invokeAny takes the first success, invokeAll waits with a time limit. */
public class InvokeAnyDemo {
    static volatile long t0;

    static long ms() {
        return (System.nanoTime() - t0) / 1_000_000;
    }

    static Callable<String> service(String name, long millis, boolean fails) {
        return () -> {
            try {
                Thread.sleep(millis);
            } catch (InterruptedException e) {
                System.out.println("  " + name + ": interrupted after " + ms() + " ms");
                throw e;
            }
            if (fails) {
                System.out.println("  " + name + ": failed after " + ms() + " ms");
                throw new IllegalStateException(name + " is down");
            }
            System.out.println("  " + name + ": answered after " + ms() + " ms");
            return name + " EUR/USD 1.0842";
        };
    }

    public static void main(String[] args) throws Exception {
        List<String> names = List.of("alpha", "beta", "gamma");
        List<Callable<String>> services = List.of(
                service("alpha", 300, false),
                service("beta", 100, true),       // the fastest, and it fails
                service("gamma", 200, false));
        try (ExecutorService pool = Executors.newFixedThreadPool(3)) {
            t0 = System.nanoTime();
            String first = pool.invokeAny(services);
            System.out.println("invokeAny returned after " + ms() + " ms: " + first);
            Thread.sleep(50);

            t0 = System.nanoTime();
            List<Future<String>> all = pool.invokeAll(services, 250, TimeUnit.MILLISECONDS);
            System.out.println("invokeAll with a limit of 250 ms returned after " + ms() + " ms:");
            for (int i = 0; i < all.size(); i++) {
                Future<String> f = all.get(i);
                System.out.println("  " + names.get(i) + ": " + f.state() + switch (f.state()) {
                    case SUCCESS -> ", " + f.resultNow();
                    case FAILED -> ", " + f.exceptionNow().getMessage();
                    default -> "";
                });
            }
        }
    }
}
