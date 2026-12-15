package workbench.coroutines.l06

import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.async
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.supervisorScope

private var begin = 0L
private fun at(msg: String) = println("%5d ms  %s".format((System.nanoTime() - begin) / 1_000_000, msg))

fun main(args: Array<String>) = runBlocking {
    begin = System.nanoTime()
    val supervised = args.firstOrNull() == "supervisor"
    // three trays as async, and a try around each await
    val bakeAll: suspend CoroutineScope.() -> Map<String, String> = {
        val trays = mapOf(
            "cookies" to async { delay(300) },
            "scones" to async { delay(50); throw BurnedException("the scones burned") },
            "muffins" to async { delay(100) },
        )
        trays.mapValues { (name, tray) ->
            try {
                tray.await()
                "baked"
            } catch (e: CancellationException) {
                at("await of the $name threw ${e::class.simpleName}")
                throw e
            } catch (e: BurnedException) {
                at("await of the $name threw BurnedException")
                "failed: ${e.message}"
            }
        }
    }
    try {
        val result = if (supervised) supervisorScope(bakeAll) else coroutineScope(bakeAll)
        at("the scope returned $result")
    } catch (e: BurnedException) {
        at("the scope threw BurnedException: ${e.message}")
    }
}
