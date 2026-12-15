package workbench.functional.l08.demo

import java.math.BigDecimal
import java.math.RoundingMode

data class PriceTag(val item: String, val amount: BigDecimal)

/** Reads a price with two digits after the point. A third digit is an error, and not a silent rounding. */
fun readPrice(item: String, text: String): PriceTag =
    PriceTag(item, BigDecimal(text).setScale(2, RoundingMode.UNNECESSARY))

fun main() {
    val lastWeek = PriceTag("butter", BigDecimal("2.50"))
    val today = PriceTag("butter", BigDecimal("2.5"))
    println("same price?        ${lastWeek == today}")
    println("compareTo:         ${lastWeek.amount.compareTo(today.amount)}")
    println("in a set:          ${setOf(lastWeek, today).size} prices")
    println("with readPrice:    ${readPrice("butter", "2.50") == readPrice("butter", "2.5")}")
    println("  in a set:        ${setOf(readPrice("butter", "2.50"), readPrice("butter", "2.5")).size} price")
    try {
        readPrice("butter", "2.505")
    } catch (e: ArithmeticException) {
        println("readPrice(2.505):  ArithmeticException: ${e.message}")
    }
    val discount = BigDecimal("125.50") * BigDecimal("0.029")
    println("125.50 * 0.029 =   $discount, and in cents ${discount.setScale(2, RoundingMode.HALF_EVEN)}")
}
