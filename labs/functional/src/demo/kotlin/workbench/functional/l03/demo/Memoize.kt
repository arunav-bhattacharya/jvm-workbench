package workbench.functional.l03.demo

import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.CountDownLatch
import java.util.concurrent.atomic.AtomicInteger
import kotlin.concurrent.thread

/** Returns a function with the same answers as `f`. It computes each answer one time, and keeps it. */
fun <A : Any, R : Any> memoize(f: (A) -> R): (A) -> R {
    val cache = ConcurrentHashMap<A, R>()                 // captured: one cache for each memoized function
    return { a -> cache.computeIfAbsent(a) { f(it) } }
}

/** The same idea with two steps: look, and then store. Two threads can do the work two times. */
fun <A : Any, R : Any> memoizeInTwoSteps(f: (A) -> R): (A) -> R {
    val cache = ConcurrentHashMap<A, R>()
    return { a -> cache[a] ?: f(a).also { cache[a] = it } }
}

/** Pure and slow: a fake food table with a search time of 50 ms. */
val tableLookups = AtomicInteger()
fun kcalPer100g(food: String): Int {
    tableLookups.incrementAndGet()
    Thread.sleep(50)
    return if (food == "oats") 389 else 304
}

/** Impure: the number of eggs changes. */
var fridgeEggs = 6
fun eggsIn(place: String): Int = if (place == "fridge") fridgeEggs else 0

/** A memoized function that calls itself: the cache is busy when the second call comes. */
val sumTo: (Int) -> Int = memoize { n -> if (n == 0) 0 else n + sumToAgain(n - 1) }
fun sumToAgain(n: Int): Int = sumTo(n)

/** Eight threads ask for the same food at the same time. Returns the number of lookups. */
fun lookupsWithEightThreads(kcal: (String) -> Int): Int {
    tableLookups.set(0)
    val go = CountDownLatch(1)
    val threads = List(8) { thread { go.await(); kcal("oats") } }
    go.countDown()
    threads.forEach { it.join() }
    return tableLookups.get()
}

fun main() {
    val foods = listOf("oats", "honey", "oats", "oats", "honey")
    for ((name, f) in listOf("plain" to ::kcalPer100g, "memoized" to memoize(::kcalPer100g))) {
        tableLookups.set(0)
        val start = System.nanoTime()
        val answers = foods.map(f)
        println("%-9s %s, lookups: %d, %d ms".format(name, answers, tableLookups.get(), (System.nanoTime() - start) / 1_000_000))
    }

    println("8 threads, computeIfAbsent: ${lookupsWithEightThreads(memoize(::kcalPer100g))} lookup(s)")
    println("8 threads, look and store:  ${lookupsWithEightThreads(memoizeInTwoSteps(::kcalPer100g))} lookup(s)")

    val eggs = memoize(::eggsIn)
    println("eggs in the fridge, memoized: ${eggs("fridge")}")
    fridgeEggs = 2                                        // a person makes an omelette
    println("after the omelette, memoized: ${eggs("fridge")}, correct: ${eggsIn("fridge")}")

    println("sumTo(3) = ${sumTo(3)}")
    try { println("sumTo(20) = ${sumTo(20)}") } catch (e: IllegalStateException) { println("sumTo(20): $e") }
}
