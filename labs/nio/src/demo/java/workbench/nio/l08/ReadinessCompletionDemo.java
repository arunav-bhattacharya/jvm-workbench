package workbench.nio.l08;

import java.io.IOException;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.nio.ByteBuffer;
import java.nio.channels.AsynchronousSocketChannel;
import java.nio.channels.CompletionHandler;
import java.nio.channels.SelectionKey;
import java.nio.channels.Selector;
import java.nio.channels.ServerSocketChannel;
import java.nio.channels.SocketChannel;
import java.nio.channels.spi.AsynchronousChannelProvider;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.CountDownLatch;

/**
 * Two shapes of an I/O interface, with two APIs of the JDK. A peer sends 11 bytes after 200 ms.
 * Readiness: a Selector says that the socket is ready, and then your thread calls read.
 * Completion: you give the buffer first, and a handler runs when the bytes are in the buffer.
 * This demo shows the two shapes. It does not run epoll on macOS, and it does not run io_uring.
 */
public class ReadinessCompletionDemo {
    public static void main(String[] args) throws Exception {
        readiness();
        completion();
    }

    static void sendLater(SocketChannel peer) {
        Thread.ofPlatform().daemon().start(() -> {
            try {
                Thread.sleep(200);
                peer.write(ByteBuffer.wrap("parcel-0042".getBytes(StandardCharsets.UTF_8)));
            } catch (IOException | InterruptedException e) {
                e.printStackTrace();
            }
        });
    }

    static long ms(long t0) {
        return (System.nanoTime() - t0) / 1_000_000;
    }

    static void readiness() throws Exception {
        try (ServerSocketChannel listener = ServerSocketChannel.open().bind(new InetSocketAddress(InetAddress.getLoopbackAddress(), 0));
             Selector selector = Selector.open();
             SocketChannel client = SocketChannel.open(listener.getLocalAddress());
             SocketChannel peer = listener.accept()) {
            client.configureBlocking(false);
            client.register(selector, SelectionKey.OP_READ);
            ByteBuffer buffer = ByteBuffer.allocate(64);
            System.out.println("readiness:  " + selector.getClass().getName());
            sendLater(peer);
            long t0 = System.nanoTime();
            int ready = selector.select();                           // the event: this socket is ready
            System.out.printf("readiness:  select() returned %d key after %d ms, and the buffer has %d bytes%n", ready, ms(t0), buffer.position());
            int n = client.read(buffer);                             // your thread moves the bytes
            System.out.printf("readiness:  read() then moved %d bytes on thread %s%n", n, Thread.currentThread().getName());
        }
    }

    static void completion() throws Exception {
        try (ServerSocketChannel listener = ServerSocketChannel.open().bind(new InetSocketAddress(InetAddress.getLoopbackAddress(), 0));
             AsynchronousSocketChannel client = AsynchronousSocketChannel.open()) {
            client.connect(listener.getLocalAddress()).get();
            try (SocketChannel peer = listener.accept()) {
                ByteBuffer buffer = ByteBuffer.allocate(64);
                CountDownLatch done = new CountDownLatch(1);
                System.out.println("completion: " + AsynchronousChannelProvider.provider().getClass().getName());
                sendLater(peer);
                long t0 = System.nanoTime();
                client.read(buffer, null, new CompletionHandler<Integer, Void>() {   // the request: read into this buffer
                    @Override public void completed(Integer n, Void attachment) {   // the event: done, n bytes
                        System.out.printf("completion: completed(%d) ran after %d ms on thread %s, and the buffer has %d bytes%n",
                                n, ms(t0), Thread.currentThread().getName(), buffer.position());
                        done.countDown();
                    }
                    @Override public void failed(Throwable failure, Void attachment) {
                        failure.printStackTrace();
                        done.countDown();
                    }
                });
                System.out.printf("completion: read(buffer, handler) returned after %d ms, and the buffer has %d bytes%n", ms(t0), buffer.position());
                done.await();
            }
        }
    }
}
