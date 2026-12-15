package workbench.coroutines.l03

import kotlinx.coroutines.CoroutineName
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Job
import kotlinx.coroutines.async
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.job
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking

/** Prints a Job and all of its children, indented. */
fun Job.printTree(indent: String = "") {
    // every coroutine is also a CoroutineScope, so we can read the name from its context
    val name = (this as? CoroutineScope)?.coroutineContext?.get(CoroutineName)?.name ?: "(coroutineScope)"
    println("$indent$name  active=$isActive  children=${children.count()}")
    children.forEach { it.printTree("$indent    ") }
}

/** No argument: each dish takes 300 ms. "short": the gravy takes 50 ms, so it ends before the print. */
fun main(args: Array<String>) = runBlocking(CoroutineName("dinner")) {
    val gravyMs = if (args.firstOrNull() == "short") 50L else 300L
    val course = launch(CoroutineName("main-course")) {
        coroutineScope {
            async(CoroutineName("roast")) { delay(300) }
            async(CoroutineName("potatoes")) { delay(300) }
            launch(CoroutineName("gravy")) { delay(gravyMs) }
            delay(100) // give the children time to start
            println("tree at 100 ms, seen from the dinner coroutine:")
            this@runBlocking.coroutineContext.job.printTree()
        }
    }
    course.join()
    println("after join: dinner has ${coroutineContext.job.children.count()} children")
}
