package workbench.functional.l04.demo

data class Recipe(val id: Int, val name: String)
data class Review(val recipeId: Int, val stars: Int)

var comparisons = 0L

/** Two loops, written as a chain: for each recipe, look at each review. */
fun matchSlow(recipes: List<Recipe>, reviews: List<Review>): List<Pair<Recipe, Review>> =
    recipes.flatMap { r ->
        reviews.filter { comparisons++; it.recipeId == r.id }.map { rv -> r to rv }
    }

/** One map from id to recipe, and then one lookup for each review. */
fun matchFast(recipes: List<Recipe>, reviews: List<Review>): List<Pair<Recipe, Review>> {
    val byId = recipes.associateBy { it.id }
    return reviews.mapNotNull { rv -> byId[rv.recipeId]?.let { r -> r to rv } }
}

/** The same, and the reviews with no recipe go into a second list. */
fun matchAndReport(recipes: List<Recipe>, reviews: List<Review>): Pair<List<Pair<Recipe, Review>>, List<Review>> {
    val byId = recipes.associateBy { it.id }
    val (known, orphans) = reviews.partition { it.recipeId in byId }
    return known.map { rv -> byId.getValue(rv.recipeId) to rv } to orphans
}

fun main() {
    val recipes = List(10_000) { Recipe(it, "recipe $it") }
    val reviews = List(2_000) { Review(recipeId = it * 6, stars = it % 5 + 1) }     // the last ones have no recipe
    repeat(3) {
        comparisons = 0
        var start = System.nanoTime()
        val slow = matchSlow(recipes, reviews)
        val slowMs = (System.nanoTime() - start) / 1e6
        start = System.nanoTime()
        val fast = matchFast(recipes, reviews)
        val fastMs = (System.nanoTime() - start) / 1e6
        println("slow: %d matches, %,d comparisons, %.1f ms. fast: %d matches, %.2f ms"
            .format(slow.size, comparisons, slowMs, fast.size, fastMs))
    }
    val (matched, orphans) = matchAndReport(recipes, reviews)
    println("matched: ${matched.size}, reviews with no recipe: ${orphans.size}")
}
