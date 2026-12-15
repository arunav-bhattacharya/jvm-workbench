package workbench.coroutines.l05

import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking
import kotlin.coroutines.cancellation.CancellationException

/** One coroutine waits in delay(10 s). cancel() marks its job, and delay throws. */
fun main() = runBlocking {
    val cook = launch {
        try {
            delay(10_000) // the soup needs 10 s
            println("cook: the soup is ready") // not printed
        } catch (e: CancellationException) {
            println("cook: delay threw ${e::class.simpleName}")
            println("cook: it is an IllegalStateException = ${e is IllegalStateException}")
            throw e // a cancel goes on to the caller of this code
        } finally {
            println("cook: finally runs")
        }
    }
    delay(100)
    println("before cancel(): isActive = ${cook.isActive}, isCancelled = ${cook.isCancelled}, isCompleted = ${cook.isCompleted}")
    cook.cancel() // marks the job, and returns
    println("after cancel():  isActive = ${cook.isActive}, isCancelled = ${cook.isCancelled}, isCompleted = ${cook.isCompleted}")
    cook.join() // waits until the coroutine ends
    println("after join():    isActive = ${cook.isActive}, isCancelled = ${cook.isCancelled}, isCompleted = ${cook.isCompleted}")
}
