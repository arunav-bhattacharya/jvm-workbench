package workbench.nio.l04;

import io.netty.bootstrap.ServerBootstrap;
import io.netty.buffer.ByteBuf;
import io.netty.channel.Channel;
import io.netty.channel.ChannelFutureListener;
import io.netty.channel.ChannelHandlerContext;
import io.netty.channel.ChannelInboundHandlerAdapter;
import io.netty.channel.ChannelInitializer;
import io.netty.channel.EventLoopGroup;
import io.netty.channel.MultiThreadIoEventLoopGroup;
import io.netty.channel.nio.NioIoHandler;
import io.netty.channel.socket.SocketChannel;
import io.netty.channel.socket.nio.NioServerSocketChannel;

import java.io.InputStream;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.Socket;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.TimeUnit;

/**
 * A server sends 4 MiB to each client and closes. Two versions: close() directly after the flush,
 * and close() in a listener of the write. The client reads slowly and counts its bytes.
 */
public class CloseDemo {
    static final int TOTAL = 4 * 1024 * 1024;

    public static void main(String[] args) throws Exception {
        run(false);
        run(true);
    }

    static void run(boolean closeInListener) throws Exception {
        CompletableFuture<String> write = new CompletableFuture<>();
        EventLoopGroup group = new MultiThreadIoEventLoopGroup(1, NioIoHandler.newFactory());
        try {
            Channel server = new ServerBootstrap().group(group).channel(NioServerSocketChannel.class)
                    .childHandler(new ChannelInitializer<SocketChannel>() {
                        @Override protected void initChannel(SocketChannel ch) {
                            ch.pipeline().addLast(new ChannelInboundHandlerAdapter() {
                                @Override public void channelActive(ChannelHandlerContext ctx) {
                                    ByteBuf last = ctx.alloc().buffer(TOTAL).writeZero(TOTAL);
                                    if (closeInListener) {
                                        ctx.writeAndFlush(last).addListener(f -> write.complete("complete"))
                                                .addListener(ChannelFutureListener.CLOSE);       // close after the last byte left
                                    } else {
                                        ctx.writeAndFlush(last).addListener(f -> write.complete(
                                                f.isSuccess() ? "complete" : "failed with " + f.cause().getClass().getSimpleName()));
                                        ctx.close();                                             // bytes still wait in the outbound buffer
                                    }
                                }
                            });
                        }
                    })
                    .bind(InetAddress.getLoopbackAddress(), 0).sync().channel();
            long got = 0;
            try (Socket client = new Socket(InetAddress.getLoopbackAddress(), ((InetSocketAddress) server.localAddress()).getPort())) {
                InputStream in = client.getInputStream();
                byte[] buf = new byte[16 * 1024];
                int n;
                while ((n = in.read(buf)) >= 0) {                    // a slow reader
                    got += n;
                    Thread.sleep(1);
                }
            } catch (java.io.IOException e) {
                System.out.println("   the client got " + e);
            }
            System.out.printf("%-34s -> the client got %,d of %,d bytes, and the write was %s%n",
                    closeInListener ? "close() in a listener of the write" : "close() directly after the flush",
                    got, TOTAL, write.get(5, TimeUnit.SECONDS));
            server.close().sync();
        } finally {
            group.shutdownGracefully(0, 1, TimeUnit.SECONDS).sync();
        }
    }
}
