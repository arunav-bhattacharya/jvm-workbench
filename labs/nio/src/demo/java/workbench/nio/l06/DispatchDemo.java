package workbench.nio.l06;

import io.vertx.core.Context;
import io.vertx.core.Future;
import io.vertx.core.Promise;
import io.vertx.core.Vertx;

import java.util.List;
import java.util.Set;
import java.util.concurrent.TimeUnit;
import java.util.function.Supplier;

/**
 * The rules of the Quarkus REST guide (3.40.1) for the thread of an endpoint, on a plain Vert.x. No Quarkus runs here.
 * For eight signatures: the thread that the rules select, and the thread that ran the body.
 */
public class DispatchDemo {
    enum Returns { PLAIN, UNI, MULTI, COMPLETION_STAGE, PUBLISHER, SUSPEND }
    enum Marker { BLOCKING, NON_BLOCKING, RUN_ON_VIRTUAL_THREAD, TRANSACTIONAL }
    enum Target { IO_THREAD, WORKER, VIRTUAL_THREAD }
    record Endpoint(String signature, Returns returns, Marker... markers) { }

    /** The first rule that matches selects the thread. */
    static Target target(Endpoint e) {
        Set<Marker> m = Set.of(e.markers());
        if (m.contains(Marker.RUN_ON_VIRTUAL_THREAD)) return Target.VIRTUAL_THREAD;
        if (m.contains(Marker.BLOCKING)) return Target.WORKER;            // an explicit annotation wins
        if (m.contains(Marker.NON_BLOCKING)) return Target.IO_THREAD;
        if (m.contains(Marker.TRANSACTIONAL)) return Target.WORKER;       // the guide at 3.40.1: JTA blocks
        return e.returns() == Returns.PLAIN ? Target.WORKER : Target.IO_THREAD;   // the return type
    }

    /** The request arrives on the IO thread. Then the body runs on the thread that the rules select. */
    static <T> Future<T> invoke(Vertx vertx, Context io, Thread.Builder virtualThreads, Endpoint e, Supplier<T> body) {
        Promise<T> reply = Promise.promise();
        io.runOnContext(v -> {
            switch (target(e)) {
                case IO_THREAD -> reply.complete(body.get());                                    // no change of thread
                case WORKER -> vertx.executeBlocking(body::get, false).onComplete(reply);        // the worker pool
                case VIRTUAL_THREAD -> virtualThreads.start(() -> reply.complete(body.get()));   // a new virtual thread
            }
        });
        return reply.future();
    }

    public static void main(String[] args) throws Exception {
        Vertx vertx = Vertx.vertx();
        Context io = vertx.getOrCreateContext();
        Thread.Builder virtualThreads = Thread.ofVirtual().name("vt-endpoint-", 0);
        List<Endpoint> endpoints = List.of(
                new Endpoint("Price price(String parcel)", Returns.PLAIN),
                new Endpoint("Uni<Price> live(String parcel)", Returns.UNI),
                new Endpoint("CompletionStage<Label> label(String id)", Returns.COMPLETION_STAGE),
                new Endpoint("suspend fun track(id: String): Status", Returns.SUSPEND),
                new Endpoint("@Blocking Uni<Price> archived(String parcel)", Returns.UNI, Marker.BLOCKING),
                new Endpoint("@NonBlocking Price cached(String parcel)", Returns.PLAIN, Marker.NON_BLOCKING),
                new Endpoint("@Transactional Uni<Void> record(Parcel p)", Returns.UNI, Marker.TRANSACTIONAL),
                new Endpoint("@RunOnVirtualThread Report customs(String day)", Returns.PLAIN, Marker.RUN_ON_VIRTUAL_THREAD));
        for (Endpoint e : endpoints) {
            String thread = invoke(vertx, io, virtualThreads, e,
                    () -> Thread.currentThread().getName() + (Thread.currentThread().isVirtual() ? " (virtual)" : ""))
                    .toCompletionStage().toCompletableFuture().get(5, TimeUnit.SECONDS);
            System.out.printf("%-46s -> %-14s the body ran on %s%n", e.signature(), target(e), thread);
        }
        vertx.close().toCompletionStage().toCompletableFuture().get();
    }
}
