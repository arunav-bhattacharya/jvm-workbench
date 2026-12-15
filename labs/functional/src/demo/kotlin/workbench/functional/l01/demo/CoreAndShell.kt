package workbench.functional.l01.demo

import java.time.Clock
import java.time.LocalDate
import java.util.concurrent.atomic.AtomicInteger

// Bag, Cupboard, ShoppingList and clockOn are in HiddenInputs.kt.

/** The core. Each input is a parameter, and the return value is the only output. */
fun gramsToBuy(neededGrams: Int, bag: Bag, today: LocalDate): Int {
    val usable = if (today.isAfter(bag.bestBefore)) 0 else bag.leftGrams
    val missing = maxOf(neededGrams - usable, 0)
    val bags = (missing + bag.sizeGrams - 1) / bag.sizeGrams      // round up to whole bags
    return bags * bag.sizeGrams
}

/** Also the core: it decides the text of the line. It does not write the line. */
fun shoppingLine(ingredient: String, grams: Int, today: LocalDate): String = "$today: buy $grams g $ingredient"

/** The shell: read the inputs, call the core, do the effect. It has no `if` and no arithmetic. */
fun flourToBuy(neededGrams: Int, clock: Clock): Int {
    val bag = Cupboard.flour                                          // 1. read the inputs
    val today = LocalDate.now(clock)
    val grams = gramsToBuy(neededGrams, bag, today)                   // 2. decide
    ShoppingList.lines.add(shoppingLine("flour", grams, today))       // 3. do the effect
    return grams
}

fun main() {
    val bag = Bag(sizeGrams = 1_000, leftGrams = 700, bestBefore = LocalDate.of(2026, 3, 31))
    val march31 = LocalDate.of(2026, 3, 31)
    val april1 = LocalDate.of(2026, 4, 1)

    // The core, with plain values: no clock, no cupboard, no list.
    println("gramsToBuy(1500, bag, 2026-03-31) = ${gramsToBuy(1_500, bag, march31)}")
    println("gramsToBuy(1500, bag, 2026-04-01) = ${gramsToBuy(1_500, bag, april1)}")
    println("gramsToBuy(1700, bag, 2026-03-31) = ${gramsToBuy(1_700, bag, march31)}")
    println("gramsToBuy(500, bag, 2026-03-31)  = ${gramsToBuy(500, bag, march31)}")

    // The core on 8 threads at the same time. No lock: the calls share nothing that changes.
    val wrong = AtomicInteger()
    val threads = List(8) { Thread { repeat(100_000) { if (gramsToBuy(1_500, bag, april1) != 2_000) wrong.incrementAndGet() } } }
    threads.forEach { it.start() }
    threads.forEach { it.join() }
    println("8 threads, 100000 calls each: ${wrong.get()} wrong answers")
    println("lines on the shopping list after the calls of the core: ${ShoppingList.lines.size}")

    // The shell, one time, with a fixed clock.
    println("flourToBuy(1500, clockOn(\"2026-04-01\")) = ${flourToBuy(1_500, clockOn("2026-04-01"))}")
    println("shopping list: ${ShoppingList.lines}")
}
