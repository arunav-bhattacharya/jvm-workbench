package workbench.nio.l05;

import io.vertx.core.Future;
import io.vertx.core.VerticleBase;
import io.vertx.core.Vertx;

import java.util.Set;
import java.util.TreeSet;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;

/** A plain int with no lock. Four threads add to it directly, and then through the handler of one verticle. */
public class OneAtATimeDemo {
    static final int THREADS = 4, EACH = 250_000;
    static int direct;                                       // no lock, no volatile

    public static class Tally extends VerticleBase {
        int count;                                           // no lock: only the context of this verticle uses it
        final Set<String> threads = new TreeSet<>();         // a plain set, for the same reason

        @Override
        public Future<?> start() {
            vertx.eventBus().<String>consumer("tally.add", msg -> {
                count++;
                threads.add(Thread.currentThread().getName());
            });
            return vertx.eventBus().<String>consumer("tally.report",
                    msg -> msg.reply(String.format("%,d", count) + " of 1,000,000, handler threads " + threads)).completion();
        }
    }

    /** Start THREADS threads at the same moment. Each one runs the task EACH times. */
    static void fourThreads(Runnable task) throws InterruptedException {
        CountDownLatch go = new CountDownLatch(1);
        Thread[] senders = new Thread[THREADS];
        for (int t = 0; t < THREADS; t++) {
            senders[t] = new Thread(() -> {
                try {
                    go.await();
                } catch (InterruptedException e) {
                    return;
                }
                for (int i = 0; i < EACH; i++) task.run();
            });
            senders[t].start();
        }
        go.countDown();
        for (Thread s : senders) s.join();
    }

    public static void main(String[] args) throws Exception {
        System.out.println("4 threads, 250,000 increments each, a plain int with no lock");
        fourThreads(() -> direct++);
        System.out.printf("direct from the 4 threads   -> count = %,d of 1,000,000%n", direct);

        Vertx vertx = Vertx.vertx();
        await(vertx.deployVerticle(new Tally()));
        fourThreads(() -> vertx.eventBus().send("tally.add", ""));
        // The report is the last message of the context, so it runs after each add.
        System.out.println("in a handler of one verticle -> count = " + await(vertx.eventBus().<String>request("tally.report", "")).body());
        await(vertx.close());
    }

    static <T> T await(Future<T> f) throws Exception {
        return f.toCompletionStage().toCompletableFuture().get(30, TimeUnit.SECONDS);
    }
}
