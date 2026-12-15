package workbench.flows.l06;

import reactor.core.publisher.Mono;

import java.time.Duration;
import java.util.concurrent.CountDownLatch;

// Closest Java equivalent: a background subscription. Reactor's timeout signals a TimeoutException, an ordinary error,
// so the error consumer of subscribe hears it with no translation.
public class SilentTimeoutJava {

    public static void main(String[] args) throws InterruptedException {
        CountDownLatch ended = new CountDownLatch(1);
        System.out.println("== a timeout in a background subscription");
        Mono.delay(Duration.ofMillis(200)).thenReturn("fresh loaf")
                .timeout(Duration.ofMillis(50))
                .doFinally(signal -> {
                    System.out.println("  doFinally: " + signal);
                    ended.countDown();
                })
                .subscribe(loaf -> System.out.println("  got " + loaf),
                        e -> System.out.println("  the error consumer heard: " + e.getClass().getName()));
        ended.await();
    }
}
