package workbench.executors.l03

import java.util.concurrent.Executors
import java.util.concurrent.Semaphore
import java.util.concurrent.atomic.LongAdder

/**
 * 200 requests that each wait 50 ms for a slow web service, on pools of 5, 10, 20 and 40 threads.
 * The demo measures W, the average time that a request holds a thread. Little's law predicts
 * throughput = threads / W. Pass "db" to make every request also hold one of only 10 database
 * connections while it waits.
 */
fun main(args: Array<String>) {
    val db = args.firstOrNull() == "db"
    val connections = Semaphore(10)                     // a 10-connection pool, when "db" is on
    val requests = 200
    println("threads     measured   time on a thread   threads / time")
    for (threads in listOf(5, 10, 20, 40)) {
        val held = LongAdder()                          // the time that all requests held a thread, in ns
        val t0 = System.nanoTime()
        Executors.newFixedThreadPool(threads).use { pool ->
            repeat(requests) {
                pool.execute {
                    val start = System.nanoTime()
                    try {
                        if (db) connections.acquire()
                        try {
                            Thread.sleep(50)            // the call to the slow web service
                        } finally {
                            if (db) connections.release()
                        }
                    } catch (e: InterruptedException) {
                        Thread.currentThread().interrupt()
                    }
                    held.add(System.nanoTime() - start)
                }
            }
        }
        val seconds = (System.nanoTime() - t0) / 1e9
        val w = held.sum() / 1e9 / requests             // W: the average time on a thread, in seconds
        println("%7d %6.0f req/s %15.0f ms %10.0f req/s".format(threads, requests / seconds, w * 1000, threads / w))
    }
}
