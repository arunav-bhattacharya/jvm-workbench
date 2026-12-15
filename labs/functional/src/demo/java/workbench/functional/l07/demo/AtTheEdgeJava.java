package workbench.functional.l07.demo;

import java.net.SocketTimeoutException;
import java.util.List;
import java.util.concurrent.Callable;
import java.util.concurrent.CancellationException;
import workbench.functional.l07.demo.OutcomeJava.Err;
import workbench.functional.l07.demo.OutcomeJava.Ok;
import workbench.functional.l07.demo.OutcomeJava.Outcome;

/** One catch for one expected exception. Each other exception goes on to the caller. */
public class AtTheEdgeJava {
    record ShopClosed() {}

    /** The client of the shop. Here it throws the exception that you give. */
    static String post(Throwable problem) throws SocketTimeoutException {
        if (problem instanceof SocketTimeoutException e) throw e;
        if (problem instanceof RuntimeException e) throw e;
        if (problem instanceof Error e) throw e;
        return "basket-1";
    }

    static Outcome<ShopClosed, String> reserve(Throwable problem) {
        try {
            return new Ok<>(post(problem));
        } catch (SocketTimeoutException e) {
            return new Err<>(new ShopClosed());
        }
    }

    /** Runs the block, and says if the exception came out of it. */
    static String outcome(Callable<Object> block) {
        try { return "a value: " + block.call(); } catch (Throwable e) { return "thrown:  " + e.getClass().getSimpleName(); }
    }

    public static void main(String[] args) {
        for (Throwable p : List.of(new SocketTimeoutException("no answer"), new IllegalStateException("a bug"),
                new CancellationException("stop"), new OutOfMemoryError("not a real one"))) {
            System.out.println(p.getClass().getSimpleName());
            System.out.println("  reserve        " + outcome(() -> reserve(p)));
        }
        System.out.println("no problem:      " + reserve(null));
    }
}
