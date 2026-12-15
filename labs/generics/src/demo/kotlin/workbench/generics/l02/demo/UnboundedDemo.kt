package workbench.generics.l02.demo

/** An unbounded T is "some type, maybe nullable". You may only use what every type has. */
fun <T> describe(x: T): String = "value=$x, hash=${x.hashCode()}"   // toString and hashCode work on Any?

// Wrong moves. Uncomment ONE at a time, predict the error, then run.
// fun <T> lengthOf(x: T) = x.length
// fun <T> bigger(a: T, b: T): T = if (a > b) a else b

fun main() {
    println(describe("Gala"))
    println(describe(180))
    println(describe(null))        // null is allowed: a T with no bound can be a nullable type

    // A probe: what is the type of a plain null?
    val nothing = null
    // val probe: Int = nothing
    println("a plain null prints as $nothing")
}
