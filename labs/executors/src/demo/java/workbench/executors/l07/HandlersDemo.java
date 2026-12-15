package workbench.executors.l07;

import java.util.concurrent.CompletableFuture;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.function.BiFunction;

/** Four handlers, each after a success and after a failure: did its function run, and what does the next step get? */
public class HandlersDemo {
    /** Adds one handler to a future. The flag records that the function of the handler ran. */
    interface Attach extends BiFunction<CompletableFuture<String>, AtomicBoolean, CompletableFuture<String>> {}

    static void show(String name, Attach attach) {
        for (boolean fails : new boolean[] {false, true}) {
            CompletableFuture<String> grill = fails
                    ? CompletableFuture.failedFuture(new IllegalStateException("the steak burned"))
                    : CompletableFuture.completedFuture("steak");
            AtomicBoolean ran = new AtomicBoolean();
            String next = attach.apply(grill, ran)
                    .handle((v, ex) -> ex == null ? "gets \"" + v + "\"" : "fails: " + cause(ex).getMessage())
                    .join();
            System.out.printf("%-21s after a %s: %-13s the next step %s%n",
                    name, fails ? "failure" : "success", ran.get() ? "ran," : "did not run,", next);
        }
    }

    static Throwable cause(Throwable ex) {
        return ex.getCause() != null ? ex.getCause() : ex;
    }

    public static void main(String[] args) {
        show("exceptionally", (f, ran) -> f.exceptionally(ex -> {
            ran.set(true);
            return "spare steak";
        }));
        show("handle", (f, ran) -> f.handle((v, ex) -> {
            ran.set(true);
            return ex == null ? v + ", plated" : "an apology";
        }));
        show("whenComplete", (f, ran) -> f.whenComplete((v, ex) -> ran.set(true)));
        show("exceptionallyCompose", (f, ran) -> f.exceptionallyCompose(ex -> {
            ran.set(true);
            return CompletableFuture.supplyAsync(() -> "steak from grill 2");
        }));
    }
}
