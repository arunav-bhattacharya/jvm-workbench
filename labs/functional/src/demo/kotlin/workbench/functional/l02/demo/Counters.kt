package workbench.functional.l02.demo

/** A closure: the lambda keeps `count` after makeCounter has returned. */
fun makeCounter(): () -> Int {
    var count = 0
    return { ++count }
}

/** A closure over two values that do not change. */
fun scaleFor(guests: Int, serves: Int): (Int) -> Int = { grams -> grams * guests / serves }

fun main() {
    val a = makeCounter()
    val b = makeCounter()
    println("a: ${a()}, ${a()}, ${a()}")
    println("b: ${b()}")

    // Two names for one closure. They share its count.
    val friend = a
    println("friend: ${friend()}, a: ${a()}")

    val forSix = scaleFor(guests = 6, serves = 4)
    println("forSix(200) = ${forSix(200)}, forSix(250) = ${forSix(250)}")

    // The place of the count: the field of the lambda object of `a`.
    val field = a.javaClass.declaredFields.single()
    println("the lambda has one field, of type ${field.type.name}")
}
