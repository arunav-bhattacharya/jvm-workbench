package workbench.generics.l11.demo

/** A result with one of two values. The two parameters are out. Left and Right put Nothing on the empty side. */
sealed interface Either<out L, out R> {
    data class Left<out L>(val value: L) : Either<L, Nothing>
    data class Right<out R>(val value: R) : Either<Nothing, R>
}

/** Changes the problem. A Right<R> is an Either<Nothing, R>, so it is also an Either<L2, R>: return it as it is. */
fun <L, R, L2> Either<L, R>.mapLeft(f: (L) -> L2): Either<L2, R> = when (this) {
    is Either.Left -> Either.Left(f(value))
    is Either.Right -> this
}

fun <L, R, T> Either<L, R>.fold(onLeft: (L) -> T, onRight: (R) -> T): T = when (this) {
    is Either.Left -> onLeft(value)
    is Either.Right -> onRight(value)
}

fun parseGrams(text: String): Either<String, Long> =
    text.toLongOrNull()?.let { Either.Right(it) } ?: Either.Left("not a number: $text")

fun main() {
    val ok = parseGrams("180")
    val bad = parseGrams("a handful")
    println(ok.fold({ "error: $it" }, { "grams: $it" }))
    println(bad.mapLeft { it.uppercase() })
    println("mapLeft of a Right, the same object? ${ok.mapLeft { it.length } === ok}")

    val wider: Either<Any, Number> = ok          // a String is an Any, and a Long is a Number
    println("wider = $wider")

    // Wrong line. Remove the slashes, predict the error, and run.
    // val text = when (bad) { is Either.Left -> bad.value }

    // To try: remove the two `out` words from `sealed interface Either` (keep them on Left and Right), and run.
}
