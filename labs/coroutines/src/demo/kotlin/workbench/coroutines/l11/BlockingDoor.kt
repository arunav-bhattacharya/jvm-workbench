package workbench.coroutines.l11

import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.TimeoutCancellationException
import kotlinx.coroutines.cancel
import kotlinx.coroutines.delay
import kotlinx.coroutines.future.future
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.withTimeout
import java.util.concurrent.CompletableFuture
import kotlin.concurrent.thread
import kotlin.coroutines.cancellation.CancellationException

/** One suspend function with the real code, and two doors for a Java caller. */
class RoastKitchen : AutoCloseable {
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Default)

    /** A dish needs one second. */
    suspend fun cook(dish: String): String {
        try {
            delay(1_000)
            println("  [kotlin] the $dish is ready")
            return "$dish served"
        } catch (e: CancellationException) {
            println("  [kotlin] the $dish was cancelled")
            throw e
        }
    }

    /** The blocking door: the thread of the caller waits, with a limit. */
    @JvmOverloads
    fun cookBlocking(dish: String, limitMs: Long = 2_000): String = runBlocking { withTimeout(limitMs) { cook(dish) } }

    /** The future door: the caller gets a future at once. */
    fun cookAsync(dish: String): CompletableFuture<String> = scope.future { cook(dish) }

    override fun close() = scope.cancel()
}

/** Runs [call] on a new thread, and interrupts that thread after 100 ms. */
private fun interruptAfter100Ms(label: String, call: () -> String) {
    val t0 = System.nanoTime()
    val caller = thread {
        val end = try { call() } catch (e: Exception) { e::class.simpleName }
        println("  $label ended with $end after ${(System.nanoTime() - t0) / 1_000_000} ms")
    }
    Thread.sleep(100)
    caller.interrupt()
    caller.join()
}

fun main() {
    println("1. the suspend function, as Java sees it:")
    println("  " + RoastKitchen::class.java.declaredMethods.first { it.name == "cook" }.toGenericString())

    RoastKitchen().use { kitchen ->
        println("2. an interrupt of a caller at the blocking door:")
        interruptAfter100Ms("cookBlocking()") { kitchen.cookBlocking("roast") }

        println("3. an interrupt of a caller at get() of the future door:")
        val future = kitchen.cookAsync("pie")
        interruptAfter100Ms("get()") { future.get() }
        println("  the future gave later: ${future.get()}")

        println("4. the limit of the blocking door:")
        val t0 = System.nanoTime()
        try {
            kitchen.cookBlocking("stew", limitMs = 300)
        } catch (e: TimeoutCancellationException) {
            println("  TimeoutCancellationException after ${(System.nanoTime() - t0) / 1_000_000} ms")
        }
    }
}
