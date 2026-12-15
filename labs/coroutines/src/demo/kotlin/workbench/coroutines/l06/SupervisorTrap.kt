package workbench.coroutines.l06

import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancelAndJoin
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking

private var since = 0L
private fun stamp(msg: String) = println("%5d ms  %s".format((System.nanoTime() - since) / 1_000_000, msg))

fun main(args: Array<String>) = runBlocking {
    since = System.nanoTime()
    val plain = args.firstOrNull() == "plain"
    val dessert: suspend CoroutineScope.() -> Unit = {
        try { delay(300); stamp("trap child: still running, nobody cancelled me") } finally { stamp("trap child: finally") }
    }
    val dinner = launch {
        if (plain) {
            launch(block = dessert)   // a usual child of the dinner
        } else {
            // wrong: this is not a supervised child of the dinner. Its parent is the new SupervisorJob,
            // which has no parent. So the dinner does not wait for this coroutine, and does not cancel it.
            launch(SupervisorJob(), block = dessert)
        }
        launch {
            try { delay(300); stamp("normal child: done") } finally { stamp("normal child: finally") }
        }
    }
    delay(100)
    dinner.cancelAndJoin()
    stamp("dinner cancelled and joined")
    delay(400)
    stamp("main done")
}
