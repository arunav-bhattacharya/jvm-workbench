package workbench.executors.l09

import java.util.concurrent.Callable
import java.util.concurrent.CompletableFuture
import java.util.concurrent.ExecutionException
import java.util.concurrent.Executors
import java.util.concurrent.LinkedBlockingQueue
import java.util.concurrent.ThreadPoolExecutor
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicInteger

/** Named threads with an UncaughtExceptionHandler. Which failures does the handler see? */
fun main() {
    val factory = Thread.ofPlatform()
        .name("grill-", 0)                                               // grill-0, grill-1, ...
        .uncaughtExceptionHandler { t, e -> println("   handler: ${t.name} died of $e") }
        .factory()
    Executors.newFixedThreadPool(1, factory).use { pool ->
        println("1. execute() a task that throws")
        pool.execute { throw IllegalStateException("the grill went out") }
        Thread.sleep(200)
        println("   the next task runs on " + pool.submit(Callable { Thread.currentThread().name }).get())

        println("2. submit() a task that throws")
        val f = pool.submit(Callable<String> { throw IllegalStateException("a negative price") })
        Thread.sleep(200)
        println("   (no line from the handler) the next task runs on " + pool.submit(Callable { Thread.currentThread().name }).get())
        println("   the Future has it: state() is ${f.state()}, exceptionNow() is ${f.exceptionNow()}")
        try {
            f.get()
        } catch (e: ExecutionException) {
            println("   get() throws ExecutionException, with the cause ${e.cause}")
        }
    }

    // 3. which methods of a pool go through execute()?
    val calls = AtomicInteger()
    val counting = object : ThreadPoolExecutor(1, 1, 0, TimeUnit.MILLISECONDS, LinkedBlockingQueue()) {
        override fun execute(task: Runnable) {
            calls.incrementAndGet()                                      // each task of the pool comes through here
            super.execute(task)
        }
    }
    counting.use {
        println("3. calls of execute() in a pool that counts them")
        counting.submit(Callable { "a" }).get()
        println("   after submit() of one task:      ${calls.get()}")
        counting.invokeAll(listOf(Callable { "b" }, Callable { "c" }))
        println("   after invokeAll() of two tasks:  ${calls.get()}")
        CompletableFuture.supplyAsync({ "d" }, counting).join()
        println("   after supplyAsync(task, pool):   ${calls.get()}")
    }
}
