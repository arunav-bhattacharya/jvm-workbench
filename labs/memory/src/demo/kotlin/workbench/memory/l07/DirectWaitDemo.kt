package workbench.memory.l07

import workbench.memory.Jvm
import java.lang.management.BufferPoolMXBean
import java.lang.management.ManagementFactory
import java.nio.ByteBuffer

private fun directMb(): Long = ManagementFactory.getPlatformMXBeans(BufferPoolMXBean::class.java)
    .first { it.name == "direct" }.memoryUsed shr 20

/** 64 direct buffers of 1 MB, and then no reference to them. When does the memory outside the heap become free? */
fun main(args: Array<String>) {
    if (args.isEmpty()) {
        Jvm.run(listOf("-Xmx1g"), "workbench.memory.l07.DirectWaitDemoKt", "child")
        return
    }
    repeat(64) { ByteBuffer.allocateDirect(1024 * 1024) }                    // no variable holds a buffer
    println("no reference to the buffers:     ${directMb()} MB outside the heap")
    Thread.sleep(3_000)
    println("3 seconds later, no collection:  ${directMb()} MB")
    System.gc()
    Thread.sleep(200)                                                        // a thread of the JDK frees the memory
    println("after a garbage collection:      ${directMb()} MB")
}
