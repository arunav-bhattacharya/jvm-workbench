// Java twin of ShareOneRun.kt with Reactor: a cold Flux runs one time for each subscriber, and
// replay(1).refCount() shares one run between the subscribers.
package workbench.coroutines.l08;

import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;
import reactor.core.Disposable;
import reactor.core.publisher.Flux;

public class ShareOneRunJava {
    static final AtomicInteger starts = new AtomicInteger();
    static final AtomicInteger reads = new AtomicInteger();

    /** A cold flux that reads the oven thermometer each 100 ms. */
    static Flux<Long> thermometer() {
        return Flux.interval(Duration.ZERO, Duration.ofMillis(100))
            .doOnSubscribe(s -> starts.incrementAndGet())
            .doOnNext(n -> reads.incrementAndGet())
            .map(n -> 180 + n);
    }

    /** Three screens subscribe to the source for 350 ms. */
    static void threeScreens(String label, Flux<Long> temperature) throws InterruptedException {
        starts.set(0);
        reads.set(0);
        List<Disposable> screens = new ArrayList<>();
        for (int i = 0; i < 3; i++) screens.add(temperature.subscribe());
        Thread.sleep(350);
        screens.forEach(Disposable::dispose);
        System.out.printf("%-22s the flux started %d time(s) and read the oven %2d times%n", label, starts.get(), reads.get());
    }

    public static void main(String[] args) throws InterruptedException {
        threeScreens("the cold flux", thermometer());
        threeScreens("replay(1).refCount()", thermometer().replay(1).refCount());
    }
}
