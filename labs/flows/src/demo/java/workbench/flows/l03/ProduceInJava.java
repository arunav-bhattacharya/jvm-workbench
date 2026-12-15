// Java equivalent of ProduceIn.kt: a thread that fills a BlockingQueue starts its work at once, with no consumer.
// Java has no scope that waits for the thread: main has to interrupt it and join it.
package workbench.flows.l03;

import java.util.concurrent.ArrayBlockingQueue;
import java.util.concurrent.BlockingQueue;

public class ProduceInJava {
    static long t0;

    static void at(String s) {
        System.out.printf("  t=%3d %-46s thread=%s%n", System.currentTimeMillis() - t0, s, Thread.currentThread().getName());
    }

    public static void main(String[] args) throws InterruptedException {
        t0 = System.currentTimeMillis();
        BlockingQueue<Integer> hatch = new ArrayBlockingQueue<>(1);
        Thread producer = new Thread(() -> {
            at("producer started");
            try {
                for (int i = 1; i <= 4; i++) { hatch.put(i); at("put " + i); }
            } catch (InterruptedException e) {
                at("producer interrupted");
            }
        }, "producer");
        producer.start();
        at("the thread is started");
        Thread.sleep(100);
        at("take: " + hatch.take());
        Thread.sleep(50);
        at("the producer thread is " + producer.getState());
        producer.interrupt();
        producer.join();
        at("the producer thread ended");
    }
}
