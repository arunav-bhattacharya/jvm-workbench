package workbench.coroutines.l07

import kotlinx.coroutines.flow.catch
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.onCompletion
import kotlinx.coroutines.runBlocking
import java.io.IOException

/**
 * A delivery note of three lines, and a collector that saves each item.
 * No argument: the note is torn after two lines. "collector": the save of the eggs fails.
 * "try": the builder has try and catch around emit, and the save of the eggs fails.
 */
fun main(args: Array<String>) = runBlocking {
    val failIn = args.firstOrNull() ?: "upstream" // or "collector", or "try"
    if (failIn == "try") {
        val wrong = flow {
            try {
                emit("flour")
                emit("eggs")
            } catch (e: Exception) {   // wrong: this also catches the exception of the collector
                println("the builder caught: $e")
                emit("ABORTED")
            }
        }
        try {
            wrong.collect { item ->
                println("collect $item")
                if (item == "eggs") throw IllegalStateException("pantry shelf full")
            }
        } catch (e: Exception) {
            println("the caller got: ${e::class.simpleName}: " + e.message!!.lines().take(3).joinToString("\n") { it.trim() })
        }
        return@runBlocking
    }
    val lines = flow {
        emit("flour,2000,g")
        emit("eggs,12,pcs")
        if (failIn == "upstream") throw IOException("delivery note torn")
        emit("butter,250,g")
    }
    try {
        lines
            .map { it.substringBefore(",") }
            .onCompletion { cause -> println("onCompletion: cause = $cause") }
            .catch { e -> println("catch: $e"); emit("ABORTED") }
            .collect { item ->
                println("collect $item")
                if (failIn == "collector" && item == "eggs") throw IllegalStateException("pantry shelf full")
            }
        println("collect returned normally")
    } catch (e: Exception) {
        println("the caller got: $e")
    }
}
