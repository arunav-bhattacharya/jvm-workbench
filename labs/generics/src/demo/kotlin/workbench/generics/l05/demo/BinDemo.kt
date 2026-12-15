package workbench.generics.l05.demo

// The fruit of the shop, for each demo of this lesson. The Java twins use these Kotlin types too.
interface Fruit { val name: String; val grams: Int }
data class Apple(override val name: String, override val grams: Int) : Fruit {
    override fun toString() = name                 // prints "Gala", not "Apple(name=Gala, grams=180)"
}
data class Lemon(override val name: String, override val grams: Int) : Fruit {
    override fun toString() = name
}

/** A consumer: T only goes in. The word `in` says so to the compiler. */
interface Bin<in T> {
    fun drop(item: T)
}

/** The compost bin takes each fruit, and gives nothing back. */
class CompostBin : Bin<Fruit> {
    override fun drop(item: Fruit) = println("compost: $item, ${item.grams} g")
}

/** The job of the helper. It needs a bin for apples. */
fun throwOut(apples: List<Apple>, into: Bin<Apple>) {
    for (a in apples) into.drop(a)
}

/** The same interface with no `in`: an invariant type. */
interface PlainBin<T> {
    fun drop(item: T)
}

fun throwOutPlain(apples: List<Apple>, into: PlainBin<Apple>) {
    for (a in apples) into.drop(a)
}

fun main() {
    val bruised = listOf(Apple("Gala", 180), Apple("Fuji", 150))
    val compost: Bin<Fruit> = CompostBin()
    throwOut(bruised, compost)                   // a Bin<Fruit> goes where a Bin<Apple> is expected

    val appleBin: Bin<Apple> = compost           // a Bin<Fruit> is a Bin<Apple>
    appleBin.drop(Apple("Fuji", 140))
    compost.drop(Lemon("Eureka", 120))           // the same bin takes a lemon

    val plainCompost: PlainBin<Fruit> = object : PlainBin<Fruit> {
        override fun drop(item: Fruit) = println("plain bin: $item")
    }
    plainCompost.drop(Apple("Gala", 180))

    // Wrong line 1. Remove the slashes, predict the error, and run.
    // throwOutPlain(bruised, plainCompost)

    // Wrong line 2. Remove the slashes, predict the error, and run.
    // val back: Bin<Fruit> = appleBin
}
