package workbench.coroutines.l07

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.flow.flowOn
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.withContext

private fun thread() = Thread.currentThread().name

private fun parse(line: String): Pair<String, Long> {
    println("parse  on ${thread()}")
    return line.split(",").let { it[0] to it[1].toLong() }
}

private fun format(line: Pair<String, Long>): String {
    println("format on ${thread()}")
    return "${line.first}: ${line.second}"
}

/**
 * Two lines of a delivery note go through four steps: read, parse, format and save.
 * No argument: flowOn(Dispatchers.IO) is below parse. "low": it is below format.
 * "wrong": the builder calls emit inside withContext(Dispatchers.IO).
 */
fun main(args: Array<String>) = runBlocking {
    if (args.firstOrNull() == "wrong") {
        try {
            flow {
                withContext(Dispatchers.IO) { emit("flour,2000,g") } // emit from another context
            }.collect { println("collected $it") }
        } catch (e: IllegalStateException) {
            println("IllegalStateException: " + e.message!!.lines().take(3).joinToString("\n") { it.trim() })
        }
        return@runBlocking
    }
    val lines = flow {
        for (line in listOf("flour,2000,g", "eggs,12,pcs")) {
            Thread.sleep(50) // a blocking read from the delivery note file
            println("read   on ${thread()}")
            emit(line)
        }
    }
    val chain =
        if (args.firstOrNull() == "low")
            lines.map(::parse).map(::format).flowOn(Dispatchers.IO)   // read, parse and format are above flowOn
        else
            lines.map(::parse).flowOn(Dispatchers.IO).map(::format)   // read and parse are above flowOn
    chain.collect { println("save   on ${thread()}  $it") }
}
