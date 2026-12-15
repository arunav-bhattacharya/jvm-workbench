package workbench.flows.l03

import kotlinx.coroutines.CoroutineName
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.asCoroutineDispatcher
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.flow.flowOf
import kotlinx.coroutines.flow.flowOn
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.withContext
import java.util.concurrent.Executors

/** When does flowOn build a channel? `ahead` (HandMadeFlowOn.kt) counts the emit calls that return while the collector holds value 1. */
fun main() {
    System.setProperty("kotlinx.coroutines.debug", "on")
    val io = Executors.newSingleThreadExecutor { r -> Thread(r, "io-thread") }.asCoroutineDispatcher()
    val cpu = Executors.newSingleThreadExecutor { r -> Thread(r, "cpu-thread") }.asCoroutineDispatcher()

    runBlocking {
        println("=== flowOn(CoroutineName): the dispatcher is the same, so no channel")
        flow { for (i in 1..2) { log("emit", i); emit(i) } }
            .flowOn(CoroutineName("renamed"))
            .collect { log("collect", it) }

        println("=== the same dispatcher or a different one")
        ahead("collector on main, flowOn(io)") { it.flowOn(io) }
        withContext(io) { ahead("collector on io, flowOn(io)") { it.flowOn(io) } }
        withContext(Dispatchers.Default) { ahead("on Default, flowOn(IO)") { it.flowOn(Dispatchers.IO) } }

        println("=== two flowOn calls")
        ahead("flowOn(io).flowOn(cpu)") { it.flowOn(io).flowOn(cpu) }
        ahead("flowOn(io).map.flowOn(cpu)") { f -> f.flowOn(io).map { it }.flowOn(cpu) }
        flow { log("emit", 1); emit(1) }.flowOn(io).flowOn(cpu).collect { log("collect", it) }
    }

    println("=== toString() of two flowOn calls in sequence (a debug text, and not an API)")
    println("  " + flowOf(1, 2, 3).flowOn(Dispatchers.IO).flowOn(Dispatchers.Default).toString().substringAfter(" -> "))

    println("=== a Job in flowOn")
    try {
        flowOf(1).flowOn(Job())
    } catch (e: IllegalArgumentException) {
        println("  IllegalArgumentException: " + e.message!!.substringBefore(" Had"))
    }
    io.close(); cpu.close()
}
