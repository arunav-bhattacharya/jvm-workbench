package workbench.patterns.l10

// The worked example: goods with gift paper, and one function for each job. No visitor, and no accept.

private sealed interface ShopGoods
private data class Single(val name: String, val cents: Long) : ShopGoods
private data class FreshFood(val name: String, val cents: Long, val daysLeft: Int) : ShopGoods
private data class GoodsBox(val contents: List<ShopGoods>) : ShopGoods
private data class Gift(val inside: ShopGoods, val paper: String) : ShopGoods   // the new kind: gift paper around other goods

private fun price(g: ShopGoods): Long = when (g) {
    is Single -> g.cents
    is FreshFood if g.daysLeft == 0 -> g.cents / 2
    is FreshFood -> g.cents
    is GoodsBox -> g.contents.sumOf { price(it) }
    is Gift if g.inside is FreshFood -> price(g.inside)              // the paper for fresh food is free
    is Gift -> price(g.inside) + 150
}

private fun label(g: ShopGoods): String = when (g) {
    is Single -> g.name
    is FreshFood -> "${g.name} (${g.daysLeft} days left)"
    is GoodsBox -> "box of ${g.contents.size}"
    is Gift -> "${label(g.inside)} in ${g.paper} paper"
}

private fun count(g: ShopGoods): Int = when (g) {                    // a new job: one new function
    is Single, is FreshFood -> 1
    is GoodsBox -> g.contents.sumOf { count(it) }
    is Gift -> count(g.inside)
}

fun main() {
    val jam = Gift(Single("jam", 300), "red")
    val milk = Gift(FreshFood("milk", 120, 2), "blue")
    val box = GoodsBox(listOf(jam, milk))
    for (g in listOf(jam, milk, box)) println("${label(g)}: ${price(g)} cents, things: ${count(g)}")
}
