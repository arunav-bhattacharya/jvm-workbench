package workbench.quotes.l01

import io.netty.channel.MultiThreadIoEventLoopGroup
import io.netty.channel.nio.NioIoHandler
import java.util.concurrent.CompletableFuture
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.CountDownLatch
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit
import java.util.function.BiConsumer

private const val ANSWERS = 200_000

/** The loop adds each waiting quote to a HashSet. Which thread removes it: the thread of the courier, or the loop? */
fun main() {
    for (onLoop in listOf(false, true)) {
        val group = MultiThreadIoEventLoopGroup(1, NioIoHandler.newFactory())
        val courier = Executors.newSingleThreadExecutor { Thread(it, "courier") }
        val loop = group.next()
        val inFlight = HashSet<CompletableFuture<String>>()               // a plain set, with no lock
        val threads = ConcurrentHashMap.newKeySet<String>()
        val done = CountDownLatch(ANSWERS)
        try {
            repeat(ANSWERS) {
                loop.execute {                                            // one request, on the loop
                    val quote = CompletableFuture<String>()
                    inFlight += quote
                    val callback = BiConsumer<String?, Throwable?> { _, _ ->
                        threads += if (Thread.currentThread().name.startsWith("courier")) "the courier thread" else "the event loop"
                        try {
                            inFlight -= quote
                        } finally {
                            done.countDown()
                        }
                    }
                    if (onLoop) quote.whenCompleteAsync(callback, loop) else quote.whenComplete(callback)
                    courier.execute { quote.complete("12.42") }           // the price arrives on another thread
                }
            }
            done.await()
            val left = loop.submit<Int> { inFlight.size }.get()
            println("%-18s callback on %-28s size of the set after %,d answers: %,d"
                .format(if (onLoop) "whenCompleteAsync" else "whenComplete", threads, ANSWERS, left))
        } finally {
            courier.shutdown()
            group.shutdownGracefully(0, 1, TimeUnit.SECONDS).sync()
        }
    }
}
