package workbench.coroutines.l10

import kotlinx.coroutines.CoroutineDispatcher
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.delay
import kotlinx.coroutines.test.StandardTestDispatcher
import kotlinx.coroutines.test.currentTime
import kotlinx.coroutines.test.runTest
import kotlinx.coroutines.withContext
import kotlinx.coroutines.withTimeoutOrNull

/** The bakery answers after one second. The dispatcher of the call is a parameter. */
private class Bakery(private val io: CoroutineDispatcher = Dispatchers.IO) {
    suspend fun order(bread: String): String = withContext(io) {
        delay(1_000)
        "ticket for $bread"
    }
}

@OptIn(ExperimentalCoroutinesApi::class)
fun main() {
    fun realSince(t0: Long) = (System.nanoTime() - t0) / 1_000_000
    runTest { }   // the start of the test library, so that the times below do not include it

    runTest {
        val t0 = System.nanoTime()
        val ticket = Bakery().order("rye")                                    // the delay runs on Dispatchers.IO
        println("Dispatchers.IO:          $ticket, virtual %4d ms, real %4d ms".format(currentTime, realSince(t0)))
    }
    runTest {
        val t0 = System.nanoTime()
        val ticket = Bakery(StandardTestDispatcher(testScheduler)).order("rye")   // the delay runs on the test clock
        println("StandardTestDispatcher:  $ticket, virtual %4d ms, real %4d ms".format(currentTime, realSince(t0)))
    }
    runTest {
        val t0 = System.nanoTime()
        val ticket = withTimeoutOrNull(5_000) { Bakery().order("rye") }       // a virtual limit around real work
        println("withTimeoutOrNull(5_000) and Dispatchers.IO: $ticket, virtual %4d ms, real %4d ms".format(currentTime, realSince(t0)))
    }
}
