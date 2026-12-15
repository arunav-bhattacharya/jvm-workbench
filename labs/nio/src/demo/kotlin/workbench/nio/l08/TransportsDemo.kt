package workbench.nio.l08

import io.netty.bootstrap.ServerBootstrap
import io.netty.channel.ChannelFutureListener
import io.netty.channel.ChannelHandlerContext
import io.netty.channel.ChannelInboundHandlerAdapter
import io.netty.channel.DefaultFileRegion
import io.netty.channel.IoHandlerFactory
import io.netty.channel.MultiThreadIoEventLoopGroup
import io.netty.channel.ServerChannel
import io.netty.channel.epoll.Epoll
import io.netty.channel.epoll.EpollIoHandler
import io.netty.channel.epoll.EpollServerSocketChannel
import io.netty.channel.kqueue.KQueue
import io.netty.channel.kqueue.KQueueIoHandler
import io.netty.channel.kqueue.KQueueServerSocketChannel
import io.netty.channel.nio.NioIoHandler
import io.netty.channel.socket.nio.NioServerSocketChannel
import io.netty.channel.uring.IoUring
import io.netty.channel.uring.IoUringIoHandler
import io.netty.channel.uring.IoUringServerSocketChannel
import java.io.RandomAccessFile
import java.net.InetAddress
import java.net.InetSocketAddress
import java.net.Socket
import java.nio.file.Files
import java.nio.file.Path
import java.util.concurrent.TimeUnit

/**
 * Sends a 32 MiB file with a DefaultFileRegion of Netty on each transport that this computer has.
 * Args, in any order: the name of one transport (nio, epoll, kqueue, io_uring; default: each one), and the number of rounds (default 3).
 * nio, epoll and kqueue report readiness. io_uring reports completion. epoll and io_uring are for Linux, and kqueue is for macOS.
 */
fun main(args: Array<String>) {
    val only = args.firstOrNull { it.toIntOrNull() == null }
    val rounds = args.firstNotNullOfOrNull { it.toIntOrNull() } ?: 3
    if (only != null && only !in listOf("nio", "epoll", "kqueue", "io_uring")) {
        println("no transport with the name $only: use nio, epoll, kqueue or io_uring")
        return
    }
    val size = 32L shl 20
    val file = Files.createTempFile("parcel", ".bin")
    RandomAccessFile(file.toFile(), "rw").use { it.setLength(size) }
    val os = System.getProperty("os.name")
    try {
        println("os=$os, $rounds rounds of 32 MiB for each transport")
        if (only == null || only == "nio") {
            repeat(rounds) { sendRegion("nio", NioIoHandler.newFactory(), NioServerSocketChannel::class.java, file, size) }
        }
        if (only == null || only == "epoll") {
            if (!Epoll.isAvailable()) println("epoll    not available on $os: ${root(Epoll.unavailabilityCause())}")
            else repeat(rounds) { sendRegion("epoll", EpollIoHandler.newFactory(), EpollServerSocketChannel::class.java, file, size) }
        }
        if (only == null || only == "kqueue") {
            if (!KQueue.isAvailable()) println("kqueue   not available on $os: ${root(KQueue.unavailabilityCause())}")
            else repeat(rounds) { sendRegion("kqueue", KQueueIoHandler.newFactory(), KQueueServerSocketChannel::class.java, file, size) }
        }
        if (only == null || only == "io_uring") {
            if (!IoUring.isAvailable()) println("io_uring not available on $os: ${root(IoUring.unavailabilityCause())}")
            else repeat(rounds) { sendRegion("io_uring", IoUringIoHandler.newFactory(), IoUringServerSocketChannel::class.java, file, size) }
        }
    } finally {
        Files.delete(file)
    }
}

/** The first line of the deepest cause. */
private fun root(cause: Throwable): String {
    var t = cause
    while (t.cause != null) t = t.cause!!
    val message = (t.message ?: "null").lineSequence().first()
    return "${t.javaClass.simpleName}: ${if (message.length > 90) message.take(90) + "..." else message}"
}

private fun sendRegion(name: String, factory: IoHandlerFactory, channelClass: Class<out ServerChannel>, file: Path, size: Long) {
    val group = MultiThreadIoEventLoopGroup(1, factory)              // the same group type, a different IoHandler
    try {
        val server = ServerBootstrap().group(group).channel(channelClass)
            .childHandler(object : ChannelInboundHandlerAdapter() {
                override fun channelActive(ctx: ChannelHandlerContext) {
                    ctx.writeAndFlush(DefaultFileRegion(file.toFile(), 0, size))   // the transport sends the file
                        .addListener(ChannelFutureListener.CLOSE)
                }
            })
            .bind(InetAddress.getLoopbackAddress(), 0).sync().channel()
        val t0 = System.nanoTime()
        var received = 0L
        Socket(InetAddress.getLoopbackAddress(), (server.localAddress() as InetSocketAddress).port).use { s ->
            val input = s.getInputStream()
            val buf = ByteArray(1 shl 16)
            while (true) {
                val r = input.read(buf)
                if (r < 0) break
                received += r
            }
        }
        println("%-8s received %,d bytes in %d ms".format(name, received, (System.nanoTime() - t0) / 1_000_000))
        server.close().sync()
    } finally {
        group.shutdownGracefully(0, 0, TimeUnit.SECONDS).sync()
    }
}
