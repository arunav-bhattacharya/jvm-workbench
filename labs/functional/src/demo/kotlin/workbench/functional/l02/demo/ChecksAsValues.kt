package workbench.functional.l02.demo

data class Dish(val name: String, val minutes: Int, val diet: String, val main: String, val nuts: Boolean = false)
data class Problem(val check: String, val dish: String)

// A check is a function from a dish to a problem. The result is null when the dish passes.
typealias Check = (Dish) -> Problem?

// Each check is a value: a lambda in a `val`.
val readyInAnHour: Check = { d -> if (d.minutes > 60) Problem("too-slow", d.name) else null }
val autumnOnly: Check = { d -> if (d.main in setOf("pumpkin", "leek", "apple", "mushroom")) null else Problem("out-of-season", d.name) }
val meatFree: Check = { d -> if (d.diet == "meat") Problem("has-meat", d.name) else null }
val noNuts: Check = { d -> if (d.nuts) Problem("has-nuts", d.name) else null }

// Each guest has a list. A new check for one guest changes no line above.
val everyone: List<Check> = listOf(readyInAnHour, autumnOnly)
val forSam: List<Check> = everyone + meatFree             // Sam is vegetarian
val forAlex: List<Check> = listOf(noNuts) + everyone      // Alex cannot eat nuts

// A function that takes any object also fits: each Dish is an Any.
val logAll: (Any) -> Problem? = { thing -> println("  looked at $thing"); null }
val withLog: List<Check> = listOf(logAll, readyInAnHour)

/** Runs the checks in order, and stops at the first problem. It does not know any check. */
fun firstProblem(d: Dish, checks: List<Check>): Problem? = checks.firstNotNullOfOrNull { check -> check(d) }

fun main() {
    val dishes = listOf(
        Dish("pumpkin soup", 40, "vegan", "pumpkin"),
        Dish("slow roast", 180, "meat", "beef"),
        Dish("leek and bacon tart", 50, "meat", "leek"),
        Dish("strawberry cake", 45, "vegetarian", "strawberry", nuts = true),
    )
    for (d in dishes) {
        val all = firstProblem(d, everyone)?.check ?: "ok"
        val sam = firstProblem(d, forSam)?.check ?: "ok"
        val alex = firstProblem(d, forAlex)?.check ?: "ok"
        println("${d.name}: everyone=$all, Sam=$sam, Alex=$alex")
    }
    firstProblem(dishes[0], withLog)
}
