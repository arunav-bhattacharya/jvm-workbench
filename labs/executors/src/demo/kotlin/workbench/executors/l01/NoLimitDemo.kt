package workbench.executors.l01

import java.util.concurrent.CountDownLatch
import java.util.concurrent.Executors
import java.util.concurrent.ThreadPoolExecutor
import java.util.concurrent.atomic.AtomicInteger

/** 3,000 tasks that all wait for one slow service: count the threads that are alive at the same time. */
fun main(args: Array<String>) {
    val tasks = args.firstOrNull()?.toInt() ?: 3_000
    println("%,d tasks arrive, and each task waits for one slow service".format(tasks))

    // 1. a new thread for each task
    val service = CountDownLatch(1)                             // the slow service: it answers when main opens it
    val waiting = AtomicInteger()
    val task = Runnable {
        waiting.incrementAndGet()
        try { service.await() } catch (e: InterruptedException) { Thread.currentThread().interrupt() }
    }
    var started = 0
    try {
        repeat(tasks) {
            val t = Thread(task)
            t.isDaemon = true
            t.start()
            started++
        }
        while (waiting.get() < started) Thread.sleep(1)
        println("new thread each: %,d threads alive at the same time".format(waiting.get()))
    } catch (e: OutOfMemoryError) {
        println("new thread each: stopped after %,d threads: %s".format(started, e))
    }
    service.countDown()                                         // the service answers, and the threads end

    // 2. the same tasks on a pool of 4 threads
    val service2 = CountDownLatch(1)
    val waiting2 = AtomicInteger()
    val task2 = Runnable {
        waiting2.incrementAndGet()
        try { service2.await() } catch (e: InterruptedException) { Thread.currentThread().interrupt() }
    }
    val pool = Executors.newFixedThreadPool(4) as ThreadPoolExecutor
    repeat(tasks) { pool.execute(task2) }
    while (waiting2.get() < minOf(4, tasks)) Thread.sleep(1)
    println("pool of 4:       %,d threads alive at the same time, %,d tasks in the queue".format(waiting2.get(), pool.queue.size))
    service2.countDown()
    pool.close()                                                // waits for all tasks
}
