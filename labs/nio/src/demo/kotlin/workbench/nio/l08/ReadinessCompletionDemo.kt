package workbench.nio.l08

import java.net.InetAddress
import java.net.InetSocketAddress
import java.nio.ByteBuffer
import java.nio.channels.AsynchronousSocketChannel
import java.nio.channels.CompletionHandler
import java.nio.channels.SelectionKey
import java.nio.channels.Selector
import java.nio.channels.ServerSocketChannel
import java.nio.channels.SocketChannel
import java.nio.channels.spi.AsynchronousChannelProvider
import java.util.concurrent.CountDownLatch
import kotlin.concurrent.thread

/**
 * Two shapes of an I/O interface, with two APIs of the JDK. A peer sends 11 bytes after 200 ms.
 * Readiness: a Selector says that the socket is ready, and then your thread calls read.
 * Completion: you give the buffer first, and a handler runs when the bytes are in the buffer.
 * This demo shows the two shapes. It does not run epoll on macOS, and it does not run io_uring.
 */
fun main() {
    readiness()
    completion()
}

private fun sendLater(peer: SocketChannel) {
    thread(isDaemon = true) {
        Thread.sleep(200)
        peer.write(ByteBuffer.wrap("parcel-0042".toByteArray()))
    }
}

private fun ms(t0: Long) = (System.nanoTime() - t0) / 1_000_000

private fun readiness() {
    ServerSocketChannel.open().bind(InetSocketAddress(InetAddress.getLoopbackAddress(), 0)).use { listener ->
        Selector.open().use { selector ->
            SocketChannel.open(listener.localAddress).use { client ->
                listener.accept().use { peer ->
                    client.configureBlocking(false)
                    client.register(selector, SelectionKey.OP_READ)
                    val buffer = ByteBuffer.allocate(64)
                    println("readiness:  ${selector.javaClass.name}")
                    sendLater(peer)
                    val t0 = System.nanoTime()
                    val ready = selector.select()                    // the event: this socket is ready
                    println("readiness:  select() returned $ready key after ${ms(t0)} ms, and the buffer has ${buffer.position()} bytes")
                    val n = client.read(buffer)                      // your thread moves the bytes
                    println("readiness:  read() then moved $n bytes on thread ${Thread.currentThread().name}")
                }
            }
        }
    }
}

private fun completion() {
    ServerSocketChannel.open().bind(InetSocketAddress(InetAddress.getLoopbackAddress(), 0)).use { listener ->
        AsynchronousSocketChannel.open().use { client ->
            client.connect(listener.localAddress).get()
            listener.accept().use { peer ->
                val buffer = ByteBuffer.allocate(64)
                val done = CountDownLatch(1)
                println("completion: ${AsynchronousChannelProvider.provider().javaClass.name}")
                sendLater(peer)
                val t0 = System.nanoTime()
                client.read(buffer, null, object : CompletionHandler<Int, Nothing?> {   // the request: read into this buffer
                    override fun completed(n: Int, attachment: Nothing?) {            // the event: done, n bytes
                        println("completion: completed($n) ran after ${ms(t0)} ms on thread ${Thread.currentThread().name}, and the buffer has ${buffer.position()} bytes")
                        done.countDown()
                    }
                    override fun failed(failure: Throwable, attachment: Nothing?) {
                        failure.printStackTrace()
                        done.countDown()
                    }
                })
                println("completion: read(buffer, handler) returned after ${ms(t0)} ms, and the buffer has ${buffer.position()} bytes")
                done.await()
            }
        }
    }
}
