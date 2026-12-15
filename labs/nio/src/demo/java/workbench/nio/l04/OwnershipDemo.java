package workbench.nio.l04;

import io.netty.bootstrap.ServerBootstrap;
import io.netty.buffer.ByteBuf;
import io.netty.buffer.ByteBufAllocator;
import io.netty.channel.Channel;
import io.netty.channel.ChannelHandler;
import io.netty.channel.ChannelHandlerContext;
import io.netty.channel.ChannelInboundHandlerAdapter;
import io.netty.channel.ChannelInitializer;
import io.netty.channel.EventLoopGroup;
import io.netty.channel.MultiThreadIoEventLoopGroup;
import io.netty.channel.SimpleChannelInboundHandler;
import io.netty.channel.embedded.EmbeddedChannel;
import io.netty.channel.nio.NioIoHandler;
import io.netty.channel.socket.SocketChannel;
import io.netty.channel.socket.nio.NioServerSocketChannel;
import io.netty.handler.codec.ByteToMessageDecoder;
import io.netty.util.IllegalReferenceCountException;

import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.Socket;
import java.util.List;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.TimeUnit;

/** Who releases a ByteBuf? One buffer goes into five pipelines, and the demo prints its reference count after each. */
public class OwnershipDemo {
    /** Sends one buffer of 4 bytes through the handler and tells its reference count afterward. */
    static void inbound(String name, ChannelHandler handler) {
        EmbeddedChannel ch = new EmbeddedChannel(handler);
        ByteBuf buf = ByteBufAllocator.DEFAULT.buffer(16).writeInt(42);
        ch.writeInbound(buf);
        Object passedOn = ch.readInbound();                      // what arrived at the end of the pipeline
        String note = "";
        if (passedOn == buf && buf.refCnt() == 0) {
            try {
                buf.readInt();
            } catch (IllegalReferenceCountException e) {
                note = ", and the next handler got a released buffer: " + e.getClass().getSimpleName();
            }
        } else if (passedOn == buf) {
            note = ", and the next handler owns it";
        }
        System.out.printf("%-46s -> refCnt=%d%s%n", name, buf.refCnt(), note);
        if (buf.refCnt() > 0) buf.release();                     // the demo is the last owner
        ch.finishAndReleaseAll();
    }

    public static void main(String[] args) throws Exception {
        inbound("an adapter that drops the message", new ChannelInboundHandlerAdapter() {
            @Override public void channelRead(ChannelHandlerContext ctx, Object msg) { }
        });
        inbound("an adapter that passes it on", new ChannelInboundHandlerAdapter() {
            @Override public void channelRead(ChannelHandlerContext ctx, Object msg) { ctx.fireChannelRead(msg); }
        });
        inbound("SimpleChannelInboundHandler", new SimpleChannelInboundHandler<ByteBuf>() {
            @Override protected void channelRead0(ChannelHandlerContext ctx, ByteBuf msg) { msg.getInt(0); }
        });
        inbound("SimpleChannelInboundHandler that passes it on", new SimpleChannelInboundHandler<ByteBuf>() {
            @Override protected void channelRead0(ChannelHandlerContext ctx, ByteBuf msg) { ctx.fireChannelRead(msg); }
        });
        inbound("ByteToMessageDecoder that makes an Integer", new ByteToMessageDecoder() {
            @Override protected void decode(ChannelHandlerContext ctx, ByteBuf in, List<Object> out) { out.add(in.readInt()); }
        });

        // A write on a real socket: Netty releases the buffer after it sent the bytes.
        CompletableFuture<String> written = new CompletableFuture<>();
        EventLoopGroup group = new MultiThreadIoEventLoopGroup(1, NioIoHandler.newFactory());
        try {
            Channel server = new ServerBootstrap().group(group).channel(NioServerSocketChannel.class)
                    .childHandler(new ChannelInitializer<SocketChannel>() {
                        @Override protected void initChannel(SocketChannel ch) {
                            ch.pipeline().addLast(new ChannelInboundHandlerAdapter() {
                                @Override public void channelActive(ChannelHandlerContext ctx) {
                                    ByteBuf buf = ctx.alloc().buffer(16).writeInt(42);
                                    int before = buf.refCnt();
                                    ctx.writeAndFlush(buf).addListener(f ->
                                            written.complete("refCnt=" + before + " before the write, refCnt=" + buf.refCnt() + " after it"));
                                }
                            });
                        }
                    })
                    .bind(InetAddress.getLoopbackAddress(), 0).sync().channel();
            try (Socket client = new Socket(InetAddress.getLoopbackAddress(), ((InetSocketAddress) server.localAddress()).getPort())) {
                client.getInputStream().readNBytes(4);
                System.out.printf("%-46s -> %s%n", "ctx.writeAndFlush(buf) on a socket", written.get(5, TimeUnit.SECONDS));
            }
            server.close().sync();
        } finally {
            group.shutdownGracefully(0, 1, TimeUnit.SECONDS).sync();
        }
    }
}
