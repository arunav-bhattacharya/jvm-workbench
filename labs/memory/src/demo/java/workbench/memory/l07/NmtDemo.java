package workbench.memory.l07;

import workbench.memory.Jvm;

import javax.management.ObjectName;
import java.lang.management.ManagementFactory;
import java.nio.ByteBuffer;
import java.util.List;
import java.util.concurrent.CountDownLatch;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Native Memory Tracking in a child JVM: the summary at the start, and then what changed after a direct buffer of 64 MB
 * and 100 more threads. Then a direct buffer that is larger than -XX:MaxDirectMemorySize.
 */
public class NmtDemo {
    static final Pattern ROW = Pattern.compile("^-?\\s*(Total|[A-Z][\\w ]+?):? \\(?reserved=(\\d+)MB(?: ([+-]\\d+)MB)?, committed=(\\d+)MB(?: ([+-]\\d+)MB)?");

    static String nativeMemory(String... options) throws Exception {           // the same as: jcmd <pid> VM.native_memory <options>
        return (String) ManagementFactory.getPlatformMBeanServer().invoke(
                new ObjectName("com.sun.management:type=DiagnosticCommand"), "vmNativeMemory",
                new Object[] {options}, new String[] {String[].class.getName()});
    }

    public static void main(String[] args) throws Exception {
        if (args.length == 0) {
            Jvm.run(List.of("-Xmx256m", "-XX:NativeMemoryTracking=summary"), NmtDemo.class.getName(), "track");
            Jvm.run(List.of("-Xmx256m", "-XX:MaxDirectMemorySize=32m"), NmtDemo.class.getName(), "limit");
            return;
        }
        if (args[0].equals("limit")) {
            try {
                ByteBuffer.allocateDirect(64 * 1024 * 1024);
            } catch (OutOfMemoryError e) {
                System.out.println("with -XX:MaxDirectMemorySize=32m: " + e);
            }
            return;
        }
        System.out.println("at the start, committed:");
        for (String line : nativeMemory("summary", "scale=MB").lines().toList()) {
            Matcher m = ROW.matcher(line);
            if (m.find() && !m.group(4).equals("0")) System.out.printf("  %-20s %5s MB%n", m.group(1), m.group(4));
        }
        nativeMemory("baseline");

        ByteBuffer direct = ByteBuffer.allocateDirect(64 * 1024 * 1024);         // network code often keeps its data in these
        CountDownLatch never = new CountDownLatch(1);
        for (int i = 0; i < 100; i++) {
            Thread t = new Thread(() -> { try { never.await(); } catch (InterruptedException e) { } });
            t.setDaemon(true);
            t.start();
        }
        System.out.println("what changed after a direct buffer of " + direct.capacity() / 1024 / 1024 + " MB and 100 threads:");
        for (String line : nativeMemory("summary.diff", "scale=MB").lines().toList()) {
            Matcher m = ROW.matcher(line);
            if (m.find() && (m.group(3) != null || m.group(5) != null))
                System.out.printf("  %-20s committed %4s MB, reserved %5s MB%n", m.group(1), m.group(5) == null ? "0" : m.group(5), m.group(3) == null ? "0" : m.group(3));
        }
    }
}
