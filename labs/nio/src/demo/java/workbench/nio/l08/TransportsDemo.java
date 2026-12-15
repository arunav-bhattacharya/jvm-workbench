package workbench.nio.l08;

import io.netty.bootstrap.ServerBootstrap;
import io.netty.channel.Channel;
import io.netty.channel.ChannelFutureListener;
import io.netty.channel.ChannelHandlerContext;
import io.netty.channel.ChannelInboundHandlerAdapter;
import io.netty.channel.DefaultFileRegion;
import io.netty.channel.EventLoopGroup;
import io.netty.channel.IoHandlerFactory;
import io.netty.channel.MultiThreadIoEventLoopGroup;
import io.netty.channel.ServerChannel;
import io.netty.channel.epoll.Epoll;
import io.netty.channel.epoll.EpollIoHandler;
import io.netty.channel.epoll.EpollServerSocketChannel;
import io.netty.channel.kqueue.KQueue;
import io.netty.channel.kqueue.KQueueIoHandler;
import io.netty.channel.kqueue.KQueueServerSocketChannel;
import io.netty.channel.nio.NioIoHandler;
import io.netty.channel.socket.nio.NioServerSocketChannel;
import io.netty.channel.uring.IoUring;
import io.netty.channel.uring.IoUringIoHandler;
import io.netty.channel.uring.IoUringServerSocketChannel;

import java.io.InputStream;
import java.io.RandomAccessFile;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.Socket;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.concurrent.TimeUnit;

/**
 * Sends a 32 MiB file with a DefaultFileRegion of Netty on each transport that this computer has.
 * Args, in any order: the name of one transport (nio, epoll, kqueue, io_uring; default: each one), and the number of rounds (default 3).
 * nio, epoll and kqueue report readiness. io_uring reports completion. epoll and io_uring are for Linux, and kqueue is for macOS.
 */
public class TransportsDemo {
    public static void main(String[] args) throws Exception {
        String only = null;
        int rounds = 3;
        for (String arg : args) {
            if (arg.matches("\\d+")) rounds = Integer.parseInt(arg);
            else only = arg;
        }
        if (only != null && !List.of("nio", "epoll", "kqueue", "io_uring").contains(only)) {
            System.out.println("no transport with the name " + only + ": use nio, epoll, kqueue or io_uring");
            return;
        }
        long size = 32L << 20;
        Path file = Files.createTempFile("parcel", ".bin");
        try (RandomAccessFile raf = new RandomAccessFile(file.toFile(), "rw")) {
            raf.setLength(size);
        }
        String os = System.getProperty("os.name");
        try {
            System.out.println("os=" + os + ", " + rounds + " rounds of 32 MiB for each transport");
            if (only == null || only.equals("nio")) {
                for (int round = 0; round < rounds; round++) send("nio", NioIoHandler.newFactory(), NioServerSocketChannel.class, file, size);
            }
            if (only == null || only.equals("epoll")) {
                if (!Epoll.isAvailable()) System.out.println("epoll    not available on " + os + ": " + root(Epoll.unavailabilityCause()));
                else for (int round = 0; round < rounds; round++) send("epoll", EpollIoHandler.newFactory(), EpollServerSocketChannel.class, file, size);
            }
            if (only == null || only.equals("kqueue")) {
                if (!KQueue.isAvailable()) System.out.println("kqueue   not available on " + os + ": " + root(KQueue.unavailabilityCause()));
                else for (int round = 0; round < rounds; round++) send("kqueue", KQueueIoHandler.newFactory(), KQueueServerSocketChannel.class, file, size);
            }
            if (only == null || only.equals("io_uring")) {
                if (!IoUring.isAvailable()) System.out.println("io_uring not available on " + os + ": " + root(IoUring.unavailabilityCause()));
                else for (int round = 0; round < rounds; round++) send("io_uring", IoUringIoHandler.newFactory(), IoUringServerSocketChannel.class, file, size);
            }
        } finally {
            Files.delete(file);
        }
    }

    /** The first line of the deepest cause. */
    static String root(Throwable t) {
        while (t.getCause() != null) t = t.getCause();
        String message = String.valueOf(t.getMessage()).lines().findFirst().orElse("");
        return t.getClass().getSimpleName() + ": " + (message.length() > 90 ? message.substring(0, 90) + "..." : message);
    }

    static void send(String name, IoHandlerFactory factory, Class<? extends ServerChannel> channelClass, Path file, long size) throws Exception {
        EventLoopGroup group = new MultiThreadIoEventLoopGroup(1, factory);   // the same group type, a different IoHandler
        try {
            Channel server = new ServerBootstrap().group(group).channel(channelClass)
                    .childHandler(new ChannelInboundHandlerAdapter() {
                        @Override
                        public void channelActive(ChannelHandlerContext ctx) {
                            ctx.writeAndFlush(new DefaultFileRegion(file.toFile(), 0, size))   // the transport sends the file
                                    .addListener(ChannelFutureListener.CLOSE);
                        }
                    })
                    .bind(InetAddress.getLoopbackAddress(), 0).sync().channel();
            long t0 = System.nanoTime(), received = 0;
            try (Socket s = new Socket(InetAddress.getLoopbackAddress(), ((InetSocketAddress) server.localAddress()).getPort())) {
                InputStream in = s.getInputStream();
                byte[] buf = new byte[1 << 16];
                int r;
                while ((r = in.read(buf)) >= 0) received += r;
            }
            System.out.printf("%-8s received %,d bytes in %d ms%n", name, received, (System.nanoTime() - t0) / 1_000_000);
            server.close().sync();
        } finally {
            group.shutdownGracefully(0, 0, TimeUnit.SECONDS).sync();
        }
    }
}
