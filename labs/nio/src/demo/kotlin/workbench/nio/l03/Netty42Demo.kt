package workbench.nio.l03

import io.netty.bootstrap.ServerBootstrap
import io.netty.buffer.ByteBufAllocator
import io.netty.channel.Channel
import io.netty.channel.ChannelHandler
import io.netty.channel.ChannelInitializer
import io.netty.channel.ChannelPipeline
import io.netty.channel.IoHandlerFactory
import io.netty.channel.MultiThreadIoEventLoopGroup
import io.netty.channel.ServerChannel
import io.netty.channel.kqueue.KQueue
import io.netty.channel.kqueue.KQueueIoHandler
import io.netty.channel.kqueue.KQueueServerSocketChannel
import io.netty.channel.nio.NioIoHandler
import io.netty.channel.socket.nio.NioServerSocketChannel
import io.netty.util.Version
import io.netty.util.concurrent.EventExecutorGroup
import java.net.InetAddress
import java.util.concurrent.Callable
import java.util.concurrent.TimeUnit

/** Binds a server to a free port with one loop, and tells which thread is the loop. */
private fun bind(factory: IoHandlerFactory, channelClass: Class<out ServerChannel>): String {
    val group = MultiThreadIoEventLoopGroup(1, factory)
    try {
        val server = ServerBootstrap().group(group).channel(channelClass)
            .childHandler(object : ChannelInitializer<Channel>() {
                override fun initChannel(ch: Channel) {}
            })
            .bind(InetAddress.getLoopbackAddress(), 0).sync().channel()
        val loop = server.eventLoop().submit(Callable {
            "${Thread.currentThread().name} (virtual=${Thread.currentThread().isVirtual})"
        }).get()
        server.close().sync()
        return "bound, loop thread $loop"
    } catch (e: Throwable) {
        return "${e.javaClass.simpleName}: ${e.message}"
    } finally {
        group.shutdownGracefully(0, 1, TimeUnit.SECONDS).sync()
    }
}

/** What Netty 4.2 changed: the default allocator, two deprecations, and the IO handler that must match the channel class. */
fun main() {
    println("Netty " + Version.identify()["netty-common"]!!.artifactVersion())

    val buf = ByteBufAllocator.DEFAULT.buffer(16)
    println("default allocator: ${ByteBufAllocator.DEFAULT.javaClass.simpleName}, buffer(16) -> ${buf.javaClass.simpleName}, isDirect=${buf.isDirect}")
    buf.release()

    println("NioEventLoopGroup is deprecated: " +
        Class.forName("io.netty.channel.nio.NioEventLoopGroup").isAnnotationPresent(java.lang.Deprecated::class.java))
    println("addLast(EventExecutorGroup, String, ChannelHandler) is deprecated: " +
        ChannelPipeline::class.java.getMethod("addLast", EventExecutorGroup::class.java, String::class.java, ChannelHandler::class.java)
            .isAnnotationPresent(java.lang.Deprecated::class.java))

    println("NIO handler + NIO channel class       -> " + bind(NioIoHandler.newFactory(), NioServerSocketChannel::class.java))
    if (!KQueue.isAvailable()) {
        println("the kqueue transport is not available on this computer: " + KQueue.unavailabilityCause())
        return
    }
    println("kqueue handler + kqueue channel class -> " + bind(KQueueIoHandler.newFactory(), KQueueServerSocketChannel::class.java))
    println("kqueue handler + NIO channel class    -> " + bind(KQueueIoHandler.newFactory(), NioServerSocketChannel::class.java))
}
