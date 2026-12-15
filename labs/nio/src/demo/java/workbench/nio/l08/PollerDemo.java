package workbench.nio.l08;

import java.io.IOException;
import java.net.InetAddress;
import java.net.ServerSocket;
import java.net.Socket;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.concurrent.CountDownLatch;
import java.util.stream.Collectors;

/**
 * N virtual threads, each blocked in Socket.read(). Which platform threads does the JVM have in that time,
 * and where does a blocked reader wait?
 * Args: [N, default 2000] [seconds to wait before the data arrives, default 0]
 */
public class PollerDemo {
    public static void main(String[] args) throws Exception {
        int n = args.length > 0 ? Integer.parseInt(args[0]) : 2_000;
        int holdSeconds = args.length > 1 ? Integer.parseInt(args[1]) : 0;
        System.out.println("java " + System.getProperty("java.version") + ", os=" + System.getProperty("os.name")
                + ", cpus=" + Runtime.getRuntime().availableProcessors() + ", pid=" + ProcessHandle.current().pid());
        try (ServerSocket server = new ServerSocket(0, 50, InetAddress.getLoopbackAddress())) {
            CountDownLatch done = new CountDownLatch(n);
            List<Socket> accepted = new ArrayList<>();
            List<Thread> readers = new ArrayList<>();
            for (int i = 0; i < n; i++) {                            // one connection after the other: the backlog stays small
                Socket s = new Socket(InetAddress.getLoopbackAddress(), server.getLocalPort());
                accepted.add(server.accept());
                readers.add(Thread.ofVirtual().name("reader-" + i).start(() -> {
                    try (s) {
                        s.getInputStream().read();                   // blocks: the JDK parks this virtual thread
                    } catch (IOException e) {
                        e.printStackTrace();
                    } finally {
                        done.countDown();
                    }
                }));
            }
            Thread.sleep(500);                                       // each reader is in read() now

            Map<String, Long> platform = Thread.getAllStackTraces().keySet().stream()   // platform threads only
                    .collect(Collectors.groupingBy(t -> t.getName().replaceAll("\\d+", "N"), TreeMap::new, Collectors.counting()));
            System.out.println(n + " virtual threads blocked in read(); platform threads: "
                    + platform.values().stream().mapToLong(Long::longValue).sum());
            platform.forEach((name, count) -> System.out.println("   " + count + " x " + name));

            System.out.println("the stack of reader-0, state " + readers.get(0).getState() + ":");
            String last = "";
            for (StackTraceElement frame : readers.get(0).getStackTrace()) {
                String at = frame.getClassName() + "." + frame.getMethodName();
                if (!at.equals(last) && at.matches(".*(VirtualThread\\.park|Poller\\.poll|NioSocketImpl\\.(park|implRead)|PollerDemo).*")) {
                    System.out.println("   " + at);
                }
                last = at;
            }
            if (holdSeconds > 0) {
                System.out.println("waiting " + holdSeconds + " s: try jcmd " + ProcessHandle.current().pid() + " Thread.vthread_pollers");
                Thread.sleep(holdSeconds * 1_000L);
            }

            long t0 = System.nanoTime();
            for (Socket s : accepted) s.getOutputStream().write(1);   // data arrives: each reader continues
            done.await();
            System.out.printf("wrote 1 byte to each socket: all %,d readers continued and ended in %d ms%n",
                    n, (System.nanoTime() - t0) / 1_000_000);
            for (Socket s : accepted) s.close();
        }
    }
}
