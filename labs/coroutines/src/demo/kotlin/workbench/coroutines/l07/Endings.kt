package workbench.coroutines.l07

import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.catch
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.flow.onCompletion
import kotlinx.coroutines.flow.retry
import kotlinx.coroutines.flow.take
import kotlinx.coroutines.runBlocking
import java.io.IOException

private fun note(torn: Boolean): Flow<String> = flow {
    emit("flour")
    emit("eggs")
    if (torn) throw IOException("delivery note torn")
    emit("butter")
}

private fun Flow<String>.watched(): Flow<String> = onCompletion { cause ->
    println("   onCompletion: cause = $cause")
    if (cause is CancellationException) println("   this cause is a CancellationException")
}

/** Five ends of one flow, and the cause that onCompletion gets for each. Then retry(1). */
fun main() = runBlocking {
    println("1. a normal end")
    note(torn = false).watched().collect { }

    println("2. the note is torn")
    runCatching { note(torn = true).watched().collect { } }.onFailure { println("   the caller got: $it") }

    println("3. the collector fails")
    runCatching { note(torn = false).watched().collect { error("pantry shelf full") } }.onFailure { println("   the caller got: $it") }

    println("4. the collector stops early, with take(1)")
    note(torn = false).watched().take(1).collect { }

    println("5. the note is torn, and onCompletion is below catch")
    note(torn = true).catch { emit("ABORTED") }.watched().collect { }

    println("6. retry(1): the first try fails after flour")
    var tries = 0
    val shaky = flow {
        tries++
        println("   try $tries starts at the top")
        emit("flour")
        if (tries == 1) throw IOException("delivery note torn")
        emit("eggs")
    }
    shaky.retry(1).collect { println("   collect $it") }
}
