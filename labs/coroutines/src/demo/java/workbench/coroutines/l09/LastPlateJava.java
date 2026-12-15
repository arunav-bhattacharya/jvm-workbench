// Java equivalent of LastPlate.kt: a BlockingQueue has no close(). The cook puts a marker value into the
// queue after the last plate, and the helper stops at the marker. With no marker, take() waits with no end.
// This demo uses poll with a limit of 1,000 ms in total, so that the program can print the result.
package workbench.coroutines.l09;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.SynchronousQueue;
import java.util.concurrent.TimeUnit;

public class LastPlateJava {
    static final int LAST = -1; // the marker: "no more plates"

    static void serveAll(String label, boolean marker) throws InterruptedException {
        BlockingQueue<Integer> hatch = new SynchronousQueue<>();
        long t0 = System.nanoTime();
        Thread cook = Thread.ofVirtual().start(() -> {
            try {
                for (int plate = 1; plate <= 3; plate++) { Thread.sleep(100); hatch.put(plate); }
                if (marker) hatch.put(LAST);
            } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
        });
        List<Integer> served = new ArrayList<>();
        boolean ended = false;
        long deadline = t0 + TimeUnit.MILLISECONDS.toNanos(1_000);
        while (true) {
            Integer plate = hatch.poll(deadline - System.nanoTime(), TimeUnit.NANOSECONDS);
            if (plate == null) break;                    // no plate before the limit
            if (plate == LAST) { ended = true; break; }  // the marker ends the loop
            served.add(plate);
        }
        long ms = (System.nanoTime() - t0) / 1_000_000;
        System.out.printf("%-12s served %s, %s%n", label, served,
            ended ? "the loop ended after " + ms + " ms" : "the helper still waited after " + ms + " ms");
        cook.interrupt();
        cook.join();
    }

    public static void main(String[] args) throws InterruptedException {
        serveAll("no marker", false);
        serveAll("a marker", true);
    }
}
