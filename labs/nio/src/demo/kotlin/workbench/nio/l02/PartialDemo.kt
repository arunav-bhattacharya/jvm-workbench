package workbench.nio.l02

import java.net.InetAddress
import java.net.InetSocketAddress
import java.net.Socket
import java.net.StandardSocketOptions
import java.nio.ByteBuffer
import java.nio.channels.ServerSocketChannel

/** A non-blocking read and a non-blocking write move only the bytes that the kernel buffers allow now. */
fun main() {
    ServerSocketChannel.open().use { server ->
        server.bind(InetSocketAddress(InetAddress.getLoopbackAddress(), 0))
        Socket().use { client ->
            client.receiveBufferSize = 4 * 1024                     // a small buffer on the side of the client
            client.connect(server.localAddress)
            server.accept().use { ch ->
                ch.configureBlocking(false)                         // from here, no call on ch waits
                ch.setOption(StandardSocketOptions.SO_SNDBUF, 8 * 1024)
                val input = ByteBuffer.allocate(1024)

                println("read, and the client sent nothing     -> ${ch.read(input)}")

                client.getOutputStream().write("line one\n".toByteArray(Charsets.US_ASCII))
                client.getOutputStream().write("line two\n".toByteArray(Charsets.US_ASCII))
                Thread.sleep(50)
                println("the client sent 2 lines in 2 writes   -> one read of ${ch.read(input)} bytes")

                val reads = ArrayList<Int>()
                for (piece in listOf("line", " thr", "ee\n")) {
                    client.getOutputStream().write(piece.toByteArray(Charsets.US_ASCII))
                    Thread.sleep(50)
                    reads += ch.read(input)
                }
                println("the client sent 1 line in 3 writes    -> three reads of ${reads.joinToString(" ")} bytes")

                val out = ByteBuffer.allocate(1024 * 1024)          // 1 MiB to send; the client does not read
                println("write of %,d bytes            -> sent %,d".format(out.capacity(), ch.write(out)))
                var more = 0
                var writes = 0
                do {                                                // write until the kernel accepts nothing
                    Thread.sleep(20)
                    val n = ch.write(out)
                    more += n
                    writes++
                } while (n > 0)
                println("%d more writes, the client reads nothing -> sent %,d, and the last write sent 0".format(writes, more))
                println("bytes that stay in your buffer        -> %,d".format(out.remaining()))

                client.getInputStream().readNBytes(64 * 1024)       // now the client reads 64 KiB
                Thread.sleep(50)
                println("write after the client read 65,536    -> sent %,d".format(ch.write(out)))

                client.shutdownOutput()                             // the client says: no more bytes from me
                Thread.sleep(50)
                input.clear()
                println("read after the client closed its side -> ${ch.read(input)}")
            }
        }
    }
}
