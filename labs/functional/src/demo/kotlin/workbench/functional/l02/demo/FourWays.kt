package workbench.functional.l02.demo

// One check, "does this dish take too long?", in four forms. The type of each form is (Int) -> Boolean.

// 1. A lambda. Its value is its last expression.
val tooSlowLambda: (Int) -> Boolean = { minutes -> minutes > 60 }

// 2. An anonymous function. Here `return` leaves this function.
val tooSlowAnon: (Int) -> Boolean = fun(minutes: Int): Boolean {
    if (minutes < 0) return true                   // a negative time is an error, so report it too
    return minutes > 60
}

// 3. A reference to a function with a name.
fun isTooSlow(minutes: Int): Boolean = minutes > 60
val tooSlowRef: (Int) -> Boolean = ::isTooSlow

// 4. An object of a class that implements the function type.
class TooSlow(private val maxMinutes: Int) : (Int) -> Boolean {
    override fun invoke(minutes: Int): Boolean = minutes > maxMinutes
}

// Wrong line: a `return` in a lambda.
// val wrong: (Int) -> Boolean = { minutes -> if (minutes < 0) return true; minutes > 60 }

// The same early exit with a label: `return@slow` leaves only the lambda.
val tooSlowLabel: (Int) -> Boolean = slow@{ minutes -> if (minutes < 0) return@slow true; minutes > 60 }

// Three more references. An unbound reference takes the object as its first parameter.
class Guest(val patience: Int) {
    fun waits(minutes: Int): Boolean = minutes <= patience
}
val unbound: (Guest, Int) -> Boolean = Guest::waits
val bound: (Int) -> Boolean = Guest(30)::waits
val newGuest: (Int) -> Guest = ::Guest

// A function type with a receiver: in the lambda, `this` is the Int.
val isQuarterHour: Int.() -> Boolean = { this % 15 == 0 }

// A function type that can be null: the caller can leave out the callback.
fun check(minutes: Int, rule: (Int) -> Boolean, onHit: ((Int) -> Unit)? = null): Boolean {
    val hit = rule(minutes)
    if (hit) onHit?.invoke(minutes)
    return hit
}

fun main() {
    val rules = listOf(tooSlowLambda, tooSlowAnon, tooSlowRef, TooSlow(60))
    for (minutes in listOf(45, 90, -5)) println("$minutes -> ${rules.map { rule -> rule(minutes) }}")
    println("with a label, -5 -> ${tooSlowLabel(-5)}")
    println("unbound: ${unbound(Guest(30), 45)}, bound: ${bound(45)}, constructor: ${newGuest(30).patience}")
    println("45.isQuarterHour() = ${45.isQuarterHour()}, 50.isQuarterHour() = ${50.isQuarterHour()}")
    check(90, tooSlowRef) { println("callback: $it minutes is too slow") }
    println("no callback: ${check(90, tooSlowRef)}")
}
