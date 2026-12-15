package workbench.nio.l02

import java.io.IOException
import java.net.InetAddress
import java.net.InetSocketAddress
import java.net.Socket
import java.net.StandardSocketOptions
import java.nio.ByteBuffer
import java.nio.channels.SelectionKey
import java.nio.channels.Selector
import java.nio.channels.ServerSocketChannel
import java.nio.channels.SocketChannel
import java.util.Random
import kotlin.concurrent.thread

private const val PAYLOAD = 4 * 1024 * 1024
private var slowClient = true

private class Conn {
    val buf: ByteBuffer = ByteBuffer.allocateDirect(16 * 1024)   // in write mode between two calls of serve()
    var eof = false                                              // the client closed its side
}

/**
 * An echo server on one selector thread, with counters. A slow client sends 4 MiB and reads the echo.
 * Three versions of serve(): the correct one, one that calls clear() after the write, and one that closes at EOF.
 * Args: [correct | clear | close-at-eof] [fast], default: all three versions. With "fast", the client does not sleep.
 */
fun main(args: Array<String>) {
    if ("fast" in args) slowClient = false
    val versions = (args.toList() - "fast").ifEmpty { listOf("correct", "clear", "close-at-eof") }
    for (version in versions) EchoLoop(version).run()
}

private class EchoLoop(val version: String) {
    var selects = 0
    var partialWrites = 0
    var writeOn = 0
    var readOff = 0

    fun serve(key: SelectionKey) {
        val ch = key.channel() as SocketChannel
        val conn = key.attachment() as Conn
        if (key.isReadable && ch.read(conn.buf) < 0) conn.eof = true      // -1: the client sends no more
        conn.buf.flip()                                                   // read mode: the bytes that we hold
        if (conn.buf.hasRemaining()) {
            ch.write(conn.buf)                                            // sends what the kernel accepts
            if (conn.buf.hasRemaining()) partialWrites++
        }
        if (version == "clear") conn.buf.clear()                          // BUG: forgets the bytes that did not go
        else conn.buf.compact()                                           // keeps them at the front, write mode
        val pending = conn.buf.position() > 0
        if (conn.eof && (!pending || version == "close-at-eof")) {        // BUG in close-at-eof: bytes still wait
            ch.close()
            return
        }
        var ops = 0
        if (!conn.eof && conn.buf.hasRemaining()) ops = ops or SelectionKey.OP_READ   // a full buffer: stop the reads
        else if (!conn.eof) readOff++
        if (pending) { ops = ops or SelectionKey.OP_WRITE; writeOn++ }                // only while bytes wait
        key.interestOps(ops)
    }

    fun loop(selector: Selector, server: ServerSocketChannel) {
        try {
            while (true) {
                selector.select()
                selects++
                val it = selector.selectedKeys().iterator()
                while (it.hasNext()) {
                    val key = it.next()
                    it.remove()                                           // the selector does not remove a handled key
                    if (key.isAcceptable) {
                        val ch = server.accept()
                        ch.configureBlocking(false)
                        ch.setOption(StandardSocketOptions.SO_SNDBUF, 8 * 1024)
                        ch.register(selector, SelectionKey.OP_READ, Conn())
                    } else {
                        serve(key)
                    }
                }
            }
        } catch (_: IOException) {
            // the selector closed: the run is at its end
        } catch (_: RuntimeException) {
        }
    }

    fun run() {
        val payload = ByteArray(PAYLOAD).also { Random(42).nextBytes(it) }
        Selector.open().use { selector ->
            ServerSocketChannel.open().use { server ->
                server.bind(InetSocketAddress(InetAddress.getLoopbackAddress(), 0))
                server.configureBlocking(false)
                server.register(selector, SelectionKey.OP_ACCEPT)
                thread(isDaemon = true, name = "echo-loop") { loop(selector, server) }

                var back = 0
                var same = true
                Socket().use { client ->
                    client.receiveBufferSize = 4 * 1024
                    client.connect(server.localAddress)
                    val writer = thread {                                 // write and read at the same time
                        try {
                            client.getOutputStream().write(payload)
                            client.shutdownOutput()                       // "no more bytes from me"
                        } catch (_: IOException) {
                        }
                    }
                    val input = client.getInputStream()
                    val chunk = ByteArray(8 * 1024)
                    while (true) {
                        val n = input.read(chunk)
                        if (n < 0) break
                        for (i in 0 until n) same = same and (chunk[i] == payload[back + i])
                        back += n
                        if (slowClient) Thread.sleep(1)                   // a slow reader
                    }
                    writer.join()
                }
                println("%-12s: %,d of %,d bytes came back%s. %,d selects, %,d partial writes, OP_WRITE on after %,d passes, OP_READ off after %,d passes".format(
                    version, back, PAYLOAD, if (same) "" else " (not the same bytes)", selects, partialWrites, writeOn, readOff))
            }
        }
    }
}
