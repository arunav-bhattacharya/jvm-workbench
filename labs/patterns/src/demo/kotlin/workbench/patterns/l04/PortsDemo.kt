package workbench.patterns.l04

import java.util.concurrent.TimeoutException

// One desk and three warehouses: the old program, a new one, and a lambda for a test. The desk is the same each time.

// the port: the words of the shop
fun interface Store { fun reserve(product: String, kilos: Int): Answer }
sealed interface Answer {
    data class Held(val id: String) : Answer
    data object NoStock : Answer
    data object Closed : Answer
}

// the desk knows only the port
class Desk(private val store: Store) {
    fun order(product: String, kilos: Int): String =
        when (val answer = store.reserve(product, kilos)) {           // no else: each answer has a line
            is Answer.Held -> "placed, hold ${answer.id}"
            Answer.NoStock -> "refused, no stock"
            Answer.Closed -> "try again later"
        }
}

// two programs that we cannot change. Each has its own words, codes and exceptions.
class OldProgram {
    fun hold(item: String, weight: String): String = if (weight.toInt() <= 50) "00|H$item" else "51|"
}
class NewProgram {
    fun book(item: Int, grams: Long): Long {
        if (item == 5150) throw TimeoutException("no answer in 120 ms")
        return if (grams <= 50_000) 9_000L + item else -1
    }
}

private fun itemNumber(product: String) = if (product == "TEA") 5150 else 4711

// one adapter for each program. The codes 00, 51 and -1 are only here.
class OldStore(private val old: OldProgram) : Store {
    override fun reserve(product: String, kilos: Int): Answer {
        val (code, id) = old.hold("${itemNumber(product)}", "$kilos").split("|")
        return if (code == "00") Answer.Held(id) else Answer.NoStock
    }
}
class NewStore(private val program: NewProgram) : Store {
    override fun reserve(product: String, kilos: Int): Answer =
        try {
            val id = program.book(itemNumber(product), kilos * 1_000L)
            if (id < 0) Answer.NoStock else Answer.Held("N$id")
        } catch (e: TimeoutException) {
            Answer.Closed
        }
}

private fun show(name: String, store: Store) {
    val desk = Desk(store)
    println("$name 2 kg flour: " + desk.order("FLOUR", 2))
    println("$name 60 kg flour: " + desk.order("FLOUR", 60))
    println("$name 1 kg tea: " + desk.order("TEA", 1))
}

fun main() {
    show("old program,", OldStore(OldProgram()))
    show("new program,", NewStore(NewProgram()))
    println("a test,      1 kg tea: " + Desk { _, _ -> Answer.Held("TEST") }.order("TEA", 1))
}
