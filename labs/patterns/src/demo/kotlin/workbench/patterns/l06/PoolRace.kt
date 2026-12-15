package workbench.patterns.l06

import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.CyclicBarrier
import java.util.concurrent.atomic.AtomicInteger
import kotlin.concurrent.thread

// Eight threads ask for the same new product code at the same time. How many objects does the pool build?

private const val CODES = 1_000
private const val THREADS = 8
private val built = AtomicInteger()

private class PooledProduct(val code: String) {
    init { built.incrementAndGet() }
}

// wrong: a different thread can look between the get and the put
private fun lookThenPut(pool: MutableMap<String, PooledProduct>, code: String): PooledProduct =
    pool[code] ?: PooledProduct(code).also { pool[code] = it }

// correct: the look and the put are one step
private fun oneStep(pool: ConcurrentHashMap<String, PooledProduct>, code: String): PooledProduct =
    pool.computeIfAbsent(code) { PooledProduct(it) }

private fun race(of: (ConcurrentHashMap<String, PooledProduct>, String) -> PooledProduct): Int {
    built.set(0)
    val pool = ConcurrentHashMap<String, PooledProduct>()
    val together = CyclicBarrier(THREADS)                     // all eight threads start each code at the same time
    val threads = List(THREADS) {
        thread {
            repeat(CODES) { i ->
                together.await()
                of(pool, "T-$i")
            }
        }
    }
    threads.forEach { it.join() }
    return built.get()
}

fun main() {
    println("$CODES codes, $THREADS threads")
    println("get, then put:   ${race(::lookThenPut)} objects")
    println("computeIfAbsent: ${race(::oneStep)} objects")
}
