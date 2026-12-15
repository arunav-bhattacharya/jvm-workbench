package workbench.nio.l03

import io.netty.bootstrap.ServerBootstrap
import io.netty.channel.ChannelHandlerContext
import io.netty.channel.ChannelInitializer
import io.netty.channel.MultiThreadIoEventLoopGroup
import io.netty.channel.SimpleChannelInboundHandler
import io.netty.channel.nio.NioIoHandler
import io.netty.channel.socket.SocketChannel
import io.netty.channel.socket.nio.NioServerSocketChannel
import io.netty.handler.codec.LineBasedFrameDecoder
import io.netty.handler.codec.string.StringDecoder
import io.netty.handler.codec.string.StringEncoder
import java.net.InetAddress
import java.net.InetSocketAddress
import java.net.Socket
import java.util.concurrent.Callable
import java.util.concurrent.ExecutorService
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit
import kotlin.concurrent.thread
import kotlin.text.Charsets.UTF_8

/**
 * A handler counts the requests of its connection in a plain field, and a pool of 4 threads does the work.
 * "pool": the pool thread changes the field. "hop-back": the pool thread gives the change to the event loop.
 * Args: [requests], default 100,000.
 */
private class Counting(val pool: ExecutorService, val hopBack: Boolean) : SimpleChannelInboundHandler<String>() {
    var served = 0                                              // state of one connection, with no lock

    override fun channelRead0(ctx: ChannelHandlerContext, line: String) {
        pool.execute {                                          // the slow lookup has its place here
            if (!hopBack) {
                served++                                        // 4 pool threads change one field
                ctx.writeAndFlush(line + "\n")
            } else {
                ctx.executor().execute {                        // back on the event loop of the channel
                    served++                                    // one thread changes the field
                    ctx.writeAndFlush(line + "\n")
                }
            }
        }
    }
}

fun main(args: Array<String>) {
    val requests = args.firstOrNull()?.toInt() ?: 100_000
    run(false, requests)
    run(true, requests)
}

private fun run(hopBack: Boolean, requests: Int) {
    val group = MultiThreadIoEventLoopGroup(1, NioIoHandler.newFactory())
    val pool = Executors.newFixedThreadPool(4)
    val handler = Counting(pool, hopBack)                       // one connection, so one handler
    try {
        val server = ServerBootstrap().group(group).channel(NioServerSocketChannel::class.java)
            .childHandler(object : ChannelInitializer<SocketChannel>() {
                override fun initChannel(ch: SocketChannel) {
                    ch.pipeline().addLast(LineBasedFrameDecoder(64), StringDecoder(UTF_8), StringEncoder(UTF_8), handler)
                }
            })
            .bind(InetAddress.getLoopbackAddress(), 0).sync().channel()
        var outOfOrder = 0
        Socket(InetAddress.getLoopbackAddress(), (server.localAddress() as InetSocketAddress).port).use { client ->
            val writer = thread {
                val all = buildString { for (i in 1..requests) append(i).append('\n') }
                client.getOutputStream().run { write(all.toByteArray(UTF_8)); flush() }
            }
            val input = client.getInputStream().bufferedReader(UTF_8)
            var highest = 0
            repeat(requests) {
                val n = input.readLine().toInt()
                if (n < highest) outOfOrder++ else highest = n
            }
            writer.join()
        }
        val served = group.next().submit(Callable { handler.served }).get(5, TimeUnit.SECONDS)
        println("%-8s: served = %,d after %,d requests (%,d lost), %,d replies came after a later reply"
            .format(if (hopBack) "hop-back" else "pool", served, requests, requests - served, outOfOrder))
        server.close().sync()
    } finally {
        group.shutdownGracefully(0, 1, TimeUnit.SECONDS).sync()
        pool.shutdown()
    }
}
