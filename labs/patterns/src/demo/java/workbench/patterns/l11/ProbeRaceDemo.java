package workbench.patterns.l11;

import java.util.concurrent.CyclicBarrier;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicReference;

/** The wait is over, and eight threads find the breaker open at the same time. How many of them call the vans? */
public class ProbeRaceDemo {
    enum State { OPEN, HALF_OPEN }

    static void race(String name, boolean atomic) throws Exception {
        int rounds = 500, threads = 8;
        AtomicReference<State> state = new AtomicReference<>();
        AtomicInteger probes = new AtomicInteger(), ready = new AtomicInteger();
        int[] roundsWith = new int[threads + 1];                     // roundsWith[n]: rounds in which n threads called the vans
        CyclicBarrier start = new CyclicBarrier(threads, () -> { state.set(State.OPEN); probes.set(0); ready.set(0); });
        CyclicBarrier end = new CyclicBarrier(threads, () -> roundsWith[probes.get()]++);

        Thread[] team = new Thread[threads];
        for (int t = 0; t < threads; t++) {
            team[t] = new Thread(() -> {
                try {
                    for (int r = 0; r < rounds; r++) {
                        start.await();
                        ready.incrementAndGet();                     // wait until all eight are here, so they start together
                        while (ready.get() < threads) Thread.yield();
                        boolean mine;
                        if (atomic) mine = state.compareAndSet(State.OPEN, State.HALF_OPEN);   // one step
                        else {
                            mine = state.get() == State.OPEN;                                  // look
                            if (mine) state.set(State.HALF_OPEN);                              // and then write
                        }
                        if (mine) probes.incrementAndGet();          // this thread calls the vans
                        end.await();
                    }
                } catch (Exception e) { throw new IllegalStateException(e); }
            });
            team[t].start();
        }
        for (Thread t : team) t.join();

        int most = threads;
        while (roundsWith[most] == 0) most--;
        System.out.printf("%-14s one call in %d of %d rounds, most calls in one round: %d%n", name, roundsWith[1], rounds, most);
    }

    public static void main(String[] args) throws Exception {
        race("get, then set", false);
        race("compareAndSet", true);
    }
}
