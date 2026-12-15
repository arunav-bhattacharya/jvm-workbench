package workbench.reactive.l01;

import reactor.core.publisher.Flux;
import reactor.core.publisher.Mono;

import java.time.Duration;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/** 1,000 calls that each wait 120 ms, in three ways: a pool of 200 threads, virtual threads, Reactor timers. */
public class WaitingCallsDemo {
    static final int CALLS = 1_000;
    static final int POOL = 200;
    static final Duration WAIT = Duration.ofMillis(120);

    public static void main(String[] args) throws Exception {
        Mono.delay(Duration.ofMillis(1)).block();              // load the Reactor classes before the first timing

        long t0 = System.nanoTime();
        try (ExecutorService pool = Executors.newFixedThreadPool(POOL)) {
            for (int i = 0; i < CALLS; i++) pool.execute(WaitingCallsDemo::blockingCall);
        }                                                      // close() waits for all tasks
        report(POOL + " platform threads, each call blocks", t0, "");

        t0 = System.nanoTime();
        try (ExecutorService perCall = Executors.newVirtualThreadPerTaskExecutor()) {
            for (int i = 0; i < CALLS; i++) perCall.execute(WaitingCallsDemo::blockingCall);
        }
        report("1 virtual thread for each call, each call blocks", t0, "");

        Set<String> threads = ConcurrentHashMap.newKeySet();
        t0 = System.nanoTime();
        Flux.range(0, CALLS)
                .flatMap(i -> Mono.delay(WAIT)                 // a timer: no thread waits for it
                        .doOnNext(tick -> threads.add(Thread.currentThread().getName())), CALLS)
                .blockLast();
        report("Reactor Mono.delay, no call blocks", t0, " (the timers ran on " + threads.size() + " threads)");
    }

    // stands in for a call to a slow service: the thread waits 120 ms for the answer
    static void blockingCall() {
        try {
            Thread.sleep(WAIT);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }

    static void report(String name, long t0, String note) {
        System.out.printf("%-49s %,5d ms%s%n", name + ":", (System.nanoTime() - t0) / 1_000_000, note);
    }
}
