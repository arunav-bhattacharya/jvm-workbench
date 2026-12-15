package workbench.generics.l11.demo

/** The three designs together: a delivery note becomes a fruit for the bells, or a problem in the attributes. */
val LAST_PROBLEM = key<String>("last problem")

fun readNote(note: Map<String, Any>): Either<String, Fruit> {
    val name = note["name"] as? String ?: return Either.Left("no name")
    val grams = note["grams"] as? Int ?: return Either.Left("no weight for $name")
    return when (val kind = note["kind"]) {
        "apple" -> Either.Right(Apple(name, grams))
        "lemon" -> Either.Right(Lemon(name, grams))
        else -> Either.Left("no bell for $kind")
    }
}

fun receive(note: Map<String, Any>, bells: Bells, today: Attributes) {
    when (val result = readNote(note)) {
        is Either.Right -> bells.ring(result.value)
        is Either.Left -> today[LAST_PROBLEM] = result.value
    }
}

fun main() {
    val bells = Bells()
    val today = Attributes()
    bells.listen(Apple::class) { println("sign for ${it.name}") }
    bells.listen(Fruit::class) { println("stock: ${it.grams} g more") }

    receive(mapOf("kind" to "apple", "name" to "Gala", "grams" to 180), bells, today)
    receive(mapOf("kind" to "apple", "name" to "Fuji"), bells, today)
    println("last problem: ${today[LAST_PROBLEM]}")
}
