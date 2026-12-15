package workbench.reactive.l06;

import reactor.core.publisher.Flux;
import reactor.core.publisher.Mono;
import reactor.core.scheduler.Schedulers;

import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicInteger;

/** 1,000 blocking calls of 100 ms on boundedElastic. The limit of the scheduler decides the time. */
public class CapDemo {
    static final Set<Thread> threads = ConcurrentHashMap.newKeySet();
    static final AtomicInteger now = new AtomicInteger();
    static final AtomicInteger most = new AtomicInteger();

    static int blockingCall() {
        threads.add(Thread.currentThread());
        most.accumulateAndGet(now.incrementAndGet(), Math::max);
        try {
            Thread.sleep(100);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
        now.decrementAndGet();
        return 1;
    }

    public static void main(String[] args) {
        // Reactor reads these properties one time, when its Schedulers class loads. In production, use -D flags.
        if (args.length > 0 && args[0].equals("virtual")) {
            System.setProperty("reactor.schedulers.defaultBoundedElasticOnVirtualThreads", "true");
        }
        if (args.length > 1) {
            System.setProperty("reactor.schedulers.defaultBoundedElasticSize", args[1]);
        }
        System.out.println("boundedElastic: a limit of " + Schedulers.DEFAULT_BOUNDED_ELASTIC_SIZE
                + ", virtual threads: " + Schedulers.DEFAULT_BOUNDED_ELASTIC_ON_VIRTUAL_THREADS);

        long t0 = System.nanoTime();
        Flux.range(1, 1000)
                .flatMap(i -> Mono.fromCallable(CapDemo::blockingCall).subscribeOn(Schedulers.boundedElastic()), 1000)
                .blockLast();
        long ms = (System.nanoTime() - t0) / 1_000_000;

        Thread one = threads.iterator().next();
        System.out.println("1000 calls in " + ms + " ms, at most " + most.get() + " at one time, on " + threads.size() + " threads");
        System.out.println("one of the threads: " + (one.getName().isEmpty() ? "(no name)" : one.getName()) + ", virtual=" + one.isVirtual());
    }
}
