package workbench.nio.l01;

import java.io.IOException;
import java.lang.management.ManagementFactory;
import java.lang.management.ThreadMXBean;
import java.net.InetAddress;
import java.net.ServerSocket;
import java.net.Socket;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicReference;

/**
 * Opens N idle connections to a blocking server, and counts the platform threads that they hold.
 * First with one platform thread for each connection, then with one virtual thread for each connection.
 * Args: [clients, default 2000] [seconds to hold the connections open, default 0]
 */
public class ThreadPerConnectionDemo {
    public static void main(String[] args) throws Exception {
        int clients = args.length > 0 ? Integer.parseInt(args[0]) : 2_000;
        int holdSeconds = args.length > 1 ? Integer.parseInt(args[1]) : 0;
        run("platform thread per connection", Executors.newCachedThreadPool(), clients, holdSeconds);
        run("virtual thread per connection", Executors.newVirtualThreadPerTaskExecutor(), clients, holdSeconds);
    }

    static void run(String label, ExecutorService handlers, int clients, int holdSeconds) throws Exception {
        ThreadMXBean mx = ManagementFactory.getThreadMXBean();   // counts platform threads only
        int before = mx.getThreadCount();
        List<Thread> handlerThreads = new CopyOnWriteArrayList<>();
        AtomicReference<Throwable> failure = new AtomicReference<>();
        List<Socket> open = new ArrayList<>();
        try (ServerSocket server = new ServerSocket(0, 128, InetAddress.getLoopbackAddress())) {
            Thread acceptor = new Thread(() -> {
                try {
                    while (true) {
                        Socket s = server.accept();             // waits until a client connects
                        handlers.execute(() -> {                // one task for each connection
                            handlerThreads.add(Thread.currentThread());
                            try (s) {
                                s.getInputStream().read();      // blocks until the client sends a byte or closes
                            } catch (IOException ignored) { }
                        });
                    }
                } catch (IOException serverClosed) {
                } catch (Throwable t) {
                    failure.set(t);                             // the pool did not start one more thread
                }
            }, "acceptor");
            acceptor.setDaemon(true);
            acceptor.start();

            while (open.size() < clients && failure.get() == null) {
                // the server keeps only 128 connections that wait for accept(), so do not run far ahead of it
                if (open.size() - handlerThreads.size() < 100) open.add(new Socket(InetAddress.getLoopbackAddress(), server.getLocalPort()));
                else Thread.sleep(1);
            }
            while (handlerThreads.size() < open.size() && failure.get() == null) Thread.sleep(10);

            System.out.println(label + ":");
            if (failure.get() == null) System.out.printf("   %,d idle clients connected%n", clients);
            else System.out.printf("   stopped at %,d handler threads: %s%n", handlerThreads.size(), failure.get());
            System.out.printf("   platform threads: %,d before, %,d now%n", before, mx.getThreadCount());
            System.out.printf("   a handler blocked in read() reports state %s%n", handlerThreads.get(0).getState());
            if (holdSeconds > 0) {
                System.out.printf("   holding the connections for %d s (pid %d)%n", holdSeconds, ProcessHandle.current().pid());
                Thread.sleep(holdSeconds * 1_000L);
            }
        } finally {
            for (Socket s : open) {
                try (s) {
                    s.setSoLinger(true, 0);   // close with a reset: the port of the client is free at once
                } catch (IOException ignored) { }
            }
        }
        handlers.shutdown();
        for (Thread t : handlerThreads) t.join();   // the next count starts after these threads end
    }
}
