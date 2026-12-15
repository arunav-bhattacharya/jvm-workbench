package workbench.reactive.l06;

import reactor.core.publisher.Flux;
import reactor.core.publisher.Mono;
import reactor.core.scheduler.Scheduler;
import reactor.core.scheduler.Schedulers;

import java.time.Duration;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;

/** The sizes of parallel and boundedElastic, and what blocking calls do to each of them. */
public class SchedulersDemo {
    static final Set<Thread> threads = ConcurrentHashMap.newKeySet();

    // a blocking call: it holds its thread for the full time
    static int blockingCall(int ms) {
        threads.add(Thread.currentThread());
        try {
            Thread.sleep(ms);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
        return 1;
    }

    static void run(String name, int calls, Scheduler scheduler) {
        threads.clear();
        long t0 = System.nanoTime();
        Flux.range(1, calls)
                .flatMap(i -> Mono.fromCallable(() -> blockingCall(100)).subscribeOn(scheduler), calls)
                .blockLast();
        System.out.printf("  %-16s %d calls in %3d ms on %d threads%n", name, calls,
                (System.nanoTime() - t0) / 1_000_000, threads.size());
    }

    static void timer(String state) {
        long t0 = System.nanoTime();
        Mono.delay(Duration.ofMillis(10)).block();                  // Mono.delay uses a thread of parallel
        System.out.printf("  %-22s the timer came after %3d ms%n", state, (System.nanoTime() - t0) / 1_000_000);
    }

    public static void main(String[] args) throws InterruptedException {
        int cores = Runtime.getRuntime().availableProcessors();
        System.out.println("1. the sizes on this computer (" + cores + " cores)");
        System.out.println("  parallel         " + Schedulers.DEFAULT_POOL_SIZE + " threads");
        System.out.println("  boundedElastic   at most " + Schedulers.DEFAULT_BOUNDED_ELASTIC_SIZE + " threads, then a queue of "
                + Schedulers.DEFAULT_BOUNDED_ELASTIC_QUEUESIZE + " tasks");

        int calls = 2 * cores;
        System.out.println("2. " + calls + " blocking calls of 100 ms");
        run("parallel", calls, Schedulers.parallel());
        run("boundedElastic", calls, Schedulers.boundedElastic());

        System.out.println("3. a timer of 10 ms");
        timer("parallel is free:");
        Flux.range(1, cores)
                .flatMap(i -> Mono.fromCallable(() -> blockingCall(200)).subscribeOn(Schedulers.parallel()), cores)
                .subscribe();                                       // each thread of parallel now waits for 200 ms
        Thread.sleep(20);
        timer("parallel is blocked:");
    }
}
