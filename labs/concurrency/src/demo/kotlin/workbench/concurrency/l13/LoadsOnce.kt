package workbench.concurrency.l13

import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicInteger
import kotlin.concurrent.thread

// Eight callers ask a cache for the price of bread at the same time. A correct cache loads the price one time.
// Two caches, and two tests for each: a test that sleeps 100 ms, and a test that holds the first load
// with a latch until all eight callers wait.
private typealias Loader = (String) -> Long
private typealias PriceCache = (String) -> Long

// The racy cache: get, then load, then put. Each caller that finds no price loads it.
private fun getThenPut(loader: Loader): PriceCache {
    val prices = ConcurrentHashMap<String, Long>()
    return { item ->
        var price = prices[item]
        if (price == null) {
            price = loader(item)
            prices[item] = price
        }
        price
    }
}

// The correct cache: one computeIfAbsent call.
private fun computeIfAbsent(loader: Loader): PriceCache {
    val prices = ConcurrentHashMap<String, Long>()
    return { item -> prices.computeIfAbsent(item, loader) }
}

// The usual test: start 8 callers, sleep, count the loads.
private fun sleepTest(make: (Loader) -> PriceCache): Int {
    val loads = AtomicInteger()
    val cache = make { loads.incrementAndGet(); 250L }
    val callers = List(8) { thread { cache("bread") } }
    Thread.sleep(100)                                      // a guess: the callers ended
    val seen = loads.get()
    callers.forEach { it.join() }
    return seen
}

// The held test: the loader waits on a latch until all 8 callers wait, in the loader or in front of it.
private fun heldTest(make: (Loader) -> PriceCache): Int {
    val loads = AtomicInteger()
    val inLoader = CountDownLatch(1)
    val release = CountDownLatch(1)
    val cache = make {
        loads.incrementAndGet()
        inLoader.countDown()                               // 1. a caller is in the loader
        release.await()                                    //    and it stays there
        250L
    }
    val callers = List(8) { thread { cache("bread") } }
    check(inLoader.await(5, TimeUnit.SECONDS)) { "no caller came to the loader" }
    awaitParked(callers, 8)                                // 2. all 8 callers wait
    release.countDown()                                    // 3. let the load end
    callers.forEach { it.join() }
    return loads.get()                                     // 4. 1 for a correct cache
}

private fun awaitParked(threads: List<Thread>, n: Int) {
    val deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(5)
    while (threads.count { it.state == Thread.State.BLOCKED || it.state == Thread.State.WAITING } < n) {
        check(System.nanoTime() < deadline) { "the callers did not all wait" }
        Thread.sleep(5)                                    // look again, with a time limit
    }
}

private fun report(name: String, test: ((Loader) -> PriceCache) -> Int, make: (Loader) -> PriceCache) {
    var passed = 0
    var most = 0
    repeat(20) {
        val loads = test(make)
        if (loads == 1) passed++
        most = maxOf(most, loads)
    }
    println("%s: passed %d of 20 runs, most loads in one run: %d".format(name, passed, most))
}

fun main() {
    report("get then put,    sleep test", ::sleepTest, ::getThenPut)
    report("get then put,    held test ", ::heldTest, ::getThenPut)
    report("computeIfAbsent, sleep test", ::sleepTest, ::computeIfAbsent)
    report("computeIfAbsent, held test ", ::heldTest, ::computeIfAbsent)
}
