// Java equivalent of HandMadeFlowOn.kt: "flowOn" by hand with an executor and a 64-slot
// BlockingQueue. The upstream runs on the executor; the consumer drains the queue on its own thread,
// so the consumer's stack holds the draining loop and none of the reader's frames.
package workbench.flows.l03;

import java.util.concurrent.ArrayBlockingQueue;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.Consumer;

public class HandMadeFlowOnJava {
    private static final Object END = new Object();

    /** Runs upstream on executor, pushes its values through a queue, and delivers them on the caller's thread. */
    @SuppressWarnings("unchecked")
    static <T> void flowOn(ExecutorService executor, Consumer<Consumer<T>> upstream, Consumer<T> downstream)
            throws InterruptedException {
        BlockingQueue<Object> hatch = new ArrayBlockingQueue<>(64);
        executor.execute(() -> {
            upstream.accept(value -> {
                try { hatch.put(value); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
            });
            try { hatch.put(END); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
        });
        for (Object v = hatch.take(); v != END; v = hatch.take()) downstream.accept((T) v);   // the drain loop
    }

    public static void main(String[] args) throws InterruptedException {
        ExecutorService io = Executors.newSingleThreadExecutor(r -> new Thread(r, "io-thread"));
        Consumer<Consumer<String>> reader = emit -> {
            emit.accept("flour");
            System.out.println("emit flour returned on " + Thread.currentThread().getName());
        };
        flowOn(io, reader, item -> {
            System.out.println("collected " + item + " on " + Thread.currentThread().getName());
            for (StackTraceElement f : Thread.currentThread().getStackTrace())
                System.out.println("    at " + f.getClassName().replace("workbench.flows.l03.", "") + "." + f.getMethodName());
        });
        io.shutdown();

        System.out.println("=== the consumer stops early");
        BlockingQueue<Integer> hatch = new ArrayBlockingQueue<>(64);
        AtomicInteger returned = new AtomicInteger();
        Thread slowReader = new Thread(() -> {
            try {
                for (int i = 1; i <= 200; i++) { hatch.put(i); returned.set(i); }
            } catch (InterruptedException e) {
                System.out.println("reader: interrupted by main");
            }
        }, "io-thread-2");
        slowReader.start();
        System.out.println("collected " + hatch.take() + ", and wants no more");
        Thread.sleep(200);
        System.out.println("after 200 ms: " + returned.get() + " put calls returned, and the reader thread is " + slowReader.getState());
        slowReader.interrupt();                            // no scope stops the reader: the consumer has to do it
        slowReader.join();
    }
}
