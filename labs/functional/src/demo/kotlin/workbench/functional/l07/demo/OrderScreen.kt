package workbench.functional.l07.demo

import arrow.core.Either
import arrow.core.NonEmptyList
import arrow.core.raise.either
import arrow.core.raise.ensure

sealed interface ShopError {
    data object OutOfStock : ShopError
    data class TooLate(val minutes: Int) : ShopError
}

/** Each failure that the screen can show: all the errors of the line, or the first error of the shop. */
sealed interface ScreenError {
    data class BadLine(val errors: NonEmptyList<FormError>) : ScreenError
    data class NoOrder(val error: ShopError) : ScreenError
}

/** The shop has 1,000 g, and a basket of more than 600 g needs the late van. */
fun basketFor(line: Amount): Either<ShopError, Int> = either {
    ensure(line.amount <= 1_000) { ShopError.OutOfStock }
    line.amount
}
fun minutesFor(basketGrams: Int): Int = if (basketGrams > 600) 150 else 45

/** First check the line and collect each error. Then stop at the first error of the shop. */
fun orderIt(amount: Int, unit: String): Either<ScreenError, String> = either {
    val line = accumulate(amount, unit).mapLeft { ScreenError.BadLine(it) }.bind()
    val basket = basketFor(line).mapLeft { ScreenError.NoOrder(it) }.bind()
    val minutes = minutesFor(basket)
    ensure(minutes < 120) { ScreenError.NoOrder(ShopError.TooLate(minutes)) }
    "${line.amount} ${line.unit} in $minutes minutes"
}

/** The one place that makes text from an error. A new error stops the compile here. */
fun message(error: ScreenError): String = when (error) {
    is ScreenError.BadLine -> "Correct ${error.errors.size} thing(s) in this line"
    is ScreenError.NoOrder -> when (val e = error.error) {
        ShopError.OutOfStock -> "The shop does not have it"
        is ShopError.TooLate -> "It comes in ${e.minutes} minutes, after your guests"
    }
}

fun main() {
    for ((amount, unit) in listOf(250 to "g", -5 to "oz", 250 to "oz", 5_000 to "g", 800 to "g")) {
        println("$amount $unit: ${orderIt(amount, unit).fold({ message(it) }, { it })}")
    }
}
