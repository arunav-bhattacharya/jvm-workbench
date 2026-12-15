package workbench.nio.l05;

import io.vertx.core.Future;
import io.vertx.core.Vertx;

import java.util.List;
import java.util.concurrent.Callable;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.TimeUnit;

/** Two jobs for one parcel from one context: "weighed" takes 200 ms, and "shipped" takes 50 ms. Which one ends first? */
public class OrderedDemo {
    public static void main(String[] args) throws Exception {
        Vertx vertx = Vertx.vertx();
        for (boolean ordered : List.of(true, false)) {
            List<String> record = new CopyOnWriteArrayList<>();
            Callable<String> weighed = () -> { Thread.sleep(200); record.add("weighed"); return "weighed"; };
            Callable<String> shipped = () -> { Thread.sleep(50); record.add("shipped"); return "shipped"; };
            var context = vertx.getOrCreateContext();
            Future<?> both = Future.future(done -> context.runOnContext(v ->        // the two calls come from one context
                    Future.all(vertx.executeBlocking(weighed, ordered), vertx.executeBlocking(shipped, ordered))
                            .onComplete(ar -> done.complete())));
            both.toCompletionStage().toCompletableFuture().get(5, TimeUnit.SECONDS);
            System.out.printf("ordered=%-5s -> the record of the parcel: %s%n", ordered, record);
        }
        vertx.close().toCompletionStage().toCompletableFuture().get();
    }
}
