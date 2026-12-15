// Java equivalent of FlowOnBuffer.kt: publishOn moves the steps below it to a different thread, with a
// queue between the two sides. Its second argument is the size of that queue (the default is 256).
// A reader of 200 lines, and a subscriber that saves each line in 10 ms. Pass "publishOn" for the queue.
package workbench.coroutines.l07;

import java.util.concurrent.atomic.AtomicInteger;
import reactor.core.publisher.Flux;
import reactor.core.scheduler.Schedulers;

public class FlowOnBufferJava {
    public static void main(String[] args) {
        AtomicInteger read = new AtomicInteger();
        Flux<Integer> note = Flux.range(1, 200).doOnNext(n -> read.incrementAndGet());   // the reader has line n
        Flux<Integer> lines = args.length > 0 && args[0].equals("publishOn") ? note.publishOn(Schedulers.single(), 64) : note;
        long t0 = System.nanoTime();
        lines.doOnNext(n -> {
            try { Thread.sleep(10); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }   // save the line
            if (n == 1 || n == 100 || n == 200) System.out.printf("saved line %3d: the reader read %3d lines%n", n, read.get());
        }).blockLast();
        System.out.printf("200 lines saved after %d ms%n", (System.nanoTime() - t0) / 1_000_000);
        Schedulers.shutdownNow();
    }
}
