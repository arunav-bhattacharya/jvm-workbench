package workbench.nio.l08

import java.io.RandomAccessFile
import java.net.InetAddress
import java.net.InetSocketAddress
import java.nio.ByteBuffer
import java.nio.channels.FileChannel
import java.nio.channels.SelectionKey
import java.nio.channels.Selector
import java.nio.channels.ServerSocketChannel
import java.nio.channels.SocketChannel
import java.nio.channels.WritableByteChannel
import java.nio.file.Files
import kotlin.concurrent.thread

/** Takes 4 KiB for each write at the most, as the test channel of the lab does. */
private class KtTrickle : WritableByteChannel {
    var received = 0L
    override fun write(src: ByteBuffer): Int {
        val n = minOf(src.remaining(), 4 * 1024)
        src.position(src.position() + n)
        received += n
        return n
    }
    override fun isOpen() = true
    override fun close() {}
}

/**
 * transferTo returns the number of bytes that it moved, and that can be less than you asked for.
 * 1. A non-blocking socket, and a peer that does not read: calls until one moves 0 bytes.
 * 2. The peer starts to read: a loop that waits for OP_WRITE after each call that moved 0 bytes.
 * 3. A channel that takes 4 KiB for each write: 1 MiB.
 */
fun main() {
    val size = 64L shl 20
    val file = Files.createTempFile("parcel", ".bin")
    RandomAccessFile(file.toFile(), "rw").use { it.setLength(size) }
    try {
        FileChannel.open(file).use { f ->
            val listener = ServerSocketChannel.open().bind(InetSocketAddress(InetAddress.getLoopbackAddress(), 0))
            val out = SocketChannel.open(listener.localAddress)
            val peer = listener.accept()
            val selector = Selector.open()
            out.configureBlocking(false)
            var sent = 0L
            var call = 0
            while (true) {                                           // the peer does not read
                val n = f.transferTo(sent, size - sent, out)
                if (n == 0L) break
                sent += n
                println("non-blocking socket, the peer does not read: call %d moved %,9d bytes".format(++call, n))
            }
            println("non-blocking socket, the peer does not read: call %d moved 0 bytes, the socket is full after %,d of %,d bytes"
                .format(++call, sent, size))

            val first = sent
            val reader = thread {                                    // now the peer reads to the end
                val b = ByteBuffer.allocateDirect(1 shl 20)
                while (peer.read(b) >= 0) b.clear()
            }
            out.register(selector, SelectionKey.OP_WRITE)
            var calls = 0
            var waits = 0
            while (sent < size) {
                val n = f.transferTo(sent, size - sent, out)
                calls++
                sent += n
                if (n == 0L) {                                       // the socket is full: wait, do not spin
                    selector.select()
                    selector.selectedKeys().clear()
                    waits++
                }
            }
            out.close()
            reader.join()
            println("the peer reads: %,d more calls moved the other %,d bytes, with %,d waits for OP_WRITE".format(calls, size - first, waits))
            selector.close(); peer.close(); listener.close()

            val trickle = KtTrickle()
            val small = 1L shl 20
            var done = 0L
            var trickleCalls = 0
            while (done < small) {
                done += f.transferTo(done, small - done, trickle)
                trickleCalls++
            }
            println("a channel that takes 4 KiB for each write: %,d calls for %,d bytes".format(trickleCalls, trickle.received))
        }
    } finally {
        Files.delete(file)
    }
}
