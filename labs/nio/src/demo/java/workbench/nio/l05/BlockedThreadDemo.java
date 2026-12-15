package workbench.nio.l05;

import io.vertx.core.Vertx;
import io.vertx.core.VertxOptions;

/**
 * Blocks an event loop on purpose, and the blocked-thread checker of Vert.x reports it.
 * Arguments: the sleep in ms (default 6000), and the number of tasks that sleep, one after the other (default 1).
 */
public class BlockedThreadDemo {
    public static void main(String[] args) throws Exception {
        long sleepMs = args.length > 0 ? Long.parseLong(args[0]) : 6_000;
        int tasks = args.length > 1 ? Integer.parseInt(args[1]) : 1;
        VertxOptions defaults = new VertxOptions();
        System.out.println("checker defaults: a check each " + defaults.getBlockedThreadCheckInterval() + " ms, a warning above "
                + defaults.getMaxEventLoopExecuteTime() / 1_000_000 + " ms, a stack trace above "
                + defaults.getWarningExceptionTime() / 1_000_000 + " ms");
        Vertx vertx = Vertx.vertx(defaults);
        var context = vertx.getOrCreateContext();          // one event-loop context for each task
        long t0 = System.nanoTime();
        for (int i = 1; i <= tasks; i++) {
            int n = i;
            context.runOnContext(v -> {
                if (n == 1) System.out.println("[handler] " + tasks + " task(s), Thread.sleep(" + sleepMs + ") in each, on "
                        + Thread.currentThread().getName());
                try {
                    Thread.sleep(sleepMs);                 // in place of a database call, a lock or a slow loop
                } catch (InterruptedException ignored) { }
                if (n == tasks) System.out.println("[handler] the event loop was busy for "
                        + (System.nanoTime() - t0) / 1_000_000 + " ms");
            });
        }
        Thread.sleep(sleepMs * tasks + 300);
        vertx.close().toCompletionStage().toCompletableFuture().get();
    }
}
