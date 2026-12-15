package workbench.concurrency.l11

import java.util.concurrent.atomic.AtomicInteger
import kotlin.concurrent.thread

// Eight threads each make 100,000 receipt lines such as "bread;250".
// First with one StringBuilder in a top-level val, then with a new StringBuilder in a local variable.
private val SHARED = StringBuilder()

private fun sharedLine(item: String, cents: Int): String {
    SHARED.setLength(0)                                                // all eight threads use this one builder
    SHARED.append(item).append(';').append(cents)
    return SHARED.toString()
}

private fun localLine(item: String, cents: Int): String = buildString {   // the builder is local to this call
    append(item).append(';').append(cents)
}                                                                      // only the immutable String leaves

private fun run(name: String, shared: Boolean) {
    val wrong = AtomicInteger()
    val threw = AtomicInteger()
    val tills = List(8) { t ->
        val item = "item$t"
        thread {
            for (cents in 0 until 100_000) {
                try {
                    val line = if (shared) sharedLine(item, cents) else localLine(item, cents)
                    if (line != "$item;$cents") wrong.incrementAndGet()
                } catch (e: RuntimeException) {
                    threw.incrementAndGet()                            // a builder that two threads change can throw
                }
            }
        }
    }
    tills.forEach { it.join() }
    println("%s: 800,000 lines, %,d wrong, %,d exceptions".format(name, wrong.get(), threw.get()))
}

fun main() {
    run("one shared builder", true)
    run("a local builder   ", false)
}
