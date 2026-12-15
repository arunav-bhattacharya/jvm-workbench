// Java equivalent of BakeSale.kt: three stations with a BlockingQueue between each pair, and a virtual
// thread for each worker. A queue has no close(), so a marker value goes through the stations at the end.
package workbench.coroutines.l09;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.ArrayBlockingQueue;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.atomic.AtomicInteger;

public class BakeSaleJava {
    static final int BOX = 12;   // cookies in one box, and also the places in the oven
    static final int LAST = -1;  // the marker: "no more cookies"

    /** The slow step: one cookie needs 20 ms in the oven. */
    static int bake(int ball) throws InterruptedException { Thread.sleep(20); return ball; }

    /** One loop: the oven bakes one cookie at a time. Returns the number of full boxes. */
    static int oneLoop(int cookies) throws InterruptedException {
        int inBox = 0, boxes = 0;
        for (int ball = 1; ball <= cookies; ball++) {
            bake(ball);
            if (++inBox == BOX) { boxes++; inBox = 0; }
        }
        return boxes;
    }

    /** Three stations. packMs is the time of the packer for one cookie. Returns the boxes, and the largest number of cookies between the dough and a box. */
    static int[] threeStations(int cookies, long packMs) throws InterruptedException {
        AtomicInteger shaped = new AtomicInteger(), packed = new AtomicInteger(), most = new AtomicInteger();
        // 1. shape: one thread, and room for 24 balls
        BlockingQueue<Integer> balls = new ArrayBlockingQueue<>(24);
        Thread.ofVirtual().start(() -> {
            try {
                for (int ball = 1; ball <= cookies; ball++) {
                    balls.put(ball);
                    most.accumulateAndGet(shaped.incrementAndGet() - packed.get(), Math::max);
                }
                balls.put(LAST);
            } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
        });
        // 2. bake: 12 threads, because the oven has 12 places
        BlockingQueue<Integer> baked = new ArrayBlockingQueue<>(48);
        List<Thread> bakers = new ArrayList<>();
        for (int i = 0; i < BOX; i++) {
            bakers.add(Thread.ofVirtual().start(() -> {
                try {
                    for (int ball = balls.take(); ball != LAST; ball = balls.take()) baked.put(bake(ball));
                    balls.put(LAST); // give the marker to the next baker
                } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
            }));
        }
        Thread.ofVirtual().start(() -> {
            try {
                for (Thread baker : bakers) baker.join();
                baked.put(LAST); // after the last baker: the end of station 2
            } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
        });
        // 3. pack: this thread, boxes of 12
        int inBox = 0, boxes = 0;
        for (int cookie = baked.take(); cookie != LAST; cookie = baked.take()) {
            if (packMs > 0) Thread.sleep(packMs);
            packed.incrementAndGet();
            if (++inBox == BOX) { boxes++; inBox = 0; }
        }
        return new int[] { boxes, most.get() };
    }

    public static void main(String[] args) throws InterruptedException {
        if (args.length > 0 && args[0].equals("slow")) {
            // a slow packer: 5 ms for each cookie. How many of the 600 cookies wait between the stations?
            int[] r = threeStations(600, 5);
            System.out.println("slow packer: " + r[0] + " boxes, at most " + r[1] + " of 600 cookies between the dough and a box");
        } else {
            long t0 = System.nanoTime();
            int boxes = oneLoop(120);
            System.out.println("one loop:                  " + boxes + " boxes of 12 in " + (System.nanoTime() - t0) / 1_000_000 + " ms");
            t0 = System.nanoTime();
            boxes = threeStations(120, 0)[0];
            System.out.println("three stations, 12 bakers: " + boxes + " boxes of 12 in " + (System.nanoTime() - t0) / 1_000_000 + " ms");
        }
    }
}
