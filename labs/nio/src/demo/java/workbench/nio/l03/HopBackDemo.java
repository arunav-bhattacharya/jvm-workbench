package workbench.nio.l03;

import io.netty.bootstrap.ServerBootstrap;
import io.netty.channel.Channel;
import io.netty.channel.ChannelHandlerContext;
import io.netty.channel.ChannelInitializer;
import io.netty.channel.EventLoopGroup;
import io.netty.channel.MultiThreadIoEventLoopGroup;
import io.netty.channel.SimpleChannelInboundHandler;
import io.netty.channel.nio.NioIoHandler;
import io.netty.channel.socket.SocketChannel;
import io.netty.channel.socket.nio.NioServerSocketChannel;
import io.netty.handler.codec.LineBasedFrameDecoder;
import io.netty.handler.codec.string.StringDecoder;
import io.netty.handler.codec.string.StringEncoder;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.Socket;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;

import static java.nio.charset.StandardCharsets.UTF_8;

/**
 * A handler counts the requests of its connection in a plain field, and a pool of 4 threads does the work.
 * "pool": the pool thread changes the field. "hop-back": the pool thread gives the change to the event loop.
 * Args: [requests], default 100,000.
 */
public class HopBackDemo {
    static final class Counting extends SimpleChannelInboundHandler<String> {
        final ExecutorService pool;
        final boolean hopBack;
        int served;                                             // state of one connection, with no lock

        Counting(ExecutorService pool, boolean hopBack) { this.pool = pool; this.hopBack = hopBack; }

        @Override protected void channelRead0(ChannelHandlerContext ctx, String line) {
            pool.execute(() -> {                                // the slow lookup has its place here
                if (!hopBack) {
                    served++;                                   // 4 pool threads change one field
                    ctx.writeAndFlush(line + "\n");
                } else {
                    ctx.executor().execute(() -> {              // back on the event loop of the channel
                        served++;                               // one thread changes the field
                        ctx.writeAndFlush(line + "\n");
                    });
                }
            });
        }
    }

    public static void main(String[] args) throws Exception {
        int requests = args.length > 0 ? Integer.parseInt(args[0]) : 100_000;
        run(false, requests);
        run(true, requests);
    }

    static void run(boolean hopBack, int requests) throws Exception {
        EventLoopGroup group = new MultiThreadIoEventLoopGroup(1, NioIoHandler.newFactory());
        ExecutorService pool = Executors.newFixedThreadPool(4);
        Counting handler = new Counting(pool, hopBack);         // one connection, so one handler
        try {
            Channel server = new ServerBootstrap().group(group).channel(NioServerSocketChannel.class)
                    .childHandler(new ChannelInitializer<SocketChannel>() {
                        @Override protected void initChannel(SocketChannel ch) {
                            ch.pipeline().addLast(new LineBasedFrameDecoder(64), new StringDecoder(UTF_8), new StringEncoder(UTF_8), handler);
                        }
                    })
                    .bind(InetAddress.getLoopbackAddress(), 0).sync().channel();
            int outOfOrder = 0;
            try (Socket client = new Socket(InetAddress.getLoopbackAddress(), ((InetSocketAddress) server.localAddress()).getPort())) {
                Thread writer = Thread.ofPlatform().start(() -> {
                    try {
                        OutputStream out = client.getOutputStream();
                        StringBuilder all = new StringBuilder();
                        for (int i = 1; i <= requests; i++) all.append(i).append('\n');
                        out.write(all.toString().getBytes(UTF_8));
                        out.flush();
                    } catch (Exception e) {
                        throw new IllegalStateException(e);
                    }
                });
                BufferedReader in = new BufferedReader(new InputStreamReader(client.getInputStream(), UTF_8));
                int highest = 0;
                for (int i = 0; i < requests; i++) {
                    int n = Integer.parseInt(in.readLine());
                    if (n < highest) outOfOrder++; else highest = n;
                }
                writer.join();
            }
            int served = group.next().submit(() -> handler.served).get(5, TimeUnit.SECONDS);
            System.out.printf("%-8s: served = %,d after %,d requests (%,d lost), %,d replies came after a later reply%n",
                    hopBack ? "hop-back" : "pool", served, requests, requests - served, outOfOrder);
            server.close().sync();
        } finally {
            group.shutdownGracefully(0, 1, TimeUnit.SECONDS).sync();
            pool.shutdown();
        }
    }
}
