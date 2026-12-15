package workbench.memory.l04

import java.lang.management.ManagementFactory
import java.nio.file.Files
import java.nio.file.Path
import kotlin.io.path.inputStream
import kotlin.io.path.outputStream

private fun whole(from: Path, to: Path) {
    from.inputStream().use { input ->
        val photo = input.readBytes()                              // one array for the full photo
        Files.write(to, photo)
    }
}

private fun streamed(from: Path, to: Path) {
    from.inputStream().use { input ->
        to.outputStream().use { out -> input.copyTo(out) }         // a small buffer, again and again
    }
}

private fun bytes(copy: () -> Unit): Long {
    val threads = ManagementFactory.getThreadMXBean() as com.sun.management.ThreadMXBean
    copy()                                                         // the first run also pays for the setup
    val before = threads.currentThreadAllocatedBytes
    copy()
    return threads.currentThreadAllocatedBytes - before
}

/** Copies a photo of 3 MiB in two ways, and counts the bytes that each way allocates. */
fun main() {
    val from = Files.createTempFile("photo-", ".jpg")
    val to = Files.createTempFile("copy-", ".jpg")
    try {
        Files.write(from, ByteArray(3 * 1024 * 1024))
        println("whole:    %,9d bytes".format(bytes { whole(from, to) }))
        println("streamed: %,9d bytes".format(bytes { streamed(from, to) }))
    } finally {
        Files.delete(from)
        Files.delete(to)
    }
}
