// Java equivalent of SharedFlowEvents.kt with Reactor sinks: a multicast sink with a bounded
// buffer refuses values when a slow subscriber can't keep up (FAIL_OVERFLOW instead of false),
// and a replay sink keeps the last N values for late subscribers. Reactor sizes small buffers up
// to its own minimum, so this twin sends 20 events instead of 5 to fill one.
package workbench.coroutines.l08;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import reactor.core.Disposable;
import reactor.core.publisher.Sinks;
import reactor.core.scheduler.Schedulers;

public class SharedFlowEventsJava {
    static void tryTwenty(String label, Sinks.Many<String> events) throws InterruptedException {
        List<String> received = new CopyOnWriteArrayList<>();
        Disposable listener = events.asFlux()
            .publishOn(Schedulers.single(), 1)
            .subscribe(e -> { sleep(50); received.add(e); }); // writing each ring in the log takes 50 ms
        List<Sinks.EmitResult> results = new ArrayList<>();
        for (int i = 1; i <= 20; i++) results.add(events.tryEmitNext("e" + i));
        Thread.sleep(1_200);
        listener.dispose();
        long ok = results.stream().filter(r -> r == Sinks.EmitResult.OK).count();
        System.out.printf("%-26s tryEmitNext OK: %2d, FAIL_OVERFLOW: %2d  received %2d events%n", label, ok, results.size() - ok, received.size());
    }

    /** emitNext with a handler that tries again after an overflow: the emitter waits, as emit does in Kotlin. */
    static void emitTwenty(String label, Sinks.Many<String> events) throws InterruptedException {
        List<String> received = new CopyOnWriteArrayList<>();
        Disposable listener = events.asFlux()
            .publishOn(Schedulers.single(), 1)
            .subscribe(e -> { sleep(50); received.add(e); });
        long before = System.nanoTime();
        for (int i = 1; i <= 20; i++) events.emitNext("e" + i, (signal, result) -> {
            if (result != Sinks.EmitResult.FAIL_OVERFLOW) return false;
            java.util.concurrent.locks.LockSupport.parkNanos(1_000_000);   // wait 1 ms, then try again
            return true;
        });
        long waited = (System.nanoTime() - before) / 1_000_000;
        Thread.sleep(1_200);
        listener.dispose();
        System.out.printf("%-26s emitNext with a retry: the emitter waited %d ms  received %2d events%n", label, waited, received.size());
    }

    public static void main(String[] args) throws InterruptedException {
        if (args.length > 0 && args[0].equals("emit")) {
            emitTwenty("multicast, buffer of 2", Sinks.many().multicast().onBackpressureBuffer(2, false));
            return;
        }
        tryTwenty("multicast, buffer of 2", Sinks.many().multicast().onBackpressureBuffer(2, false));
        tryTwenty("multicast, buffer of 64", Sinks.many().multicast().onBackpressureBuffer(64, false));

        Sinks.Many<String> replayed = Sinks.many().replay().limit(2);
        for (int i = 1; i <= 5; i++) replayed.tryEmitNext("e" + i); // no subscribers yet
        List<String> late = new ArrayList<>();
        replayed.asFlux().subscribe(late::add).dispose();
        System.out.println("a late subscriber to replay().limit(2) first gets: " + late);
    }

    static void sleep(long ms) { try { Thread.sleep(ms); } catch (InterruptedException e) { Thread.currentThread().interrupt(); } }
}
