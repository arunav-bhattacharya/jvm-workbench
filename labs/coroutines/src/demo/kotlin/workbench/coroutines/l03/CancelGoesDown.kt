package workbench.coroutines.l03

import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking

/**
 * A cancel goes down the tree only. Three dishes of 300 ms are the children of one course.
 * No argument: at 100 ms, cancel the gravy only.
 * "course": at 100 ms, cancel the course.
 * "throw": at 100 ms, the gravy throws CancellationException itself.
 */
fun main(args: Array<String>) = runBlocking {
    val mode = args.firstOrNull() ?: "dish"
    val t0 = System.nanoTime()
    fun log(msg: String) = println("[%4d ms] %s".format((System.nanoTime() - t0) / 1_000_000, msg))
    suspend fun cook(dish: String) {
        try {
            delay(300)
            log("$dish: done")
        } catch (e: CancellationException) {
            log("$dish: cancelled")
            throw e
        }
    }
    val course = launch {
        coroutineScope {
            launch { cook("roast") }
            launch { cook("potatoes") }
            val gravy = launch {
                if (mode == "throw") {
                    delay(100)
                    log("gravy: throws CancellationException")
                    throw CancellationException("the gravy gave up")
                }
                cook("gravy")
            }
            if (mode == "dish") {
                delay(100)
                gravy.cancel()
                log("cancel sent to the gravy only")
            }
        }
        log("course: all dishes ended, the course goes on")
    }
    if (mode == "course") {
        delay(100)
        course.cancel()
        log("cancel sent to the course")
    }
    course.join()
    log("course.isCancelled=${course.isCancelled}")
}
