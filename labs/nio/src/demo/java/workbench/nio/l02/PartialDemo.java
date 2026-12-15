package workbench.nio.l02;

import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.Socket;
import java.net.StandardSocketOptions;
import java.nio.ByteBuffer;
import java.nio.channels.ServerSocketChannel;
import java.nio.channels.SocketChannel;

import static java.nio.charset.StandardCharsets.US_ASCII;

/** A non-blocking read and a non-blocking write move only the bytes that the kernel buffers allow now. */
public class PartialDemo {
    public static void main(String[] args) throws Exception {
        try (ServerSocketChannel server = ServerSocketChannel.open()) {
            server.bind(new InetSocketAddress(InetAddress.getLoopbackAddress(), 0));
            try (Socket client = new Socket()) {
                client.setReceiveBufferSize(4 * 1024);              // a small buffer on the side of the client
                client.connect(server.getLocalAddress());
                try (SocketChannel ch = server.accept()) {
                    ch.configureBlocking(false);                    // from here, no call on ch waits
                    ch.setOption(StandardSocketOptions.SO_SNDBUF, 8 * 1024);
                    ByteBuffer in = ByteBuffer.allocate(1024);

                    System.out.println("read, and the client sent nothing     -> " + ch.read(in));

                    client.getOutputStream().write("line one\n".getBytes(US_ASCII));
                    client.getOutputStream().write("line two\n".getBytes(US_ASCII));
                    Thread.sleep(50);
                    System.out.println("the client sent 2 lines in 2 writes   -> one read of " + ch.read(in) + " bytes");

                    StringBuilder reads = new StringBuilder();
                    for (String piece : new String[] {"line", " thr", "ee\n"}) {
                        client.getOutputStream().write(piece.getBytes(US_ASCII));
                        Thread.sleep(50);
                        reads.append(ch.read(in)).append(' ');
                    }
                    System.out.println("the client sent 1 line in 3 writes    -> three reads of " + reads.toString().trim() + " bytes");

                    ByteBuffer out = ByteBuffer.allocate(1024 * 1024);  // 1 MiB to send; the client does not read
                    System.out.printf("write of %,d bytes            -> sent %,d%n", out.capacity(), ch.write(out));
                    int more = 0, writes = 0, n;
                    do {                                                // write until the kernel accepts nothing
                        Thread.sleep(20);
                        n = ch.write(out);
                        more += n;
                        writes++;
                    } while (n > 0);
                    System.out.printf("%d more writes, the client reads nothing -> sent %,d, and the last write sent 0%n", writes, more);
                    System.out.printf("bytes that stay in your buffer        -> %,d%n", out.remaining());

                    client.getInputStream().readNBytes(64 * 1024);      // now the client reads 64 KiB
                    Thread.sleep(50);
                    System.out.printf("write after the client read 65,536    -> sent %,d%n", ch.write(out));

                    client.shutdownOutput();                            // the client says: no more bytes from me
                    Thread.sleep(50);
                    in.clear();
                    System.out.println("read after the client closed its side -> " + ch.read(in));
                }
            }
        }
    }
}
