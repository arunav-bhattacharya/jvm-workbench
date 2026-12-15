package workbench.nio.l03;

import io.netty.bootstrap.ServerBootstrap;
import io.netty.buffer.ByteBuf;
import io.netty.buffer.ByteBufAllocator;
import io.netty.channel.Channel;
import io.netty.channel.ChannelHandler;
import io.netty.channel.ChannelInitializer;
import io.netty.channel.ChannelPipeline;
import io.netty.channel.EventLoopGroup;
import io.netty.channel.IoHandlerFactory;
import io.netty.channel.MultiThreadIoEventLoopGroup;
import io.netty.channel.ServerChannel;
import io.netty.channel.kqueue.KQueue;
import io.netty.channel.kqueue.KQueueIoHandler;
import io.netty.channel.kqueue.KQueueServerSocketChannel;
import io.netty.channel.nio.NioIoHandler;
import io.netty.channel.socket.nio.NioServerSocketChannel;
import io.netty.util.Version;
import io.netty.util.concurrent.EventExecutorGroup;

import java.net.InetAddress;
import java.util.concurrent.TimeUnit;

/** What Netty 4.2 changed: the default allocator, two deprecations, and the IO handler that must match the channel class. */
public class Netty42Demo {
    public static void main(String[] args) throws Exception {
        System.out.println("Netty " + Version.identify().get("netty-common").artifactVersion());

        ByteBuf buf = ByteBufAllocator.DEFAULT.buffer(16);
        System.out.println("default allocator: " + ByteBufAllocator.DEFAULT.getClass().getSimpleName()
                + ", buffer(16) -> " + buf.getClass().getSimpleName() + ", isDirect=" + buf.isDirect());
        buf.release();

        System.out.println("NioEventLoopGroup is deprecated: "
                + Class.forName("io.netty.channel.nio.NioEventLoopGroup").isAnnotationPresent(Deprecated.class));
        System.out.println("addLast(EventExecutorGroup, String, ChannelHandler) is deprecated: "
                + ChannelPipeline.class.getMethod("addLast", EventExecutorGroup.class, String.class, ChannelHandler.class)
                        .isAnnotationPresent(Deprecated.class));

        System.out.println("NIO handler + NIO channel class       -> " + bind(NioIoHandler.newFactory(), NioServerSocketChannel.class));
        if (!KQueue.isAvailable()) {
            System.out.println("the kqueue transport is not available on this computer: " + KQueue.unavailabilityCause());
            return;
        }
        System.out.println("kqueue handler + kqueue channel class -> " + bind(KQueueIoHandler.newFactory(), KQueueServerSocketChannel.class));
        System.out.println("kqueue handler + NIO channel class    -> " + bind(KQueueIoHandler.newFactory(), NioServerSocketChannel.class));
    }

    /** Binds a server to a free port with one loop, and tells which thread is the loop. */
    static String bind(IoHandlerFactory factory, Class<? extends ServerChannel> channelClass) throws InterruptedException {
        EventLoopGroup group = new MultiThreadIoEventLoopGroup(1, factory);
        try {
            Channel server = new ServerBootstrap().group(group).channel(channelClass)
                    .childHandler(new ChannelInitializer<Channel>() {
                        @Override protected void initChannel(Channel ch) { }
                    })
                    .bind(InetAddress.getLoopbackAddress(), 0).sync().channel();
            String loop = server.eventLoop().submit(() ->
                    Thread.currentThread().getName() + " (virtual=" + Thread.currentThread().isVirtual() + ")").get();
            server.close().sync();
            return "bound, loop thread " + loop;
        } catch (Throwable e) {
            return e.getClass().getSimpleName() + ": " + e.getMessage();
        } finally {
            group.shutdownGracefully(0, 1, TimeUnit.SECONDS).sync();
        }
    }
}
