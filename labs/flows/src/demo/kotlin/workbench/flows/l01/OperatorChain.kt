package workbench.flows.l01

import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.runBlocking

/** The number of frames on the stack of this thread, down to the coroutine machinery. */
fun stackHeight(): Int =
    Thread.currentThread().stackTrace
        .drop(2)                                                   // getStackTrace and stackHeight
        .takeWhile { !it.className.startsWith("kotlin.coroutines.jvm.internal.BaseContinuationImpl") }
        .size

/** One cook, a helper who adds sauce (map), a helper who checks each plate (filter), and one diner. */
fun main() = runBlocking {
    println("=== the toy flow: map, then filter")
    toyFlow {
        for (id in 1..3) {
            println("cook    emit($id)")
            emit(id)
            println("cook    emit($id) returned")
        }
    }
        .map { println("  map     $it -> ${it * 100}"); it * 100 }
        .filter { println("  filter  $it"); it != 200 }
        .collect { println("    diner   got $it") }

    println("=== the toy flow: the stack of the diner grows with each map")
    var before = 0
    for (maps in 0..3) {
        var dinner: ToyFlow<Int> = toyFlow { emit(1) }
        repeat(maps) { dinner = dinner.map { it + 1 } }
        dinner.collect { v ->
            val height = stackHeight()
            println("  $maps map: got $v, ${height} frames" + if (maps > 0) ", ${height - before} more" else "")
            before = height
        }
    }

    println("=== kotlinx flow { }: the same")
    for (maps in 0..3) {
        var dinner: Flow<Int> = flow { emit(1) }
        repeat(maps) { dinner = dinner.map { it + 1 } }
        dinner.collect { v ->
            val height = stackHeight()
            println("  $maps map: got $v, ${height} frames" + if (maps > 0) ", ${height - before} more" else "")
            before = height
        }
    }
}

/** filter is map with an if around the emit. The lab asks you to write it; this copy is for the demo. */
fun <T> ToyFlow<T>.filter(predicate: suspend (T) -> Boolean): ToyFlow<T> =
    toyFlow { this@filter.collect { value -> if (predicate(value)) emit(value) } }
