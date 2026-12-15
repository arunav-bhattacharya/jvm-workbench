package workbench.nio.l01

import java.io.IOException
import java.lang.management.ManagementFactory
import java.net.InetAddress
import java.net.InetSocketAddress
import java.net.Socket
import java.nio.ByteBuffer
import java.nio.channels.SelectionKey
import java.nio.channels.Selector
import java.nio.channels.ServerSocketChannel
import java.nio.channels.SocketChannel
import java.util.concurrent.atomic.AtomicInteger
import kotlin.concurrent.thread

/**
 * One thread watches N idle connections. It asks the kernel which connections are ready,
 * and it serves only those. The lesson on the Selector explains each line of the loop.
 * Args: [clients, default 2000]
 */
fun main(args: Array<String>) {
    val clients = args.getOrNull(0)?.toInt() ?: 2_000
    val mx = ManagementFactory.getThreadMXBean()   // counts platform threads only
    val before = mx.threadCount
    val accepted = AtomicInteger()
    val open = ArrayList<Socket>()
    val loopback = InetAddress.getLoopbackAddress()

    try {
        Selector.open().use { selector ->
            ServerSocketChannel.open().use { server ->
                server.bind(InetSocketAddress(loopback, 0), 128)
                server.configureBlocking(false)
                server.register(selector, SelectionKey.OP_ACCEPT)
                println("the selector of this computer: ${selector.javaClass.simpleName}")

                thread(isDaemon = true, name = "event-loop") {
                    val buffer = ByteBuffer.allocate(256)
                    try {
                        while (true) {
                            val ready = selector.select()           // the one place where this thread waits
                            val keys = selector.selectedKeys().iterator()
                            while (keys.hasNext()) {
                                val key = keys.next()
                                keys.remove()
                                if (key.isAcceptable) {
                                    val client = server.accept()
                                    client.configureBlocking(false) // a read on this channel never waits
                                    client.register(selector, SelectionKey.OP_READ)
                                    accepted.incrementAndGet()
                                } else if (key.isReadable) {
                                    val client = key.channel() as SocketChannel
                                    buffer.clear()
                                    val n = client.read(buffer)
                                    if (n < 0) { client.close(); continue }
                                    println("   select() returned %d ready channel of %,d, and the loop read %d bytes"
                                        .format(ready, selector.keys().size - 1, n))
                                    buffer.flip()
                                    client.write(buffer)            // echo
                                }
                            }
                        }
                    } catch (_: IOException) {
                        // the selector closed: the demo is at its end
                    } catch (_: RuntimeException) {
                    }
                }

                while (open.size < clients) {
                    // the server keeps only 128 connections that wait for accept(), so do not run far ahead of it
                    if (open.size - accepted.get() < 100) open += Socket(loopback, server.socket().localPort)
                    else Thread.sleep(1)
                }
                while (accepted.get() < clients) Thread.sleep(10)
                println("%,d idle clients connected. Platform threads: %d before, %d now".format(clients, before, mx.threadCount))

                val one = open[clients / 2]
                println("client %,d sends one line".format(clients / 2))
                one.getOutputStream().write("ping\n".toByteArray())
                val reply = one.getInputStream().bufferedReader().readLine()
                println("client %,d got: %s".format(clients / 2, reply))
            }
        }
    } finally {
        for (s in open) {
            try {
                s.use { it.setSoLinger(true, 0) }   // close with a reset: the port of the client is free at once
            } catch (_: IOException) {
            }
        }
    }
}
