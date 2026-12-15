package workbench.functional.l06.demo

/** A recipe in the app. The shop cannot send the eggs of the omelet today. */
data class SavedRecipe(val id: String, val cookedBefore: Boolean, val ingredients: List<String>)

private val recipes = listOf(
    SavedRecipe("soup", true, listOf("pumpkin")),
    SavedRecipe("omelet", true, listOf("eggs")),
    SavedRecipe("pie", false, listOf("apples")),
).associateBy { it.id }

/** Gives the number of the order, or null when the shop refuses it. */
private fun order(ingredients: List<String>): String? = if ("eggs" in ingredients) null else "order-7"

sealed interface Outcome
data class Ordered(val orderId: String) : Outcome
data class NotAvailable(val recipeId: String) : Outcome
data class NotFound(val recipeId: String) : Outcome
data class NeverCooked(val recipeId: String) : Outcome
data class Refused(val recipeId: String) : Outcome

/** One chain. Each null on the way ends in the same last line. */
fun cookAgainChain(id: String): Outcome =
    recipes[id]?.let {
        it.takeIf { it.cookedBefore }?.let { order(it.ingredients) }?.let { Ordered(it) }
    } ?: run { NotAvailable(id) }

/** One line for each null. Each failure has its own outcome. */
fun cookAgain(id: String): Outcome {
    val recipe = recipes[id] ?: return NotFound(id)
    if (!recipe.cookedBefore) return NeverCooked(id)
    val orderId = order(recipe.ingredients) ?: return Refused(id)
    return Ordered(orderId).also { println("  log: $it") }
}

fun main() {
    for (id in listOf("soup", "stew", "pie", "omelet")) println("$id: ${cookAgainChain(id)}")
    for (id in listOf("soup", "stew", "pie", "omelet")) println("$id: ${cookAgain(id)}")
}
