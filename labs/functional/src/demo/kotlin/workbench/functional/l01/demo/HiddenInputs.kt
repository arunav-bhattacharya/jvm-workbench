package workbench.functional.l01.demo

import java.time.Clock
import java.time.Instant
import java.time.LocalDate
import java.time.ZoneOffset

/** One bag in the cupboard: the size that the shop sells, the grams that are left, and the date on the bag. */
data class Bag(val sizeGrams: Int, val leftGrams: Int, val bestBefore: LocalDate)

// Three globals. Each part of the program can read them and change them.
object Cupboard {
    var flour = Bag(sizeGrams = 1_000, leftGrams = 700, bestBefore = LocalDate.of(2026, 3, 31))
}

object Today {
    var clock: Clock = Clock.systemDefaultZone()
}

object ShoppingList {
    val lines = mutableListOf<String>()
}

/** The shopping helper. The signature has one input. The body has three inputs and two outputs. */
fun flourToBuy(neededGrams: Int): Int {
    val bag = Cupboard.flour                       // hidden input 1: a global
    val today = LocalDate.now(Today.clock)         // hidden input 2: the calendar
    val usable = if (today.isAfter(bag.bestBefore)) 0 else bag.leftGrams
    val missing = maxOf(neededGrams - usable, 0)
    val toBuy = (missing + bag.sizeGrams - 1) / bag.sizeGrams * bag.sizeGrams   // whole bags only
    ShoppingList.lines.add("$today: buy $toBuy g flour")                         // a hidden output
    return toBuy
}

fun clockOn(date: String): Clock = Clock.fixed(Instant.parse("${date}T10:00:00Z"), ZoneOffset.UTC)

fun main() {
    for (date in listOf("2026-03-31", "2026-04-01")) {
        Today.clock = clockOn(date)                // the calendar turns one page
        println("on $date: flourToBuy(1500) = ${flourToBuy(1_500)}")
    }
    Today.clock = Clock.systemDefaultZone()
    println("on your date, ${LocalDate.now()}: flourToBuy(1500) = ${flourToBuy(1_500)}")
    println("lines on the shopping list: ${ShoppingList.lines.size}")
}
