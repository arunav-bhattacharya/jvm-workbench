package workbench.memory.l03

import java.lang.ref.Cleaner

private val HEAP_CLEANER: Cleaner = Cleaner.create()
@Volatile private var calls = 0

private class KFinalized {
    val pixels = ByteArray(40 shl 20)
    @Suppress("unused", "removal")
    protected fun finalize() { calls++ }                           // the JVM ignores an empty finalize()
}

private class KCleaned { val pixels = ByteArray(40 shl 20) }

private fun usedMb(): Long = Runtime.getRuntime().run { (totalMemory() - freeMemory()) shr 20 }

private fun makeFinalized() { KFinalized() }
private fun makeCleaned() { HEAP_CLEANER.register(KCleaned()) {} }

private fun measure(name: String, make: () -> Unit) {
    make()
    print("%-10s %3d MB".format(name, usedMb()))
    for (i in 1..3) {
        System.gc()
        print("   after GC %d: %3d MB".format(i, usedMb()))
        Thread.sleep(100)                                          // time for the finalizer thread
    }
    println()
}

/** The heap after each collection: a 40 MB object with finalize(), and one with a Cleaner. */
fun main() {
    measure("finalize()") { makeFinalized() }
    measure("Cleaner") { makeCleaned() }
}
