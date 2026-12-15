package workbench.nio.l05;

import io.vertx.core.DeploymentOptions;
import io.vertx.core.Future;
import io.vertx.core.ThreadingModel;
import io.vertx.core.VerticleBase;
import io.vertx.core.Vertx;
import io.vertx.core.VertxOptions;
import io.vertx.core.eventbus.Message;

import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.TreeSet;
import java.util.concurrent.TimeUnit;

/**
 * The worked example: a price desk with a lookup of 300 ms, six requests at the same moment, one event loop.
 * Four versions of the desk. For each one: the total time, the wait of a small task for the event loop, the threads.
 */
public class PriceDeskDemo {
    /** In place of a database call: it blocks the thread for 300 ms. */
    static String lookup(String parcel) throws InterruptedException {
        Thread.sleep(300);
        return Thread.currentThread().getName().replace("vert.x-", "");
    }

    static class Desk extends VerticleBase {
        final String version;

        Desk(String version) {
            this.version = version;
        }

        @Override
        public Future<?> start() {
            return vertx.eventBus().<String>consumer("desk.price", msg -> {
                switch (version) {
                    case "executeBlocking(job)" ->                                     // ordered: one at a time
                            vertx.executeBlocking(() -> lookup(msg.body())).onSuccess(msg::reply);
                    case "executeBlocking(job, false)" ->                              // the jobs can overlap
                            vertx.executeBlocking(() -> lookup(msg.body()), false).onSuccess(msg::reply);
                    default -> {                                                       // on the thread of the context
                        try {
                            msg.reply(lookup(msg.body()));
                        } catch (InterruptedException e) {
                            msg.fail(500, "interrupted");
                        }
                    }
                }
            }).completion();
        }
    }

    public static void main(String[] args) throws Exception {
        for (String version : List.of("on the event loop", "executeBlocking(job)", "executeBlocking(job, false)", "worker verticle x 4")) {
            Vertx vertx = Vertx.vertx(new VertxOptions().setEventLoopPoolSize(1));
            boolean worker = version.startsWith("worker");
            DeploymentOptions options = worker
                    ? new DeploymentOptions().setThreadingModel(ThreadingModel.WORKER).setInstances(4)   // 4 lookups at the most
                    : new DeploymentOptions();
            await(vertx.deployVerticle(() -> new Desk(version), options));

            long t0 = System.nanoTime();
            List<Future<Message<String>>> replies = new ArrayList<>();
            for (int i = 0; i < 6; i++) replies.add(vertx.eventBus().request("desk.price", "parcel-" + i));
            // How long does a small task wait for the one event loop?
            long waitMs = await(Future.<Long>future(p -> vertx.runOnContext(v -> p.complete((System.nanoTime() - t0) / 1_000_000))));
            await(Future.all(replies));
            long totalMs = (System.nanoTime() - t0) / 1_000_000;
            Set<String> threads = new TreeSet<>();
            for (Future<Message<String>> r : replies) threads.add(r.result().body());
            System.out.printf("%-28s 6 lookups x 300 ms -> %4d ms, a small task waited %4d ms for the loop, lookups on %s%n",
                    version, totalMs, waitMs, threads);
            await(vertx.close());
        }
    }

    static <T> T await(Future<T> f) throws Exception {
        return f.toCompletionStage().toCompletableFuture().get(10, TimeUnit.SECONDS);
    }
}
