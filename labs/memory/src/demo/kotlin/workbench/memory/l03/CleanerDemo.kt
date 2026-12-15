package workbench.memory.l03

import java.lang.ref.Cleaner

private val CLEANER: Cleaner = Cleaner.create()                    // one cleaner thread for all buffers

private class LambdaBuffer(val handle: String) {
    init { CLEANER.register(this) { free(this.handle) } }          // the action holds `this`
}

private class RecordBuffer(handle: String) {
    init { CLEANER.register(this, Release(handle)) }               // the action holds only the handle

    private class Release(val handle: String) : Runnable {         // nested, and not `inner`
        override fun run() = free(handle)
    }
}

private fun free(handle: String) = println("free $handle on thread ${Thread.currentThread().name}")

/** Three buffers that nobody closes. Only one cleaning action runs. */
fun main() {
    LambdaBuffer("A (the lambda holds the buffer)")
    RecordBuffer("B (the nested class holds the handle)")
    repeat(20) { System.gc(); Thread.sleep(20) }                   // demo only: ask for 20 GCs
    println("20 collections are done")

    RecordBuffer("C (made just before the end)")
    println("the program ends")                                    // no collection occurs, so no action runs
}
