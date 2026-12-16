package workbench.performance.l04;

import java.lang.invoke.MethodHandles;
import java.lang.invoke.VarHandle;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.util.ArrayList;
import java.util.List;

/**
 * Pairs of threads, and each thread adds 1 to its own long 25 million times. Only the distance between the two longs
 * of a pair changes. The first long is at the start of a cache line, so the distance says if the second one is on the
 * same line. The argument is the number of pairs; the default is 1.
 */
public class DistanceDemo {
    static final VarHandle LONG = MethodHandles.byteBufferViewVarHandle(long[].class, ByteOrder.nativeOrder());
    static final int N = 25_000_000;

    static void addTo(ByteBuffer memory, int offset) {
        for (int i = 0; i < N; i++) LONG.setVolatile(memory, offset, (long) LONG.getVolatile(memory, offset) + 1);
        if ((long) LONG.getVolatile(memory, offset) != N) throw new AssertionError("an update was lost");
    }

    static long millis(int pairs, int distance) throws InterruptedException {
        List<Thread> threads = new ArrayList<>();
        for (int p = 0; p < pairs; p++) {
            ByteBuffer memory = ByteBuffer.allocateDirect(2048).alignedSlice(512);  // starts at a multiple of 512 bytes
            threads.add(new Thread(() -> addTo(memory, 0)));
            threads.add(new Thread(() -> addTo(memory, distance)));
        }
        long t0 = System.nanoTime();
        for (Thread t : threads) t.start();
        for (Thread t : threads) t.join();
        return (System.nanoTime() - t0) / 1_000_000;
    }

    public static void main(String[] args) throws InterruptedException {
        int pairs = args.length > 0 ? Integer.parseInt(args[0]) : 1;
        millis(pairs, 512);                                                         // warm-up, with no line in common
        for (int distance : new int[] {8, 32, 64, 120, 128, 256}) {
            long[] ms = new long[5];
            for (int i = 0; i < ms.length; i++) ms[i] = millis(pairs, distance);
            java.util.Arrays.sort(ms);
            System.out.printf("%3d bytes apart: %5d ms   (lowest %d, highest %d)%n", distance, ms[2], ms[0], ms[4]);
        }
    }
}
