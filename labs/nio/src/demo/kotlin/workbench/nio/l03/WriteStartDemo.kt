package workbench.nio.l03

import io.netty.bootstrap.ServerBootstrap
import io.netty.buffer.ByteBuf
import io.netty.buffer.Unpooled
import io.netty.channel.ChannelHandlerContext
import io.netty.channel.ChannelInitializer
import io.netty.channel.ChannelOutboundHandlerAdapter
import io.netty.channel.ChannelPromise
import io.netty.channel.MultiThreadIoEventLoopGroup
import io.netty.channel.SimpleChannelInboundHandler
import io.netty.channel.embedded.EmbeddedChannel
import io.netty.channel.nio.NioIoHandler
import io.netty.channel.socket.SocketChannel
import io.netty.channel.socket.nio.NioServerSocketChannel
import io.netty.handler.codec.LineBasedFrameDecoder
import io.netty.handler.codec.string.StringDecoder
import io.netty.handler.codec.string.StringEncoder
import java.net.InetAddress
import java.net.InetSocketAddress
import java.net.Socket
import java.util.concurrent.CompletableFuture
import java.util.concurrent.TimeUnit
import kotlin.text.Charsets.UTF_8

/** Where does a write start? The same reply, started with ctx and with ctx.channel(). */
private val passed = mutableListOf<String>()

/** An outbound handler that records each message that passes it. */
private fun tap(name: String) = object : ChannelOutboundHandlerAdapter() {
    override fun write(ctx: ChannelHandlerContext, msg: Any, promise: ChannelPromise) {
        passed += "$name (${if (msg is ByteBuf) "ByteBuf" else msg.javaClass.simpleName})"
        ctx.write(msg, promise)
    }
}

/** The business handler: it answers each line in upper case, from ctx or from the channel. */
private fun business(fromChannel: Boolean, result: CompletableFuture<String>) = object : SimpleChannelInboundHandler<String>() {
    override fun channelRead0(ctx: ChannelHandlerContext, line: String) {
        val reply = line.uppercase() + "\n"
        (if (fromChannel) ctx.channel().writeAndFlush(reply) else ctx.writeAndFlush(reply))   // the one line that differs
            .addListener { f ->
                result.complete(if (f.isSuccess) "sent" else "failed, ${f.cause().javaClass.simpleName}: ${f.cause().message}")
            }
    }
}

private fun name(fromChannel: Boolean) = if (fromChannel) "ctx.channel().writeAndFlush" else "ctx.writeAndFlush"

fun main() {
    // 1. The encoder is nearer the head than the business handler. Order of addLast: tap, encoder, business, logger.
    for (fromChannel in listOf(false, true)) {
        passed.clear()
        val ch = EmbeddedChannel(tap("tap near the head"), StringDecoder(UTF_8),
            StringEncoder(UTF_8), business(fromChannel, CompletableFuture()), tap("logger after the handler"))
        ch.writeInbound(Unpooled.copiedBuffer("hello", UTF_8))
        ch.finishAndReleaseAll()
        println("%-28s passed: %s".format(name(fromChannel), passed))
    }

    // 2. The encoder is after the business handler, on a real socket.
    println("StringEncoder added after the business handler, on a socket:")
    for (fromChannel in listOf(false, true)) {
        val result = CompletableFuture<String>()
        val group = MultiThreadIoEventLoopGroup(1, NioIoHandler.newFactory())
        try {
            val server = ServerBootstrap().group(group).channel(NioServerSocketChannel::class.java)
                .childHandler(object : ChannelInitializer<SocketChannel>() {
                    override fun initChannel(ch: SocketChannel) {
                        ch.pipeline().addLast(LineBasedFrameDecoder(64), StringDecoder(UTF_8),
                            business(fromChannel, result), StringEncoder(UTF_8))
                    }
                })
                .bind(InetAddress.getLoopbackAddress(), 0).sync().channel()
            Socket(InetAddress.getLoopbackAddress(), (server.localAddress() as InetSocketAddress).port).use { client ->
                client.getOutputStream().write("hello\n".toByteArray(UTF_8))
                val outcome = result.get(5, TimeUnit.SECONDS)
                val got = if (outcome == "sent") ", the client read \"${client.getInputStream().bufferedReader(UTF_8).readLine()}\"" else ""
                println("   %-28s %s%s".format(name(fromChannel), outcome, got))
            }
            server.close().sync()
        } finally {
            group.shutdownGracefully(0, 1, TimeUnit.SECONDS).sync()
        }
    }
}
