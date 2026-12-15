package workbench.executors.l03;

import com.sun.management.OperatingSystemMXBean;
import java.lang.management.ManagementFactory;
import java.security.MessageDigest;
import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.LongAdder;

/**
 * Tasks that compute for about 20 ms and then wait 180 ms, on pools of 1, 5, 10 and 20 threads for
 * each core. For each pool the demo prints the tasks that end in a second, the number of cores that
 * the JVM kept busy, and the average time of the compute part.
 */
public class IoBoundDemo {
    // pure computation: a SHA-256 checksum of `blocks` blocks of 16 KB
    static long hash(int blocks) throws Exception {
        MessageDigest sha = MessageDigest.getInstance("SHA-256");
        byte[] block = new byte[16 * 1024];
        for (int i = 0; i < blocks; i++) sha.update(block);
        return sha.digest()[0];
    }

    public static void main(String[] args) throws Exception {
        int cores = Runtime.getRuntime().availableProcessors();
        OperatingSystemMXBean os = (OperatingSystemMXBean) ManagementFactory.getOperatingSystemMXBean();
        for (int i = 0; i < 20; i++) hash(1_000);           // warm up the JIT
        long t = System.nanoTime();
        hash(3_000);
        int blocks = (int) (3_000 * 20 / ((System.nanoTime() - t) / 1e6));   // the blocks that take 20 ms on this machine
        System.out.println("availableProcessors() = " + cores);
        System.out.println("threads     tasks/s   cores busy   compute part");
        for (int threads : List.of(cores, 5 * cores, 10 * cores, 20 * cores)) {
            int tasks = threads * 10;
            LongAdder compute = new LongAdder();
            long cpu0 = os.getProcessCpuTime();
            long t0 = System.nanoTime();
            try (ExecutorService pool = Executors.newFixedThreadPool(threads)) {
                for (int i = 0; i < tasks; i++) {
                    pool.execute(() -> {
                        try {
                            long start = System.nanoTime();
                            hash(blocks);                   // the compute part: needs a core
                            compute.add(System.nanoTime() - start);
                            Thread.sleep(180);              // the wait part: needs no core
                        } catch (Exception e) {
                            throw new IllegalStateException(e);
                        }
                    });
                }
            }
            double seconds = (System.nanoTime() - t0) / 1e9;
            double busy = (os.getProcessCpuTime() - cpu0) / 1e9 / seconds;   // CPU seconds in each second
            System.out.printf("%7d %11.0f %7.1f of %d %11.0f ms%n", threads, tasks / seconds, busy, cores, compute.sum() / 1e6 / tasks);
        }
    }
}
