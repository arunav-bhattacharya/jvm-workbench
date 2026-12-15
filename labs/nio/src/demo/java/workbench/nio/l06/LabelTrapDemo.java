package workbench.nio.l06;

import io.vertx.core.Context;
import io.vertx.core.Future;
import io.vertx.core.Promise;
import io.vertx.core.Vertx;

import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.TreeSet;
import java.util.concurrent.Callable;
import java.util.concurrent.TimeUnit;

/**
 * One body, three labels. The body is a blocking lookup of 300 ms, and four requests arrive at the same moment.
 * A plain Vert.x runs the body on the thread that Quarkus REST selects for each signature. No Quarkus runs here.
 * The last two lines put a guard before the lookup, as Quarkus does before a JTA transaction.
 * Argument: the number of requests (default 4).
 */
public class LabelTrapDemo {
    /** A blocking database call. With the guard, it refuses to run on an IO thread. */
    static String lookup(boolean guard) throws InterruptedException {
        if (guard && Context.isOnEventLoopThread()) throw new IllegalStateException("Attempting a blocking lookup on an IO thread");
        Thread.sleep(300);
        return Thread.currentThread().getName();
    }

    public static void main(String[] args) throws Exception {
        int requests = args.length > 0 ? Integer.parseInt(args[0]) : 4;
        Vertx vertx = Vertx.vertx();
        Context io = vertx.getOrCreateContext();          // each request arrives on this IO thread
        System.out.println(requests + " requests at the same moment, and the body of each endpoint is a blocking lookup of 300 ms");
        for (String signature : List.of("Price price(...)", "Uni<Price> price(...)", "@Blocking Uni<Price> price(...)")) {
            boolean onIoThread = signature.startsWith("Uni");              // the rule: Uni and no annotation
            long t0 = System.nanoTime();
            List<Future<String>> replies = new ArrayList<>();
            for (int i = 0; i < requests; i++) replies.add(invoke(vertx, io, onIoThread, () -> lookup(false)));
            // How long does a small task wait for the IO thread?
            Promise<Long> small = Promise.promise();
            io.runOnContext(v -> small.complete((System.nanoTime() - t0) / 1_000_000));
            long waitMs = await(small.future());
            await(Future.all(replies));
            long totalMs = (System.nanoTime() - t0) / 1_000_000;
            Set<String> threads = new TreeSet<>();
            for (Future<String> r : replies) threads.add(r.result());
            System.out.printf("%-32s -> %-9s %,5d ms on %d thread(s), a small task waited %,5d ms for the IO thread%n",
                    signature, onIoThread ? "IO_THREAD" : "WORKER", totalMs, threads.size(), waitMs);
        }
        System.out.println("with a guard before the lookup:");
        for (String signature : List.of("Uni<Price> price(...)", "@Blocking Uni<Price> price(...)")) {
            long t0 = System.nanoTime();
            String result;
            try {
                result = "ok on " + await(invoke(vertx, io, signature.startsWith("Uni"), () -> lookup(true)));
            } catch (Exception e) {
                result = e.getCause().getClass().getSimpleName() + ": " + e.getCause().getMessage();
            }
            System.out.printf("%-32s -> %s, after %d ms%n", signature, result, (System.nanoTime() - t0) / 1_000_000);
        }
        await(vertx.close());
    }

    /** The request arrives on the IO thread. The body runs there, or on the worker pool. */
    static Future<String> invoke(Vertx vertx, Context io, boolean onIoThread, Callable<String> body) {
        Promise<String> reply = Promise.promise();
        io.runOnContext(v -> {
            if (onIoThread) {
                try {
                    reply.complete(body.call());                         // on the event loop
                } catch (Exception e) {
                    reply.fail(e);
                }
            } else {
                vertx.executeBlocking(body, false).onComplete(reply);    // on the worker pool
            }
        });
        return reply.future();
    }

    static <T> T await(Future<T> f) throws Exception {
        return f.toCompletionStage().toCompletableFuture().get(10, TimeUnit.SECONDS);
    }
}
