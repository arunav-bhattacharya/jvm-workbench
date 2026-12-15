package workbench.memory.l06;

import java.nio.ByteBuffer;
import java.util.ArrayList;
import java.util.List;

/**
 * Plays the kernel of a container. It starts a JVM, reads the memory of the process, and kills the process when it is
 * over a limit of 256 MB. The same work runs with three sizes of the heap.
 */
public class KilledDemo {
    static final int LIMIT_MB = 256;
    static volatile Object sink;

    /** The work: 60 MB of data that stays, a direct buffer of 64 MB, and 8 GB of garbage. */
    static void work() {
        Runtime.getRuntime().addShutdownHook(new Thread(() -> System.out.println("  program: the shutdown hook runs")));
        ByteBuffer direct = ByteBuffer.allocateDirect(64 * 1024 * 1024);
        List<byte[]> live = new ArrayList<>();
        for (int i = 0; i < 60; i++) live.add(new byte[1024 * 1024 - 16]);
        for (int i = 0; i < 80_000; i++) sink = new byte[100 * 1024];
        System.out.println("  program: the work is done, " + live.size() + " MB of arrays and a buffer of " + direct.capacity() / 1024 / 1024 + " MB");
    }

    public static void main(String[] args) throws Exception {
        if (args.length > 0) {
            work();
            return;
        }
        for (String heap : List.of("-Xmx256m", "-Xmx128m", "-Xmx48m")) {
            System.out.println("limit " + LIMIT_MB + " MB for the process, " + heap);
            Process jvm = new ProcessBuilder(ProcessHandle.current().info().command().orElse("java"), heap, "-XX:+UseG1GC",
                    "-cp", System.getProperty("java.class.path"), KilledDemo.class.getName(), "work").inheritIO().start();
            long largest = 0;
            while (jvm.isAlive()) {
                largest = Math.max(largest, FootprintDemo.residentMb(jvm.pid()));
                if (largest > LIMIT_MB) jvm.destroyForcibly();           // SIGKILL, the signal of the OOM killer
                Thread.sleep(20);
            }
            System.out.printf("  kernel:  exit code %d, the process had %d MB%n", jvm.waitFor(), largest);
        }
    }
}
