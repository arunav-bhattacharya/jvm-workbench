package workbench.executors.l07

import java.math.BigDecimal
import java.util.concurrent.CompletableFuture
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit

private var t0 = 0L

private fun log(msg: String) =
    println("%4d ms  %-38s %s".format((System.nanoTime() - t0) / 1_000_000, Thread.currentThread().name, msg))

/** A call of 600 ms to a slow supplier, with orTimeout(200 ms). Pass "cancel" to call cancel(true) after 200 ms. */
fun main(args: Array<String>) {
    val cancel = args.firstOrNull() == "cancel"
    Executors.newFixedThreadPool(1, Thread.ofPlatform().name("io-", 1).factory()).use { io ->
        CompletableFuture.supplyAsync({ "%4d".format(0) }, io).join()   // start the thread, load the classes
        t0 = System.nanoTime()                                          // the clock starts here
        log("starts the call")
        val price = CompletableFuture.supplyAsync({
            try {
                Thread.sleep(600)                          // the slow supplier
            } catch (e: InterruptedException) {
                log("interrupted: the call stops here")
                throw IllegalStateException(e)
            }
            log("the supplier answered, and nobody waits for the answer")
            BigDecimal("19.80")
        }, io)

        if (cancel) {
            Thread.sleep(200)
            log("cancel(true) returned ${price.cancel(true)}")
        } else {
            price.orTimeout(200, TimeUnit.MILLISECONDS)
        }
        price.handle { v, ex ->
            log("the future completed with ${if (ex == null) v else ex.javaClass.simpleName}")
        }.join()
    }   // close() waits for the call, which still runs
    log("the pool closed")
}
