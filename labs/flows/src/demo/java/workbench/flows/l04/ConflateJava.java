package workbench.flows.l04;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.ArrayBlockingQueue;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;

// Java equivalent of conflate(), by hand: a queue with one place between two threads. If the place is
// full, the thermometer takes the old reading out and puts the new one in. It does not wait.
public class ConflateJava {

    static void putNewest(BlockingQueue<Integer> place, int reading) {
        while (!place.offer(reading)) place.poll();              // full: the old reading goes out
    }

    // 200 readings come while the screen holds reading 1.
    static void stuck() throws InterruptedException {
        BlockingQueue<Integer> place = new ArrayBlockingQueue<>(1);
        List<Integer> seen = new ArrayList<>();
        CountDownLatch holds = new CountDownLatch(1), free = new CountDownLatch(1);
        Thread screen = new Thread(() -> {
            try {
                seen.add(place.take()); holds.countDown(); free.await();       // holds reading 1
                for (Integer r = place.poll(100, TimeUnit.MILLISECONDS); r != null; r = place.poll(100, TimeUnit.MILLISECONDS)) seen.add(r);
            } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
        }, "screen");
        screen.start();
        putNewest(place, 1); holds.await();
        for (int reading = 2; reading <= 200; reading++) putNewest(place, reading);
        free.countDown(); screen.join();
        System.out.printf("%-40s showed %3d: %s%n", "a queue with one place, newest wins", seen.size(), seen);
    }

    // Three readings, one each 100 ms. The screen draws one reading in drawMs. Real time.
    static void drawing(long drawMs, boolean print) throws InterruptedException {
        BlockingQueue<Integer> place = new ArrayBlockingQueue<>(1);
        List<Integer> shown = new ArrayList<>();
        long t0 = System.nanoTime();
        Thread thermometer = new Thread(() -> {
            try {
                for (int reading = 1; reading <= 3; reading++) { Thread.sleep(100); putNewest(place, reading); }
            } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
        }, "thermometer");
        thermometer.start();
        while (thermometer.isAlive() || !place.isEmpty()) {
            Integer reading = place.poll(5, TimeUnit.MILLISECONDS);
            if (reading != null) { Thread.sleep(drawMs); shown.add(reading); }
        }
        long ms = (System.nanoTime() - t0) / 1_000_000;
        if (print) System.out.printf("a drawing of %3d ms: showed %-10s done at %d ms%n", drawMs, shown, ms);
    }

    public static void main(String[] args) throws InterruptedException {
        System.out.println("=== 200 readings while the screen holds reading 1");
        stuck();
        System.out.println("=== one place and a screen that draws: three readings, one each 100 ms");
        drawing(50, false);                                      // a first run with no output loads the classes
        drawing(300, true);
        drawing(50, true);
    }
}
