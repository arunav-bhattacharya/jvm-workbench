package workbench.vthreads.l02;

import java.net.InetAddress;
import java.net.ServerSocket;
import java.net.Socket;
import java.net.SocketTimeoutException;
import java.util.concurrent.ArrayBlockingQueue;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.TimeUnit;

/**
 * Which waits let go of the carrier? The scheduler gets one carrier and no spare one.
 * Virtual thread A waits for 200 ms in one of five ways. Virtual thread B starts 20 ms later
 * and records when it got the carrier. If A lets go, B runs at once. If A keeps the carrier, B waits.
 */
public class LetGoDemo {
    static final int WAIT_MS = 200;

    interface Wait {
        void run() throws Exception;
    }

    public static void main(String[] args) throws Exception {
        // must be set before the first virtual thread starts
        System.setProperty("jdk.virtualThreadScheduler.parallelism", "1");
        System.setProperty("jdk.virtualThreadScheduler.maxPoolSize", "1");

        probe("Thread.sleep", () -> Thread.sleep(WAIT_MS));

        BlockingQueue<String> empty = new ArrayBlockingQueue<>(1);
        probe("BlockingQueue.poll", () -> empty.poll(WAIT_MS, TimeUnit.MILLISECONDS));

        Object lock = new Object();
        probe("sleep in synchronized", () -> {
            synchronized (lock) {
                Thread.sleep(WAIT_MS);
            }
        });

        try (ServerSocket server = new ServerSocket(0, 1, InetAddress.getLoopbackAddress());
             Socket client = new Socket(server.getInetAddress(), server.getLocalPort())) {
            client.setSoTimeout(WAIT_MS);
            probe("socket read", () -> {
                try {
                    client.getInputStream().read();      // no data arrives, so the read waits 200 ms
                } catch (SocketTimeoutException expected) {
                    // the wait is over
                }
            });
        }

        probe("loop that calculates", () -> {
            long end = System.nanoTime() + WAIT_MS * 1_000_000L;
            while (System.nanoTime() < end) { }          // no blocking call in 200 ms
        });
    }

    static void probe(String name, Wait wait) throws InterruptedException {
        Thread a = Thread.ofVirtual().name("A").start(() -> {
            try {
                wait.run();
            } catch (Exception e) {
                throw new IllegalStateException(e);
            }
        });
        Thread.sleep(20);                                // main is a platform thread: A is in its wait now
        long started = System.nanoTime();
        long[] ranAfterMs = new long[1];
        Thread b = Thread.ofVirtual().name("B").start(() -> ranAfterMs[0] = (System.nanoTime() - started) / 1_000_000);
        a.join();
        b.join();
        System.out.printf("%-22s A waits %d ms, B got the carrier after %3d ms%n", name, WAIT_MS, ranAfterMs[0]);
    }
}
