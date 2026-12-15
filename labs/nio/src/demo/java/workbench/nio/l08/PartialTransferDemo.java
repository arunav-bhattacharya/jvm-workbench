package workbench.nio.l08;

import java.io.IOException;
import java.io.RandomAccessFile;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.channels.SelectionKey;
import java.nio.channels.Selector;
import java.nio.channels.ServerSocketChannel;
import java.nio.channels.SocketChannel;
import java.nio.channels.WritableByteChannel;
import java.nio.file.Files;
import java.nio.file.Path;

/**
 * transferTo returns the number of bytes that it moved, and that can be less than you asked for.
 * 1. A non-blocking socket, and a peer that does not read: calls until one moves 0 bytes.
 * 2. The peer starts to read: a loop that waits for OP_WRITE after each call that moved 0 bytes.
 * 3. A channel that takes 4 KiB for each write: 1 MiB.
 */
public class PartialTransferDemo {
    /** Takes 4 KiB for each write at the most, as the test channel of the lab does. */
    static class Trickle implements WritableByteChannel {
        long received;
        @Override public int write(ByteBuffer src) {
            int n = Math.min(src.remaining(), 4 * 1024);
            src.position(src.position() + n);
            received += n;
            return n;
        }
        @Override public boolean isOpen() { return true; }
        @Override public void close() {}
    }

    public static void main(String[] args) throws Exception {
        long size = 64L << 20;
        Path file = Files.createTempFile("parcel", ".bin");
        try (RandomAccessFile raf = new RandomAccessFile(file.toFile(), "rw")) {
            raf.setLength(size);
        }
        try (FileChannel f = FileChannel.open(file);
             ServerSocketChannel listener = ServerSocketChannel.open().bind(new InetSocketAddress(InetAddress.getLoopbackAddress(), 0));
             SocketChannel out = SocketChannel.open(listener.getLocalAddress());
             SocketChannel peer = listener.accept();
             Selector selector = Selector.open()) {
            out.configureBlocking(false);
            long sent = 0, n;
            int call = 0;
            while ((n = f.transferTo(sent, size - sent, out)) > 0) { // the peer does not read
                sent += n;
                System.out.printf("non-blocking socket, the peer does not read: call %d moved %,9d bytes%n", ++call, n);
            }
            System.out.printf("non-blocking socket, the peer does not read: call %d moved 0 bytes, the socket is full after %,d of %,d bytes%n",
                    ++call, sent, size);

            long first = sent;
            Thread reader = new Thread(() -> {                       // now the peer reads to the end
                try {
                    ByteBuffer b = ByteBuffer.allocateDirect(1 << 20);
                    while (peer.read(b) >= 0) b.clear();
                } catch (IOException e) {
                    e.printStackTrace();
                }
            });
            reader.start();
            out.register(selector, SelectionKey.OP_WRITE);
            int calls = 0, waits = 0;
            while (sent < size) {
                n = f.transferTo(sent, size - sent, out);
                calls++;
                sent += n;
                if (n == 0) {                                        // the socket is full: wait, do not spin
                    selector.select();
                    selector.selectedKeys().clear();
                    waits++;
                }
            }
            out.close();
            reader.join();
            System.out.printf("the peer reads: %,d more calls moved the other %,d bytes, with %,d waits for OP_WRITE%n",
                    calls, size - first, waits);

            Trickle trickle = new Trickle();
            long small = 1L << 20, done = 0;
            int trickleCalls = 0;
            while (done < small) {
                done += f.transferTo(done, small - done, trickle);
                trickleCalls++;
            }
            System.out.printf("a channel that takes 4 KiB for each write: %,d calls for %,d bytes%n", trickleCalls, trickle.received);
        } finally {
            Files.delete(file);
        }
    }
}
