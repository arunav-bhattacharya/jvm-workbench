package workbench.patterns.l01

import java.util.Collections
import java.util.IdentityHashMap
import java.util.concurrent.CountDownLatch
import java.util.concurrent.atomic.AtomicInteger
import kotlin.concurrent.thread

// Eight threads ask for a "singleton" at the same moment. How many get built?
// With the argument `fast` the load takes no time, and the racy getter gets 1,000 rounds.

private val built = AtomicInteger()
private var loadMillis = 20L                   // a slow load: reading the price file

private class SlowPriceList {
    init {
        built.incrementAndGet()
        if (loadMillis > 0) Thread.sleep(loadMillis)
    }
}

// broken: check-then-act on a plain top-level var
private var racy: SlowPriceList? = null
private fun racyGet(): SlowPriceList {
    if (racy == null) racy = SlowPriceList()
    return racy!!
}

// an object declaration: the JVM runs its static initializer once, under the class-init lock
private object PriceListHolder { val instance = SlowPriceList() }
private fun holderGet(): SlowPriceList = PriceListHolder.instance

/** Eight threads call get() together. Returns how many different objects they got. */
private fun race(get: () -> SlowPriceList): Int {
    built.set(0)
    val seen = Collections.synchronizedSet(Collections.newSetFromMap(IdentityHashMap<Any, Boolean>()))
    val go = CountDownLatch(1)
    val threads = List(8) { thread { go.await(); seen += get() } }
    go.countDown()
    threads.forEach { it.join() }
    return seen.size
}

private fun report(name: String, get: () -> SlowPriceList) {
    val seen = race(get)
    println("$name: constructor ran ${built.get()} time(s), callers saw $seen instance(s)")
}

private fun fastRounds(rounds: Int) {
    loadMillis = 0
    val wrong = (1..rounds).count { racy = null; race(::racyGet); built.get() > 1 }
    println("racy, a load of 0 ms: $wrong of $rounds rounds built more than one price list")
}

fun main(args: Array<String>) {
    if ("fast" in args) return fastRounds(1_000)
    report("racy check-then-act", ::racyGet)
    report("object holder      ", ::holderGet)
}
