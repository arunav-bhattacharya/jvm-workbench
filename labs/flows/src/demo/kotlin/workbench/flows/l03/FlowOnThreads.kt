package workbench.flows.l03

import kotlinx.coroutines.asCoroutineDispatcher
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.flow.flowOn
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.onEach
import kotlinx.coroutines.runBlocking
import java.util.concurrent.Executors

fun log(stage: String, v: Any?) = println("  %-8s %-6s thread=%s".format(stage, v, Thread.currentThread().name))

fun main() {
    // debug mode adds " @coroutine#N" to thread names, so you can count the coroutines
    System.setProperty("kotlinx.coroutines.debug", "on")
    val io = Executors.newSingleThreadExecutor { r -> Thread(r, "io-thread") }.asCoroutineDispatcher()
    val cpu = Executors.newSingleThreadExecutor { r -> Thread(r, "cpu-thread") }.asCoroutineDispatcher()

    runBlocking {
        println("=== two flowOn calls: two walls, three rooms")
        flow { for (i in 1..2) { log("emit", i); emit(i) } }
            .map { log("map1", it); it }
            .flowOn(io)
            .map { log("map2", it); it }
            .flowOn(cpu)
            .collect { log("collect", it) }

        println("=== flowOn at the end of the chain: the store runs behind the wall")
        flow { for (line in listOf("flour", "eggs")) { log("read", line); emit(line) } }
            .map { log("parse", it); it }
            .onEach { log("store", it) }               // above flowOn, so it runs on io
            .flowOn(io)
            .collect { }

        println("=== flowOn directly below the last line that must move")
        flow { for (line in listOf("flour", "eggs")) { log("read", line); emit(line) } }
            .map { log("parse", it); it }
            .flowOn(io)
            .onEach { log("store", it) }               // below flowOn, so it runs with the collector
            .collect { }
    }
    io.close(); cpu.close()
}
