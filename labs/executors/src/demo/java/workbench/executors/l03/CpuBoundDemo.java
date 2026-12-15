package workbench.executors.l03;

import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.List;
import java.util.TreeSet;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;

/** The same CPU-bound job (96 hashing tasks) on pools from 1 thread to 4 threads for each core. */
public class CpuBoundDemo {
    // pure computation: a SHA-256 checksum of 16 MB, like fingerprinting a big file. No waiting, no locks.
    static long hash(long seed) throws Exception {
        MessageDigest sha = MessageDigest.getInstance("SHA-256");
        byte[] block = new byte[16 * 1024];
        block[0] = (byte) seed;
        for (int i = 0; i < 1_000; i++) sha.update(block);
        return sha.digest()[0];
    }

    public static void main(String[] args) throws Exception {
        int cores = Runtime.getRuntime().availableProcessors();
        System.out.println("availableProcessors() = " + cores);
        for (int i = 0; i < 20; i++) hash(i);               // warm up the JIT
        // the pool sizes, in order and with no size twice: 1, 2, 4, the cores, 2 x cores, 4 x cores
        for (int threads : new TreeSet<>(List.of(1, 2, 4, cores, 2 * cores, 4 * cores))) {
            long t0 = System.nanoTime();
            long sum = 0;
            try (ExecutorService pool = Executors.newFixedThreadPool(threads)) {
                List<Future<Long>> parts = new ArrayList<>();
                for (int task = 0; task < 96; task++) {
                    long seed = task;
                    parts.add(pool.submit(() -> hash(seed)));
                }
                for (Future<Long> f : parts) sum += f.get();
            }
            System.out.printf("%3d threads: %,5d ms   (checksum %d)%n", threads, (System.nanoTime() - t0) / 1_000_000, sum);
        }
    }
}
