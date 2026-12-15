package workbench.nio.l02;

import java.io.IOException;
import java.io.InputStream;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.Socket;
import java.net.StandardSocketOptions;
import java.nio.ByteBuffer;
import java.nio.channels.SelectionKey;
import java.nio.channels.Selector;
import java.nio.channels.ServerSocketChannel;
import java.nio.channels.SocketChannel;
import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;
import java.util.Random;

/**
 * An echo server on one selector thread, with counters. A slow client sends 4 MiB and reads the echo.
 * Three versions of serve(): the correct one, one that calls clear() after the write, and one that closes at EOF.
 * Args: [correct | clear | close-at-eof] [fast], default: all three versions. With "fast", the client does not sleep.
 */
public class EchoLoopDemo {
    static final int PAYLOAD = 4 * 1024 * 1024;
    static boolean slowClient = true;

    static final class Conn {
        final ByteBuffer buf = ByteBuffer.allocateDirect(16 * 1024);   // in write mode between two calls of serve()
        boolean eof;                                                   // the client closed its side
    }

    final String version;
    int selects, partialWrites, writeOn, readOff;

    EchoLoopDemo(String version) {
        this.version = version;
    }

    public static void main(String[] args) throws Exception {
        List<String> versions = new ArrayList<>(List.of(args));
        if (versions.remove("fast")) slowClient = false;
        if (versions.isEmpty()) versions = List.of("correct", "clear", "close-at-eof");
        for (String version : versions) new EchoLoopDemo(version).run();
    }

    void serve(SelectionKey key) throws IOException {
        SocketChannel ch = (SocketChannel) key.channel();
        Conn conn = (Conn) key.attachment();
        if (key.isReadable() && ch.read(conn.buf) < 0) conn.eof = true;   // -1: the client sends no more
        conn.buf.flip();                                                  // read mode: the bytes that we hold
        if (conn.buf.hasRemaining()) {
            ch.write(conn.buf);                                           // sends what the kernel accepts
            if (conn.buf.hasRemaining()) partialWrites++;
        }
        if (version.equals("clear")) conn.buf.clear();                    // BUG: forgets the bytes that did not go
        else conn.buf.compact();                                          // keeps them at the front, write mode
        boolean pending = conn.buf.position() > 0;
        if (conn.eof && (!pending || version.equals("close-at-eof"))) {   // BUG in close-at-eof: bytes still wait
            ch.close();
            return;
        }
        int ops = 0;
        if (!conn.eof && conn.buf.hasRemaining()) ops |= SelectionKey.OP_READ;   // a full buffer: stop the reads
        else if (!conn.eof) readOff++;
        if (pending) { ops |= SelectionKey.OP_WRITE; writeOn++; }                // only while bytes wait
        key.interestOps(ops);
    }

    void loop(Selector selector, ServerSocketChannel server) {
        try {
            while (true) {
                selector.select();
                selects++;
                Iterator<SelectionKey> it = selector.selectedKeys().iterator();
                while (it.hasNext()) {
                    SelectionKey key = it.next();
                    it.remove();                                          // the selector does not remove a handled key
                    if (key.isAcceptable()) {
                        SocketChannel ch = server.accept();
                        ch.configureBlocking(false);
                        ch.setOption(StandardSocketOptions.SO_SNDBUF, 8 * 1024);
                        ch.register(selector, SelectionKey.OP_READ, new Conn());
                    } else {
                        serve(key);
                    }
                }
            }
        } catch (IOException | RuntimeException closed) {
            // the selector closed: the run is at its end
        }
    }

    void run() throws Exception {
        byte[] payload = new byte[PAYLOAD];
        new Random(42).nextBytes(payload);
        try (Selector selector = Selector.open(); ServerSocketChannel server = ServerSocketChannel.open()) {
            server.bind(new InetSocketAddress(InetAddress.getLoopbackAddress(), 0));
            server.configureBlocking(false);
            server.register(selector, SelectionKey.OP_ACCEPT);
            Thread loop = new Thread(() -> loop(selector, server), "echo-loop");
            loop.setDaemon(true);
            loop.start();

            int back = 0;
            boolean same = true;
            try (Socket client = new Socket()) {
                client.setReceiveBufferSize(4 * 1024);
                client.connect(server.getLocalAddress());
                Thread writer = new Thread(() -> {                        // write and read at the same time
                    try {
                        client.getOutputStream().write(payload);
                        client.shutdownOutput();                          // "no more bytes from me"
                    } catch (IOException ignored) { }
                });
                writer.start();
                InputStream in = client.getInputStream();
                byte[] chunk = new byte[8 * 1024];
                int n;
                while ((n = in.read(chunk)) >= 0) {
                    for (int i = 0; i < n; i++) same &= chunk[i] == payload[back + i];
                    back += n;
                    if (slowClient) Thread.sleep(1);                      // a slow reader
                }
                writer.join();
            }
            System.out.printf("%-12s: %,d of %,d bytes came back%s. %,d selects, %,d partial writes, OP_WRITE on after %,d passes, OP_READ off after %,d passes%n",
                    version, back, PAYLOAD, same ? "" : " (not the same bytes)", selects, partialWrites, writeOn, readOff);
        }
    }
}
