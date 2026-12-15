package workbench.functional.l01.demo

import java.time.LocalDate
import java.util.UUID

// Bag, Today and clockOn are in HiddenInputs.kt.

const val FLOUR_GRAMS_PER_CUP = 120

data class Item(val name: String, val grams: Int)

object Stats {
    var portions = 0
}

// Six functions. Which of them are pure?
fun gramsFor(cups: Int): Int = cups * FLOUR_GRAMS_PER_CUP                              // 1

fun isFresh(bag: Bag): Boolean = !LocalDate.now(Today.clock).isAfter(bag.bestBefore)   // 2

fun totalGrams(items: MutableList<Item>): Int {                                        // 3
    items.sortBy { it.name }
    return items.sumOf { it.grams }
}

fun newJarLabel(): String = UUID.randomUUID().toString().take(8)                       // 4

fun shortName(recipe: String): String = recipe.take(12)                                // 5

fun portion(grams: Int): Int {                                                         // 6
    Stats.portions++
    return grams / 4
}

// The test: call each function two times with the same arguments, and look at the things outside it.
fun main() {
    println("1 gramsFor(2):      ${gramsFor(2)}, ${gramsFor(2)}")

    val bag = Bag(sizeGrams = 1_000, leftGrams = 700, bestBefore = LocalDate.of(2026, 3, 31))
    Today.clock = clockOn("2026-03-31")
    val march = isFresh(bag)
    Today.clock = clockOn("2026-04-01")
    println("2 isFresh(bag):     $march on 2026-03-31, ${isFresh(bag)} on 2026-04-01")

    val items = mutableListOf(Item("sugar", 100), Item("flour", 200), Item("eggs", 30))
    val before = items.map { it.name }
    println("3 totalGrams(list): ${totalGrams(items)}, ${totalGrams(items)}; the list was $before, and is now ${items.map { it.name }}")

    println("4 newJarLabel():    ${if (newJarLabel() == newJarLabel()) "two equal labels" else "two different labels"}")
    println("5 shortName(name):  ${shortName("Sunday pancakes")}, ${shortName("Sunday pancakes")}")
    println("6 portion(600):     ${portion(600)}, ${portion(600)}; Stats.portions went from 0 to ${Stats.portions}")
}
