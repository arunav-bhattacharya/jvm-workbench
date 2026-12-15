package workbench.coroutines.l07

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.flow.flowOn
import kotlinx.coroutines.runBlocking
import java.util.concurrent.atomic.AtomicInteger

/**
 * A reader of 200 lines, and a collector that saves each line in 10 ms.
 * How many lines did the reader read when the collector saved line 1?
 * No argument: one coroutine. "flowOn": the reader runs on Dispatchers.IO.
 */
fun main(args: Array<String>) = runBlocking {
    val read = AtomicInteger()
    val note = flow {
        for (n in 1..200) {
            read.incrementAndGet()   // the reader has line n
            emit(n)
        }
    }
    val lines = if (args.firstOrNull() == "flowOn") note.flowOn(Dispatchers.IO) else note
    val t0 = System.nanoTime()
    lines.collect { n ->
        delay(10)                    // the collector saves the line
        if (n == 1 || n == 100 || n == 200) println("saved line %3d: the reader read %3d lines".format(n, read.get()))
    }
    println("200 lines saved after ${(System.nanoTime() - t0) / 1_000_000} ms")
}
