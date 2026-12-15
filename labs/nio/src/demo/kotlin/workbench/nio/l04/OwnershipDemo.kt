package workbench.nio.l04

import io.netty.bootstrap.ServerBootstrap
import io.netty.buffer.ByteBuf
import io.netty.buffer.ByteBufAllocator
import io.netty.channel.ChannelHandler
import io.netty.channel.ChannelHandlerContext
import io.netty.channel.ChannelInboundHandlerAdapter
import io.netty.channel.ChannelInitializer
import io.netty.channel.MultiThreadIoEventLoopGroup
import io.netty.channel.SimpleChannelInboundHandler
import io.netty.channel.embedded.EmbeddedChannel
import io.netty.channel.nio.NioIoHandler
import io.netty.channel.socket.SocketChannel
import io.netty.channel.socket.nio.NioServerSocketChannel
import io.netty.handler.codec.ByteToMessageDecoder
import io.netty.util.IllegalReferenceCountException
import java.net.InetAddress
import java.net.InetSocketAddress
import java.net.Socket
import java.util.concurrent.CompletableFuture
import java.util.concurrent.TimeUnit

/** Sends one buffer of 4 bytes through the handler and tells its reference count afterward. */
private fun inbound(name: String, handler: ChannelHandler) {
    val ch = EmbeddedChannel(handler)
    val buf = ByteBufAllocator.DEFAULT.buffer(16).writeInt(42)
    ch.writeInbound(buf)
    val passedOn = ch.readInbound<Any>()                         // what arrived at the end of the pipeline
    var note = ""
    if (passedOn === buf && buf.refCnt() == 0) {
        try {
            buf.readInt()
        } catch (e: IllegalReferenceCountException) {
            note = ", and the next handler got a released buffer: ${e.javaClass.simpleName}"
        }
    } else if (passedOn === buf) {
        note = ", and the next handler owns it"
    }
    println("%-46s -> refCnt=%d%s".format(name, buf.refCnt(), note))
    if (buf.refCnt() > 0) buf.release()                          // the demo is the last owner
    ch.finishAndReleaseAll()
}

/** Who releases a ByteBuf? One buffer goes into five pipelines, and the demo prints its reference count after each. */
fun main() {
    inbound("an adapter that drops the message", object : ChannelInboundHandlerAdapter() {
        override fun channelRead(ctx: ChannelHandlerContext, msg: Any) {}
    })
    inbound("an adapter that passes it on", object : ChannelInboundHandlerAdapter() {
        override fun channelRead(ctx: ChannelHandlerContext, msg: Any) { ctx.fireChannelRead(msg) }
    })
    inbound("SimpleChannelInboundHandler", object : SimpleChannelInboundHandler<ByteBuf>() {
        override fun channelRead0(ctx: ChannelHandlerContext, msg: ByteBuf) { msg.getInt(0) }
    })
    inbound("SimpleChannelInboundHandler that passes it on", object : SimpleChannelInboundHandler<ByteBuf>() {
        override fun channelRead0(ctx: ChannelHandlerContext, msg: ByteBuf) { ctx.fireChannelRead(msg) }
    })
    inbound("ByteToMessageDecoder that makes an Integer", object : ByteToMessageDecoder() {
        override fun decode(ctx: ChannelHandlerContext, input: ByteBuf, out: MutableList<Any>) { out += input.readInt() }
    })

    // A write on a real socket: Netty releases the buffer after it sent the bytes.
    val written = CompletableFuture<String>()
    val group = MultiThreadIoEventLoopGroup(1, NioIoHandler.newFactory())
    try {
        val server = ServerBootstrap().group(group).channel(NioServerSocketChannel::class.java)
            .childHandler(object : ChannelInitializer<SocketChannel>() {
                override fun initChannel(ch: SocketChannel) {
                    ch.pipeline().addLast(object : ChannelInboundHandlerAdapter() {
                        override fun channelActive(ctx: ChannelHandlerContext) {
                            val buf = ctx.alloc().buffer(16).writeInt(42)
                            val before = buf.refCnt()
                            ctx.writeAndFlush(buf).addListener {
                                written.complete("refCnt=$before before the write, refCnt=${buf.refCnt()} after it")
                            }
                        }
                    })
                }
            })
            .bind(InetAddress.getLoopbackAddress(), 0).sync().channel()
        Socket(InetAddress.getLoopbackAddress(), (server.localAddress() as InetSocketAddress).port).use { client ->
            client.getInputStream().readNBytes(4)
            println("%-46s -> %s".format("ctx.writeAndFlush(buf) on a socket", written.get(5, TimeUnit.SECONDS)))
        }
        server.close().sync()
    } finally {
        group.shutdownGracefully(0, 1, TimeUnit.SECONDS).sync()
    }
}
