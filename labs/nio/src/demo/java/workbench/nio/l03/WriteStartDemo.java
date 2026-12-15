package workbench.nio.l03;

import io.netty.bootstrap.ServerBootstrap;
import io.netty.buffer.ByteBuf;
import io.netty.buffer.Unpooled;
import io.netty.channel.Channel;
import io.netty.channel.ChannelHandlerContext;
import io.netty.channel.ChannelInitializer;
import io.netty.channel.ChannelOutboundHandlerAdapter;
import io.netty.channel.ChannelPromise;
import io.netty.channel.EventLoopGroup;
import io.netty.channel.MultiThreadIoEventLoopGroup;
import io.netty.channel.SimpleChannelInboundHandler;
import io.netty.channel.embedded.EmbeddedChannel;
import io.netty.channel.nio.NioIoHandler;
import io.netty.channel.socket.SocketChannel;
import io.netty.channel.socket.nio.NioServerSocketChannel;
import io.netty.handler.codec.LineBasedFrameDecoder;
import io.netty.handler.codec.string.StringDecoder;
import io.netty.handler.codec.string.StringEncoder;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.Socket;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.TimeUnit;

import static java.nio.charset.StandardCharsets.UTF_8;

/** Where does a write start? The same reply, started with ctx and with ctx.channel(). */
public class WriteStartDemo {
    static final List<String> passed = new ArrayList<>();

    /** An outbound handler that records each message that passes it. */
    static ChannelOutboundHandlerAdapter tap(String name) {
        return new ChannelOutboundHandlerAdapter() {
            @Override public void write(ChannelHandlerContext ctx, Object msg, ChannelPromise promise) {
                passed.add(name + " (" + (msg instanceof ByteBuf ? "ByteBuf" : msg.getClass().getSimpleName()) + ")");
                ctx.write(msg, promise);
            }
        };
    }

    /** The business handler: it answers each line in upper case, from ctx or from the channel. */
    static SimpleChannelInboundHandler<String> business(boolean fromChannel, CompletableFuture<String> result) {
        return new SimpleChannelInboundHandler<>() {
            @Override protected void channelRead0(ChannelHandlerContext ctx, String line) {
                String reply = line.toUpperCase() + "\n";
                (fromChannel ? ctx.channel().writeAndFlush(reply) : ctx.writeAndFlush(reply))   // the one line that differs
                        .addListener(f -> result.complete(f.isSuccess() ? "sent"
                                : "failed, " + f.cause().getClass().getSimpleName() + ": " + f.cause().getMessage()));
            }
        };
    }

    public static void main(String[] args) throws Exception {
        // 1. The encoder is nearer the head than the business handler. Order of addLast: tap, encoder, business, logger.
        for (boolean fromChannel : new boolean[] {false, true}) {
            passed.clear();
            EmbeddedChannel ch = new EmbeddedChannel(tap("tap near the head"), new StringDecoder(UTF_8),
                    new StringEncoder(UTF_8), business(fromChannel, new CompletableFuture<>()), tap("logger after the handler"));
            ch.writeInbound(Unpooled.copiedBuffer("hello", UTF_8));
            ch.finishAndReleaseAll();
            System.out.printf("%-28s passed: %s%n", fromChannel ? "ctx.channel().writeAndFlush" : "ctx.writeAndFlush", passed);
        }

        // 2. The encoder is after the business handler, on a real socket.
        System.out.println("StringEncoder added after the business handler, on a socket:");
        for (boolean fromChannel : new boolean[] {false, true}) {
            CompletableFuture<String> result = new CompletableFuture<>();
            EventLoopGroup group = new MultiThreadIoEventLoopGroup(1, NioIoHandler.newFactory());
            try {
                Channel server = new ServerBootstrap().group(group).channel(NioServerSocketChannel.class)
                        .childHandler(new ChannelInitializer<SocketChannel>() {
                            @Override protected void initChannel(SocketChannel ch) {
                                ch.pipeline().addLast(new LineBasedFrameDecoder(64), new StringDecoder(UTF_8),
                                        business(fromChannel, result), new StringEncoder(UTF_8));
                            }
                        })
                        .bind(InetAddress.getLoopbackAddress(), 0).sync().channel();
                try (Socket client = new Socket(InetAddress.getLoopbackAddress(), ((InetSocketAddress) server.localAddress()).getPort())) {
                    client.getOutputStream().write("hello\n".getBytes(UTF_8));
                    String outcome = result.get(5, TimeUnit.SECONDS);
                    String got = outcome.equals("sent")
                            ? ", the client read \"" + new BufferedReader(new InputStreamReader(client.getInputStream(), UTF_8)).readLine() + "\"" : "";
                    System.out.printf("   %-28s %s%s%n", fromChannel ? "ctx.channel().writeAndFlush" : "ctx.writeAndFlush", outcome, got);
                }
                server.close().sync();
            } finally {
                group.shutdownGracefully(0, 1, TimeUnit.SECONDS).sync();
            }
        }
    }
}
