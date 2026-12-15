package workbench.functional.l01.demo

import java.time.LocalTime

data class Recipe(val name: String, val minutes: Int, val ingredients: Set<String>)

val DINNER_TIME: LocalTime = LocalTime.of(19, 30)

/** The things outside: the time of the evening, the cupboard, and a log of each effect. */
object Evening {
    var now: LocalTime = LocalTime.of(18, 0)
    val inCupboard = mutableSetOf("flour", "eggs", "milk")
    val log = mutableListOf<String>()
}

/** Before: the two rules and the three effects are in one function. */
fun cookTonightBefore(recipe: Recipe) {
    val now = Evening.now
    if (now.plusMinutes(recipe.minutes.toLong()).isAfter(DINNER_TIME)) { Evening.log.add("${recipe.name}: not enough time"); return }
    if (!Evening.inCupboard.containsAll(recipe.ingredients)) { Evening.log.add("${recipe.name}: something is missing"); return }
    Evening.log.add("timer: ${recipe.minutes} min")
    Evening.inCupboard.removeAll(recipe.ingredients)
}

/** Step 1: the decision is a value. */
sealed interface Plan {
    data class Cook(val recipe: String, val minutes: Int, val ingredients: Set<String>) : Plan
    data class Skip(val recipe: String, val reason: String) : Plan
}

/** Step 2: the core. The recipe, the time and the cupboard come in as values, and the decision goes out. */
fun decide(recipe: Recipe, now: LocalTime, inCupboard: Set<String>): Plan = when {
    now.plusMinutes(recipe.minutes.toLong()).isAfter(DINNER_TIME) -> Plan.Skip(recipe.name, "not enough time")
    !inCupboard.containsAll(recipe.ingredients) -> Plan.Skip(recipe.name, "something is missing")
    else -> Plan.Cook(recipe.name, recipe.minutes, recipe.ingredients)
}

/** Step 3: the shell. It reads, calls the core, and does the effect of each kind of decision. */
fun cookTonight(recipe: Recipe) {
    when (val plan = decide(recipe, Evening.now, Evening.inCupboard.toSet())) {
        is Plan.Cook -> {
            Evening.log.add("timer: ${plan.minutes} min")
            Evening.inCupboard.removeAll(plan.ingredients)
        }
        is Plan.Skip -> Evening.log.add("${plan.recipe}: ${plan.reason}")
    }
}

fun main() {
    val pancakes = Recipe("pancakes", 25, setOf("flour", "eggs", "milk"))
    val stew = Recipe("stew", 120, setOf("flour"))
    val omelette = Recipe("omelette", 10, setOf("eggs", "cheese"))
    val six = LocalTime.of(18, 0)
    val cupboard = setOf("flour", "eggs", "milk")

    // Three checks of the core, one for each branch. No fake, no reset.
    println(decide(pancakes, six, cupboard))
    println(decide(stew, six, cupboard))
    println(decide(omelette, six, cupboard))

    // The shell, two times.
    cookTonight(omelette)
    cookTonight(pancakes)
    println("log: ${Evening.log}")
    println("cupboard: ${Evening.inCupboard}")
}
