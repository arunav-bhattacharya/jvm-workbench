package workbench.nio.l08;

import java.io.IOException;
import java.io.RandomAccessFile;
import java.lang.management.ManagementFactory;
import java.lang.management.ThreadMXBean;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.channels.ServerSocketChannel;
import java.nio.channels.SocketChannel;
import java.nio.file.Files;
import java.nio.file.Path;

/**
 * Sends a file over a loopback socket twice: with FileChannel.transferTo, and with read and write through a heap buffer.
 * For each way: the time, the calls of the sender, the bytes that went through a buffer of the program,
 * and the CPU time of the sender thread. Arg: MiB (default 64).
 */
public class ZeroCopyDemo {
    public static void main(String[] args) throws Exception {
        long size = (args.length > 0 ? Long.parseLong(args[0]) : 64) << 20;
        Path file = Files.createTempFile("parcel", ".bin");
        try (RandomAccessFile raf = new RandomAccessFile(file.toFile(), "rw")) {
            raf.setLength(size);
        }
        try {
            for (String mode : new String[] {"transferTo", "copy"}) send(file, size, mode);
        } finally {
            Files.delete(file);
        }
    }

    static void send(Path file, long size, String mode) throws Exception {
        ThreadMXBean threads = ManagementFactory.getThreadMXBean();
        try (ServerSocketChannel listener = ServerSocketChannel.open()
                .bind(new InetSocketAddress(InetAddress.getLoopbackAddress(), 0))) {
            Thread receiver = new Thread(() -> {                     // reads the socket to its end
                try (SocketChannel in = listener.accept()) {
                    ByteBuffer b = ByteBuffer.allocateDirect(1 << 20);
                    while (in.read(b) >= 0) b.clear();
                } catch (IOException e) {
                    e.printStackTrace();
                }
            });
            receiver.start();
            long t0 = System.nanoTime(), cpu0 = threads.getCurrentThreadCpuTime();
            long calls = 0, throughBuffer = 0;
            try (FileChannel f = FileChannel.open(file); SocketChannel out = SocketChannel.open(listener.getLocalAddress())) {
                if (mode.equals("transferTo")) {
                    long sent = 0;
                    while (sent < size) {                            // can move less than you asked for: loop
                        sent += f.transferTo(sent, size - sent, out);
                        calls++;
                    }
                } else {
                    ByteBuffer b = ByteBuffer.allocate(64 * 1024);   // 64 KiB on the heap
                    while (f.read(b) >= 0) {
                        calls++;
                        b.flip();
                        throughBuffer += b.remaining();
                        while (b.hasRemaining()) {
                            out.write(b);
                            calls++;
                        }
                        b.clear();
                    }
                }
            }
            long cpuMs = (threads.getCurrentThreadCpuTime() - cpu0) / 1_000_000;
            receiver.join();
            System.out.printf("%-10s %d MiB in %3d ms, %,5d calls, %,10d bytes through a buffer of the program, sender CPU %2d ms%n",
                    mode, size >> 20, (System.nanoTime() - t0) / 1_000_000, calls, throughBuffer, cpuMs);
        }
    }
}
