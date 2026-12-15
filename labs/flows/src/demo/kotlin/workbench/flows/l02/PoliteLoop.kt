package workbench.flows.l02

import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.flow.take
import kotlinx.coroutines.runBlocking

/** 1,000 dishes, a diner who wants one, and a cook with a catch around emit. How many warnings? */
fun main() = runBlocking {
    println("=== catch (e: Exception) around emit, then take(1)")
    val warnings = mutableListOf<String>()
    var emitCalls = 0
    val got = mutableListOf<Int>()
    flow {
        for (dish in 1..1_000) {
            try {
                emitCalls++
                emit(dish)
            } catch (e: Exception) {
                warnings += "${e::class.simpleName}: ${e.message?.lineSequence()?.first()}"
            }
        }
    }.take(1).collect { got += it }
    println("collect returned. got=$got, emit calls=$emitCalls, warnings=${warnings.size}")
    println("warning 1:    ${warnings.first()}")
    println("warning 2:    ${warnings[1]}")
    println("warning 1000: ${warnings.last()}")

    println("=== try and finally around the loop, then take(1)")
    var calls = 0
    var cleanup = 0
    val one = mutableListOf<Int>()
    flow {
        try {
            for (dish in 1..1_000) { calls++; emit(dish) }
        } finally {
            cleanup++
        }
    }.take(1).collect { one += it }
    println("collect returned. got=$one, emit calls=$calls, finally ran $cleanup time")
}
