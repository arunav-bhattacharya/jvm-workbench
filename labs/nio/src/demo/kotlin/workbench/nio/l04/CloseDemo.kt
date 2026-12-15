package workbench.nio.l04

import io.netty.bootstrap.ServerBootstrap
import io.netty.channel.ChannelFutureListener
import io.netty.channel.ChannelHandlerContext
import io.netty.channel.ChannelInboundHandlerAdapter
import io.netty.channel.ChannelInitializer
import io.netty.channel.MultiThreadIoEventLoopGroup
import io.netty.channel.nio.NioIoHandler
import io.netty.channel.socket.SocketChannel
import io.netty.channel.socket.nio.NioServerSocketChannel
import java.io.IOException
import java.net.InetAddress
import java.net.InetSocketAddress
import java.net.Socket
import java.util.concurrent.CompletableFuture
import java.util.concurrent.TimeUnit

private const val TOTAL = 4 * 1024 * 1024

/**
 * A server sends 4 MiB to each client and closes. Two versions: close() directly after the flush,
 * and close() in a listener of the write. The client reads slowly and counts its bytes.
 */
fun main() {
    run(false)
    run(true)
}

private fun run(closeInListener: Boolean) {
    val write = CompletableFuture<String>()
    val group = MultiThreadIoEventLoopGroup(1, NioIoHandler.newFactory())
    try {
        val server = ServerBootstrap().group(group).channel(NioServerSocketChannel::class.java)
            .childHandler(object : ChannelInitializer<SocketChannel>() {
                override fun initChannel(ch: SocketChannel) {
                    ch.pipeline().addLast(object : ChannelInboundHandlerAdapter() {
                        override fun channelActive(ctx: ChannelHandlerContext) {
                            val last = ctx.alloc().buffer(TOTAL).writeZero(TOTAL)
                            if (closeInListener) {
                                ctx.writeAndFlush(last).addListener { write.complete("complete") }
                                    .addListener(ChannelFutureListener.CLOSE)            // close after the last byte left
                            } else {
                                ctx.writeAndFlush(last).addListener { f ->
                                    write.complete(if (f.isSuccess) "complete" else "failed with ${f.cause().javaClass.simpleName}")
                                }
                                ctx.close()                                              // bytes still wait in the outbound buffer
                            }
                        }
                    })
                }
            })
            .bind(InetAddress.getLoopbackAddress(), 0).sync().channel()
        var got = 0L
        try {
            Socket(InetAddress.getLoopbackAddress(), (server.localAddress() as InetSocketAddress).port).use { client ->
                val input = client.getInputStream()
                val buf = ByteArray(16 * 1024)
                while (true) {                                       // a slow reader
                    val n = input.read(buf)
                    if (n < 0) break
                    got += n
                    Thread.sleep(1)
                }
            }
        } catch (e: IOException) {
            println("   the client got $e")
        }
        println("%-34s -> the client got %,d of %,d bytes, and the write was %s".format(
            if (closeInListener) "close() in a listener of the write" else "close() directly after the flush",
            got, TOTAL, write.get(5, TimeUnit.SECONDS)))
        server.close().sync()
    } finally {
        group.shutdownGracefully(0, 1, TimeUnit.SECONDS).sync()
    }
}
