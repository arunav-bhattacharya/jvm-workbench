package workbench.executors.l07

import java.util.concurrent.CompletableFuture
import java.util.concurrent.atomic.AtomicBoolean

/** Adds one handler to a future. The flag records that the function of the handler ran. */
private fun show(name: String, attach: (CompletableFuture<String>, AtomicBoolean) -> CompletableFuture<String>) {
    for (fails in listOf(false, true)) {
        val grill: CompletableFuture<String> =
            if (fails) CompletableFuture.failedFuture(IllegalStateException("the steak burned"))
            else CompletableFuture.completedFuture("steak")
        val ran = AtomicBoolean()
        val next = attach(grill, ran)
            .handle { v, ex -> if (ex == null) "gets \"$v\"" else "fails: ${(ex.cause ?: ex).message}" }
            .join()
        println("%-21s after a %s: %-13s the next step %s".format(
            name, if (fails) "failure" else "success", if (ran.get()) "ran," else "did not run,", next))
    }
}

/** Four handlers, each after a success and after a failure: did its function run, and what does the next step get? */
fun main() {
    show("exceptionally") { f, ran ->
        f.exceptionally { ran.set(true); "spare steak" }
    }
    show("handle") { f, ran ->
        f.handle { v, ex -> ran.set(true); if (ex == null) "$v, plated" else "an apology" }
    }
    show("whenComplete") { f, ran ->
        f.whenComplete { _, _ -> ran.set(true) }
    }
    show("exceptionallyCompose") { f, ran ->
        f.exceptionallyCompose { ran.set(true); CompletableFuture.supplyAsync { "steak from grill 2" } }
    }
}
