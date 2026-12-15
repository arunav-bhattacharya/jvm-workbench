package workbench.functional.l08.demo

import java.time.Clock
import java.time.LocalDate
import java.time.ZoneOffset
import java.time.temporal.ChronoUnit

data class Jar(val name: String, val useBy: LocalDate, val onShoppingList: Boolean = false)

/** Before: the loop reads the clock, decides, and acts. A test needs a pantry, a phone and a clock. */
class OldPantryCheck(private val jars: () -> List<Jar>, private val remove: (String) -> Unit,
                     private val buy: (String) -> Unit, private val clock: Clock) {
    fun run() {
        for (jar in jars()) {
            val daysLeft = ChronoUnit.DAYS.between(LocalDate.now(clock), jar.useBy)
            if (daysLeft < 0) remove(jar.name)
            else if (daysLeft <= 2 && !jar.onShoppingList) buy(jar.name)
        }
    }
}

/** What to do with one jar: a value, and not an action. */
sealed interface JarAction {
    data class ThrowOut(val name: String) : JarAction
    data class Buy(val name: String, val daysLeft: Long) : JarAction
    data class Wait(val name: String) : JarAction
}

/** The core: each rule is here, and the date is a parameter. */
fun decideJars(jars: List<Jar>, today: LocalDate): List<JarAction> = jars.map { jar ->
    val daysLeft = ChronoUnit.DAYS.between(today, jar.useBy)
    when {
        daysLeft < 0 -> JarAction.ThrowOut(jar.name)
        daysLeft <= 2 && !jar.onShoppingList -> JarAction.Buy(jar.name, daysLeft)
        else -> JarAction.Wait(jar.name)
    }
}

/** The shell: read, call the core, act. It has no rule. */
class PantryCheck(private val jars: () -> List<Jar>, private val remove: (String) -> Unit,
                  private val buy: (String) -> Unit, private val clock: Clock) {
    fun run() {
        for (action in decideJars(jars(), LocalDate.now(clock))) when (action) {
            is JarAction.ThrowOut -> remove(action.name)
            is JarAction.Buy -> buy(action.name)
            is JarAction.Wait -> Unit
        }
    }
}

fun main() {
    val today = LocalDate.of(2026, 3, 10)
    val jars = listOf(
        Jar("jam", LocalDate.of(2026, 3, 9)), Jar("pesto", LocalDate.of(2026, 3, 12)),
        Jar("olives", LocalDate.of(2026, 3, 11), onShoppingList = true), Jar("honey", LocalDate.of(2027, 1, 1)),
    )
    println("the core, two days:")
    println("  10 March: ${decideJars(jars, today)}")
    println("  13 March: ${decideJars(jars, today.plusDays(3))}")
    val clock = Clock.fixed(today.atStartOfDay().toInstant(ZoneOffset.UTC), ZoneOffset.UTC)
    println("the old loop and the new shell, 10 March:")
    OldPantryCheck({ jars }, { println("  old: remove $it") }, { println("  old: buy $it") }, clock).run()
    PantryCheck({ jars }, { println("  new: remove $it") }, { println("  new: buy $it") }, clock).run()
}
