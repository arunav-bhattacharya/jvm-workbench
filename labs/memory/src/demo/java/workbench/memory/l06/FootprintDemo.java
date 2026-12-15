package workbench.memory.l06;

import workbench.memory.Jvm;

import java.lang.management.ManagementFactory;
import java.nio.ByteBuffer;
import java.util.List;
import java.util.concurrent.CountDownLatch;

/**
 * A child JVM with -Xmx256m does what a service does: it has a direct buffer of 64 MB and 50 more threads.
 * Then it prints the heap, and the memory of the full process from the operating system (the command ps).
 */
public class FootprintDemo {
    static final int MB = 1024 * 1024;

    /** The resident memory of a process in MB: the pages that are in RAM now. Works on macOS and on Linux. */
    static long residentMb(long pid) throws Exception {
        Process ps = new ProcessBuilder("ps", "-o", "rss=", "-p", "" + pid).start();
        String kb = new String(ps.getInputStream().readAllBytes()).trim();
        return kb.isEmpty() ? 0 : Long.parseLong(kb) / 1024;
    }

    public static void main(String[] args) throws Exception {
        if (args.length == 0) {
            System.out.println("the heap is full, as after some hours of work (-XX:+AlwaysPreTouch):");
            Jvm.run(List.of("-Xmx256m", "-Xms256m", "-XX:+AlwaysPreTouch"), FootprintDemo.class.getName(), "child");
            System.out.println("the heap is almost empty, as after the start:");
            Jvm.run(List.of("-Xmx256m", "-Xms256m"), FootprintDemo.class.getName(), "child");
            return;
        }
        ByteBuffer direct = ByteBuffer.allocateDirect(64 * MB);
        CountDownLatch never = new CountDownLatch(1);
        for (int i = 0; i < 50; i++) Thread.ofPlatform().daemon().start(() -> { try { never.await(); } catch (InterruptedException e) { } });
        System.out.printf("  largest heap          %4d MB%n", Runtime.getRuntime().maxMemory() / MB);
        System.out.printf("  direct buffer         %4d MB%n", direct.capacity() / MB);
        System.out.printf("  live threads          %4d%n", ManagementFactory.getThreadMXBean().getThreadCount());
        System.out.printf("  process, from the OS  %4d MB%n", residentMb(ProcessHandle.current().pid()));
    }
}
