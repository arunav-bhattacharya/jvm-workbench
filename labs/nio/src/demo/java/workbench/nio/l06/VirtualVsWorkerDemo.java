package workbench.nio.l06;

import io.vertx.core.Context;
import io.vertx.core.Future;
import io.vertx.core.Promise;
import io.vertx.core.Vertx;
import io.vertx.core.VertxOptions;

import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.Semaphore;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * 200 requests arrive on one IO context, and each one makes a blocking call of 100 ms. Three versions:
 * a worker pool, a new virtual thread for each call, and virtual threads with a semaphore of 20 permits.
 * Argument: the size of the worker pool (default 20, the default of Vert.x).
 */
public class VirtualVsWorkerDemo {
    public static void main(String[] args) throws Exception {
        int pool = args.length > 0 ? Integer.parseInt(args[0]) : 20;
        Vertx vertx = Vertx.vertx(new VertxOptions().setWorkerPoolSize(pool));
        Context server = vertx.getOrCreateContext();      // the requests arrive here
        Thread.Builder virtualThreads = Thread.ofVirtual().name("vt-", 0);   // only the thread of the server uses it
        Semaphore permits = new Semaphore(20);            // the limit of the service behind the call
        for (String version : List.of("worker pool (" + pool + " threads)", "virtual thread for each call", "virtual threads, Semaphore(20)")) {
            Set<String> threads = ConcurrentHashMap.newKeySet();
            AtomicInteger now = new AtomicInteger(), most = new AtomicInteger();
            List<Future<Object>> calls = new ArrayList<>();
            long t0 = System.nanoTime();
            for (int i = 0; i < 200; i++) {
                Promise<Object> done = Promise.promise();
                server.runOnContext(v -> {
                    Runnable blockingCall = () -> {
                        threads.add(Thread.currentThread().getName());
                        try {
                            if (version.contains("Semaphore")) permits.acquire();
                            most.accumulateAndGet(now.incrementAndGet(), Math::max);
                            Thread.sleep(100);            // a database, a slow web service
                            now.decrementAndGet();
                            if (version.contains("Semaphore")) permits.release();
                        } catch (InterruptedException ignored) { }
                        done.complete();
                    };
                    if (version.startsWith("virtual")) virtualThreads.start(blockingCall);          // as @RunOnVirtualThread
                    else vertx.executeBlocking(() -> { blockingCall.run(); return null; }, false);  // as a plain return value
                });
                calls.add(done.future());
            }
            Future.all(calls).toCompletionStage().toCompletableFuture().get(30, TimeUnit.SECONDS);
            System.out.printf("%-30s 200 calls x 100 ms -> %,5d ms on %3d threads, %3d calls at the same moment at the most%n",
                    version, (System.nanoTime() - t0) / 1_000_000, threads.size(), most.get());
        }
        vertx.close().toCompletionStage().toCompletableFuture().get();
    }
}
