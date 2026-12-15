package workbench.patterns.l01

// Two tests and one price list. The first test changes a price. What does the second test get?

// A global singleton with a helper for tests
private object GlobalPrices {
    private val prices = mutableMapOf("BREAD" to 450L)
    fun priceOf(code: String) = prices.getValue(code)
    fun override(code: String, cents: Long) { prices[code] = cents }
}

private class GlobalPricer {
    fun totalCents(basket: Map<String, Int>): Long =            // product code -> how many
        basket.entries.sumOf { (code, count) -> GlobalPrices.priceOf(code) * count }   // hidden, global
}

private fun interface Prices { fun priceOf(code: String): Long }

private class OrderPricer(private val prices: Prices) {         // the constructor says what it needs
    fun totalCents(basket: Map<String, Int>): Long =
        basket.entries.sumOf { (code, count) -> prices.priceOf(code) * count }
}

private val twoLoaves = mapOf("BREAD" to 2)

private fun saleTest() {                                        // sets a sale price, and does not set it back
    GlobalPrices.override("BREAD", 1)
    println("  sale test, 1 cent a loaf: ${GlobalPricer().totalCents(twoLoaves)}")
}

private fun basketTest() =                                      // expects 900
    println("  basket test, expects 900: ${GlobalPricer().totalCents(twoLoaves)}")

fun main() {
    println("global list")
    basketTest()
    saleTest()
    println("global list, the basket test again")
    basketTest()

    println("list passed in")
    println("  sale test, 1 cent a loaf: ${OrderPricer { 1 }.totalCents(twoLoaves)}")
    println("  basket test, expects 900: ${OrderPricer { 450 }.totalCents(twoLoaves)}")
}
