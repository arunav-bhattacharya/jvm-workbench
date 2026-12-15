package workbench.nio.l01;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.lang.management.ManagementFactory;
import java.lang.management.ThreadMXBean;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.Socket;
import java.nio.ByteBuffer;
import java.nio.channels.SelectionKey;
import java.nio.channels.Selector;
import java.nio.channels.ServerSocketChannel;
import java.nio.channels.SocketChannel;
import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;

import static java.nio.charset.StandardCharsets.UTF_8;

/**
 * One thread watches N idle connections. It asks the kernel which connections are ready,
 * and it serves only those. The lesson on the Selector explains each line of the loop.
 * Args: [clients, default 2000]
 */
public class ReadinessDemo {
    public static void main(String[] args) throws Exception {
        int clients = args.length > 0 ? Integer.parseInt(args[0]) : 2_000;
        ThreadMXBean mx = ManagementFactory.getThreadMXBean();   // counts platform threads only
        int before = mx.getThreadCount();
        AtomicInteger accepted = new AtomicInteger();
        List<Socket> open = new ArrayList<>();

        try (Selector selector = Selector.open(); ServerSocketChannel server = ServerSocketChannel.open()) {
            server.bind(new InetSocketAddress(InetAddress.getLoopbackAddress(), 0), 128);
            server.configureBlocking(false);
            server.register(selector, SelectionKey.OP_ACCEPT);
            System.out.println("the selector of this computer: " + selector.getClass().getSimpleName());

            Thread loop = new Thread(() -> {
                ByteBuffer buffer = ByteBuffer.allocate(256);
                try {
                    while (true) {
                        int ready = selector.select();              // the one place where this thread waits
                        Iterator<SelectionKey> keys = selector.selectedKeys().iterator();
                        while (keys.hasNext()) {
                            SelectionKey key = keys.next();
                            keys.remove();
                            if (key.isAcceptable()) {
                                SocketChannel client = server.accept();
                                client.configureBlocking(false);    // a read on this channel never waits
                                client.register(selector, SelectionKey.OP_READ);
                                accepted.incrementAndGet();
                            } else if (key.isReadable()) {
                                SocketChannel client = (SocketChannel) key.channel();
                                buffer.clear();
                                int n = client.read(buffer);
                                if (n < 0) { client.close(); continue; }
                                System.out.printf("   select() returned %d ready channel of %,d, and the loop read %d bytes%n",
                                        ready, selector.keys().size() - 1, n);
                                buffer.flip();
                                client.write(buffer);               // echo
                            }
                        }
                    }
                } catch (IOException | RuntimeException closed) {
                    // the selector closed: the demo is at its end
                }
            }, "event-loop");
            loop.setDaemon(true);
            loop.start();

            while (open.size() < clients) {
                // the server keeps only 128 connections that wait for accept(), so do not run far ahead of it
                if (open.size() - accepted.get() < 100) open.add(new Socket(InetAddress.getLoopbackAddress(), server.socket().getLocalPort()));
                else Thread.sleep(1);
            }
            while (accepted.get() < clients) Thread.sleep(10);
            System.out.printf("%,d idle clients connected. Platform threads: %d before, %d now%n", clients, before, mx.getThreadCount());

            Socket one = open.get(clients / 2);
            System.out.printf("client %,d sends one line%n", clients / 2);
            one.getOutputStream().write("ping\n".getBytes(UTF_8));
            String reply = new BufferedReader(new InputStreamReader(one.getInputStream(), UTF_8)).readLine();
            System.out.printf("client %,d got: %s%n", clients / 2, reply);
        } finally {
            for (Socket s : open) {
                try (s) {
                    s.setSoLinger(true, 0);   // close with a reset: the port of the client is free at once
                } catch (IOException ignored) { }
            }
        }
    }
}
