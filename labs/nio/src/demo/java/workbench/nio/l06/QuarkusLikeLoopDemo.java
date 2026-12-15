package workbench.nio.l06;

import io.vertx.core.Context;
import io.vertx.core.Vertx;
import io.vertx.core.VertxOptions;

import java.util.concurrent.TimeUnit;

/**
 * A plain Vert.x with the settings that Quarkus 3.40.1 gives to its Vert.x (VertxCoreRecorder and VertxConfiguration).
 * Then one task blocks an event loop. No Quarkus runs here. Argument: the sleep in ms (default 5000).
 */
public class QuarkusLikeLoopDemo {
    public static void main(String[] args) throws Exception {
        long sleepMs = args.length > 0 ? Long.parseLong(args[0]) : 5_000;
        int cpus = Runtime.getRuntime().availableProcessors();
        long maxHeapMb = Runtime.getRuntime().maxMemory() / (1024 * 1024);
        int quarkusLoops = (int) Math.max(2, Math.min(maxHeapMb / 10, cpus));   // VertxCoreRecorder.calculateDefaultIOThreads
        System.out.println("event loops: plain Vert.x " + VertxOptions.DEFAULT_EVENT_LOOP_POOL_SIZE
                + ", Quarkus rule max(2, min(" + maxHeapMb + " MB / 10, " + cpus + " cpus)) = " + quarkusLoops);

        VertxOptions options = new VertxOptions()
                .setEventLoopPoolSize(quarkusLoops)
                .setMaxEventLoopExecuteTime(2).setMaxEventLoopExecuteTimeUnit(TimeUnit.SECONDS)   // Quarkus: 2 s, the same as Vert.x
                .setWarningExceptionTime(2).setWarningExceptionTimeUnit(TimeUnit.SECONDS)         // Quarkus: 2 s, Vert.x: 5 s
                .setBlockedThreadCheckInterval(2_000);                                            // Quarkus: the same 2 s, Vert.x: 1 s
        System.out.println("checker: a check each " + options.getBlockedThreadCheckInterval() + " ms, a warning above "
                + options.getMaxEventLoopExecuteTimeUnit().toMillis(options.getMaxEventLoopExecuteTime()) + " ms, a stack trace above "
                + options.getWarningExceptionTimeUnit().toMillis(options.getWarningExceptionTime()) + " ms");
        Vertx vertx = Vertx.vertx(options);
        long t0 = System.nanoTime();
        vertx.runOnContext(v -> {
            System.out.println("[endpoint] Thread.sleep(" + sleepMs + ") on " + Thread.currentThread().getName()
                    + ", Context.isOnEventLoopThread()=" + Context.isOnEventLoopThread());
            try {
                Thread.sleep(sleepMs);   // a database call in an endpoint that returns Uni
            } catch (InterruptedException ignored) { }
            System.out.println("[endpoint] the IO thread was busy for " + (System.nanoTime() - t0) / 1_000_000 + " ms");
        });
        Thread.sleep(sleepMs + 300);
        vertx.close().toCompletionStage().toCompletableFuture().get();
    }
}
