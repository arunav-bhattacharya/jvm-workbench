import jdk.internal.vm.Continuation;
import jdk.internal.vm.ContinuationScope;

/**
 * Runs a real continuation of the JDK: the task stops at yield(), and the second run() goes on
 * from that line with the same local variable.
 *
 * Continuation is an internal class of the JDK, so Gradle does not compile this file. Run it as a
 * single-file program from the labs folder (tested on JDK 25; an internal class can change in each release):
 *
 *   java --add-exports java.base/jdk.internal.vm=ALL-UNNAMED vthreads/src/single/l02/ContinuationDemo.java
 */
public class ContinuationDemo {
    public static void main(String[] args) {
        ContinuationScope scope = new ContinuationScope("demo");
        Continuation checkout = new Continuation(scope, () -> {
            int items = 3;                                   // a local variable in a frame
            System.out.println("  task: reserved " + items + " items, on " + Thread.currentThread().getName());
            Continuation.yield(scope);                       // stop here, and keep the frames
            System.out.println("  task: charged for " + items + " items, on " + Thread.currentThread().getName());
        });

        System.out.println("main: first run()");
        checkout.run();
        System.out.println("main: run() returned, done = " + checkout.isDone());
        System.out.println("main: second run()");
        checkout.run();
        System.out.println("main: run() returned, done = " + checkout.isDone());
    }
}
