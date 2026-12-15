package workbench.kotlin.l05.demo

import kotlin.contracts.ExperimentalContracts
import kotlin.contracts.InvocationKind
import kotlin.contracts.contract

/** Runs a step of a job and prints its name. The contract says: the block runs one time, during this call. */
@OptIn(ExperimentalContracts::class)
inline fun step(name: String, block: () -> Unit) {
    contract { callsInPlace(block, InvocationKind.EXACTLY_ONCE) }
    println("step: $name")
    block()
}

fun main() {
    val sheets: Int                                // a val with no value yet
    step("count the sheets") { sheets = 250 * 2 }
    println("sheets = $sheets")
}
