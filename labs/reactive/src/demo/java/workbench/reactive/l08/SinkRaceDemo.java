package workbench.reactive.l08;

import reactor.core.publisher.Sinks;

import java.time.Duration;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicIntegerArray;
import java.util.concurrent.atomic.AtomicReference;

/** Eight till threads ring one bell 10,000 times each. How many of the 80,000 orders arrive? */
public class SinkRaceDemo {
    interface Ring {
        Sinks.EmitResult ring(Sinks.Many<Integer> bell, int order);
    }

    static void race(String title, Ring ring) throws InterruptedException {
        Sinks.Many<Integer> bell = Sinks.many().multicast().directBestEffort();
        AtomicInteger arrived = new AtomicInteger();
        bell.asFlux().subscribe(order -> arrived.incrementAndGet());

        AtomicIntegerArray results = new AtomicIntegerArray(Sinks.EmitResult.values().length);
        AtomicInteger stopped = new AtomicInteger();
        AtomicReference<RuntimeException> firstError = new AtomicReference<>();
        CountDownLatch go = new CountDownLatch(1);
        Thread[] tills = new Thread[8];
        for (int t = 0; t < tills.length; t++) {
            tills[t] = new Thread(() -> {
                try {
                    go.await();
                    for (int order = 0; order < 10_000; order++) {
                        results.incrementAndGet(ring.ring(bell, order).ordinal());
                    }
                } catch (InterruptedException e) {
                    Thread.currentThread().interrupt();
                } catch (RuntimeException e) {
                    stopped.incrementAndGet();                // emitNext threw an exception
                    firstError.compareAndSet(null, e);
                }
            });
            tills[t].start();
        }
        go.countDown();
        for (Thread till : tills) till.join();

        System.out.printf("%-40s %,6d of 80,000 orders arrived%n", title, arrived.get());
        StringBuilder line = new StringBuilder();
        for (Sinks.EmitResult result : Sinks.EmitResult.values()) {
            if (results.get(result.ordinal()) > 0) {
                line.append(String.format("%s %,d  ", result, results.get(result.ordinal())));
            }
        }
        System.out.println("   results: " + line.toString().strip());
        if (stopped.get() > 0) {
            System.out.println("   " + stopped.get() + " of 8 threads stopped with " + firstError.get());
        }
    }

    // the safe call: a new handler for each call tries again, for at most 1 second
    static Sinks.EmitResult ringSafely(Sinks.Many<Integer> bell, int order) {
        bell.emitNext(order, Sinks.EmitFailureHandler.busyLooping(Duration.ofSeconds(1)));
        return Sinks.EmitResult.OK;
    }

    public static void main(String[] args) throws InterruptedException {
        race("1. tryEmitNext", (bell, order) -> bell.tryEmitNext(order));
        race("2. emitNext with busyLooping", SinkRaceDemo::ringSafely);
        race("3. tryEmitNext in a synchronized block", (bell, order) -> {
            synchronized (bell) {
                return bell.tryEmitNext(order);
            }
        });
        race("4. emitNext with FAIL_FAST", (bell, order) -> {
            bell.emitNext(order, Sinks.EmitFailureHandler.FAIL_FAST);
            return Sinks.EmitResult.OK;
        });
    }
}
