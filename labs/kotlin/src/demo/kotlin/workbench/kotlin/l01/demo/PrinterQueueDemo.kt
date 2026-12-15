package workbench.kotlin.l01.demo

import java.util.concurrent.Callable

/** One job at a time uses the printer. The queue calls the work while it holds the printer. */
class PrinterQueue {
    private val printer = Any()

    fun <T> withPrinter(work: Callable<T>): T = synchronized(printer) { work.call() }
}

/** Step 1: an ordinary wrapper. Each call makes a Function0 and a Callable. */
fun <T> PrinterQueue.printingPlain(block: () -> T): T = withPrinter(Callable { block() })

/** Step 3: inline with crossinline. The lambda of the caller goes into the Callable. */
inline fun <T> PrinterQueue.printing(crossinline block: () -> T): T = withPrinter(Callable { block() })

fun main() {
    val queue = PrinterQueue()
    println(queue.printingPlain { "flyer.pdf printed" })
    println(queue.printing { "poster.pdf printed" })

    // Wrong moves, one at a time. Write the message that you expect, run, then undo.
    // 1. Delete `crossinline` in printing.
    // 2. Uncomment the next line.
    // queue.printing { return }
}
