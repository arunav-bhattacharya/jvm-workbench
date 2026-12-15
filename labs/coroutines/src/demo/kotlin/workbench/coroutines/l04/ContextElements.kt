package workbench.coroutines.l04

import kotlinx.coroutines.CoroutineName
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.asContextElement
import kotlinx.coroutines.job
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.withContext
import kotlin.coroutines.ContinuationInterceptor

private val guest = ThreadLocal<String?>()   // a note on the cook's apron, not on the dish

fun main() = runBlocking {
    // 1. a context is a set of elements; + combines them, and the right side wins for the same key
    val ctx = Dispatchers.IO + CoroutineName("soup")
    val renamed = ctx + CoroutineName("salad")
    println("ctx[CoroutineName]     = ${ctx[CoroutineName]}")
    println("renamed[CoroutineName] = ${renamed[CoroutineName]}")
    println("dispatcher by its key  = ${renamed[ContinuationInterceptor]}")
    println("one more name on the right = ${(renamed + CoroutineName("late"))[CoroutineName]}")

    // 2. a child gets the context of its scope, then the argument of the builder, then a new Job
    withContext(Dispatchers.IO + CoroutineName("soup")) {
        val block = coroutineContext.job
        launch(CoroutineName("salad")) {
            println("child: name            = ${coroutineContext[CoroutineName]}")
            println("child: dispatcher      = ${coroutineContext[ContinuationInterceptor]}")
            println("child: has its own Job = ${coroutineContext.job !== block}")
            println("child: Job is a child of the Job of the block = ${coroutineContext.job in block.children}")
        }
    }

    // 3. a ThreadLocal does not follow a coroutine to another thread
    guest.set("ana")
    println("main thread sees              ${guest.get()}")
    withContext(Dispatchers.Default) { println("on Default, plain ThreadLocal  ${guest.get()}") }

    // 4. asContextElement copies the value in and out whenever the coroutine runs on a thread
    withContext(Dispatchers.Default + guest.asContextElement()) {
        println("on Default, asContextElement  ${guest.get()}")
    }
}
