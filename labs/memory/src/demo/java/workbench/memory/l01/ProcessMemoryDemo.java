package workbench.memory.l01;

import workbench.memory.Jvm;

import javax.management.ObjectName;
import java.lang.management.ManagementFactory;
import java.nio.ByteBuffer;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CountDownLatch;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Starts a child JVM with -Xmx256m that holds 100 MB of arrays, 50 more threads and a 64 MB direct buffer.
 * Then it prints the JVM's own account of its memory (Native Memory Tracking, NMT).
 */
public class ProcessMemoryDemo {
    static final int MB = 1024 * 1024;
    static final Pattern AREA = Pattern.compile("^-?\\s*(Total|[A-Z][\\w ]+?):? \\(?reserved=\\d+KB, committed=(\\d+)KB");

    public static void main(String[] args) throws Exception {
        if (args.length == 0) {
            Jvm.run(List.of("-Xmx256m", "-XX:+UseG1GC", "-XX:NativeMemoryTracking=summary"), ProcessMemoryDemo.class.getName(), "child");
            return;
        }
        List<byte[]> arrays = new ArrayList<>();
        for (int i = 0; i < 200; i++) arrays.add(new byte[MB / 2]);          // 100 MB on the heap
        ByteBuffer direct = ByteBuffer.allocateDirect(64 * MB);              // 64 MB outside the heap
        CountDownLatch never = new CountDownLatch(1);
        for (int i = 0; i < 50; i++) {
            Thread.ofPlatform().daemon().start(() -> { try { never.await(); } catch (InterruptedException e) { } });
        }

        String report = (String) ManagementFactory.getPlatformMBeanServer().invoke(
                new ObjectName("com.sun.management:type=DiagnosticCommand"), "vmNativeMemory",
                new Object[] {new String[] {"summary"}}, new String[] {String[].class.getName()});
        for (String line : report.lines().toList()) {
            Matcher m = AREA.matcher(line);
            if (m.find() && Long.parseLong(m.group(2)) >= 1024) {            // leave out the areas under 1 MB
                System.out.printf("%-20s committed %6.1f MB%n", m.group(1), Long.parseLong(m.group(2)) / 1024.0);
            }
        }
        System.out.println("arrays " + arrays.size() + ", buffer " + direct.capacity() / MB + " MB, live threads "
                + ManagementFactory.getThreadMXBean().getThreadCount());
    }
}
