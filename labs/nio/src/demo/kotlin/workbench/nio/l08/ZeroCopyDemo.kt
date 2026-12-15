package workbench.nio.l08

import java.io.RandomAccessFile
import java.lang.management.ManagementFactory
import java.net.InetAddress
import java.net.InetSocketAddress
import java.nio.ByteBuffer
import java.nio.channels.FileChannel
import java.nio.channels.ServerSocketChannel
import java.nio.channels.SocketChannel
import java.nio.file.Files
import java.nio.file.Path
import kotlin.concurrent.thread

/**
 * Sends a file over a loopback socket twice: with FileChannel.transferTo, and with read and write through a heap buffer.
 * For each way: the time, the calls of the sender, the bytes that went through a buffer of the program,
 * and the CPU time of the sender thread. Arg: MiB (default 64).
 */
fun main(args: Array<String>) {
    val size = (args.getOrNull(0)?.toLong() ?: 64L) shl 20
    val file = Files.createTempFile("parcel", ".bin")
    RandomAccessFile(file.toFile(), "rw").use { it.setLength(size) }
    try {
        for (mode in listOf("transferTo", "copy")) sendFile(file, size, mode)
    } finally {
        Files.delete(file)
    }
}

private fun sendFile(file: Path, size: Long, mode: String) {
    val threads = ManagementFactory.getThreadMXBean()
    ServerSocketChannel.open().bind(InetSocketAddress(InetAddress.getLoopbackAddress(), 0)).use { listener ->
        val receiver = thread {                                      // reads the socket to its end
            listener.accept().use { input ->
                val b = ByteBuffer.allocateDirect(1 shl 20)
                while (input.read(b) >= 0) b.clear()
            }
        }
        val t0 = System.nanoTime()
        val cpu0 = threads.currentThreadCpuTime
        var calls = 0L
        var throughBuffer = 0L
        FileChannel.open(file).use { f ->
            SocketChannel.open(listener.localAddress).use { out ->
                if (mode == "transferTo") {
                    var sent = 0L
                    while (sent < size) {                            // can move less than you asked for: loop
                        sent += f.transferTo(sent, size - sent, out)
                        calls++
                    }
                } else {
                    val b = ByteBuffer.allocate(64 * 1024)           // 64 KiB on the heap
                    while (f.read(b) >= 0) {
                        calls++
                        b.flip()
                        throughBuffer += b.remaining()
                        while (b.hasRemaining()) {
                            out.write(b)
                            calls++
                        }
                        b.clear()
                    }
                }
            }
        }
        val cpuMs = (threads.currentThreadCpuTime - cpu0) / 1_000_000
        receiver.join()
        println("%-10s %d MiB in %3d ms, %,5d calls, %,10d bytes through a buffer of the program, sender CPU %2d ms"
            .format(mode, size shr 20, (System.nanoTime() - t0) / 1_000_000, calls, throughBuffer, cpuMs))
    }
}
