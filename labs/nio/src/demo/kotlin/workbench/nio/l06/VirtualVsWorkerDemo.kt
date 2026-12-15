package workbench.nio.l06

import io.vertx.core.Future
import io.vertx.core.Promise
import io.vertx.core.Vertx
import io.vertx.core.VertxOptions
import java.util.concurrent.Callable
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.Semaphore
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicInteger

/**
 * 200 requests arrive on one IO context, and each one makes a blocking call of 100 ms. Three versions:
 * a worker pool, a new virtual thread for each call, and virtual threads with a semaphore of 20 permits.
 * Argument: the size of the worker pool (default 20, the default of Vert.x).
 */
fun main(args: Array<String>) {
    val pool = args.getOrNull(0)?.toInt() ?: 20
    val vertx = Vertx.vertx(VertxOptions().setWorkerPoolSize(pool))
    val server = vertx.getOrCreateContext()               // the requests arrive here
    val virtualThreads = Thread.ofVirtual().name("vt-", 0)   // only the thread of the server uses it
    val permits = Semaphore(20)                           // the limit of the service behind the call
    for (version in listOf("worker pool ($pool threads)", "virtual thread for each call", "virtual threads, Semaphore(20)")) {
        val threads = ConcurrentHashMap.newKeySet<String>()
        val now = AtomicInteger()
        val most = AtomicInteger()
        val t0 = System.nanoTime()
        val calls = List(200) {
            val done = Promise.promise<Any>()
            server.runOnContext {
                val blockingCall = Runnable {
                    threads += Thread.currentThread().name
                    if ("Semaphore" in version) permits.acquire()
                    most.accumulateAndGet(now.incrementAndGet(), Math::max)
                    Thread.sleep(100)                     // a database, a slow web service
                    now.decrementAndGet()
                    if ("Semaphore" in version) permits.release()
                    done.complete()
                }
                if (version.startsWith("virtual")) virtualThreads.start(blockingCall)              // as @RunOnVirtualThread
                else vertx.executeBlocking(Callable<Any> { blockingCall.run(); "" }, false)         // as a plain return value
            }
            done.future()
        }
        Future.all(calls).toCompletionStage().toCompletableFuture().get(30, TimeUnit.SECONDS)
        println("%-30s 200 calls x 100 ms -> %,5d ms on %3d threads, %3d calls at the same moment at the most".format(
            version, (System.nanoTime() - t0) / 1_000_000, threads.size, most.get()))
    }
    vertx.close().toCompletionStage().toCompletableFuture().get()
}
