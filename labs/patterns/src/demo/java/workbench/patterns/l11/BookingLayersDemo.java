package workbench.patterns.l11;

import java.time.Duration;
import java.util.concurrent.Semaphore;
import java.util.function.Supplier;
import workbench.patterns.l11.BreakerStatesDemo.Breaker;
import workbench.patterns.l11.BreakerStatesDemo.HandClock;
import workbench.patterns.l11.BreakerStatesDemo.NotPermitted;

/** The worked example: a retry around a breaker around a bulkhead around one booking. The van company is down. */
public class BookingLayersDemo {
    static final class LinesBusy extends RuntimeException { LinesBusy() { super("all lines are busy"); } }

    static <T> T limited(Semaphore lines, Supplier<T> op) {
        if (!lines.tryAcquire()) throw new LinesBusy();
        try { return op.get(); } finally { lines.release(); }
    }

    static <T> T retrying(int attempts, Supplier<T> op) {
        for (int i = 1; ; i++) {
            try {
                return op.get();
            } catch (NotPermitted | LinesBusy e) {
                throw e;                                             // a fast "no": do not ask again
            } catch (RuntimeException e) {
                if (i == attempts) throw e;                          // a lost line: ask again
            }
        }
    }

    static int vanCalls;

    static String vans() { vanCalls++; throw new IllegalStateException("line is down"); }

    public static void main(String[] args) {
        Semaphore lines = new Semaphore(20);
        Breaker breaker = new Breaker(3, Duration.ofSeconds(30), new HandClock());
        Supplier<String> book = () -> retrying(3, () -> breaker.call(() -> limited(lines, BookingLayersDemo::vans)));

        for (String customer : new String[] { "Ana", "Ben", "Carla" }) {
            try { book.get(); } catch (RuntimeException e) {
                System.out.println(customer + ": " + e.getMessage() + ", calls to the vans: " + vanCalls + ", free lines: " + lines.availablePermits());
            }
        }
    }
}
