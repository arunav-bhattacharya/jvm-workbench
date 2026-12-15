package workbench.generics.l07.demo

// The fruit of the shop, for the demos of this lesson. The Java twins use these Kotlin types too.
interface Fruit { val name: String; val grams: Int }
data class Apple(override val name: String, override val grams: Int) : Fruit {
    override fun toString() = name                 // prints "Gala", not "Apple(name=Gala, grams=180)"
}
data class Lemon(override val name: String, override val grams: Int) : Fruit {
    override fun toString() = name
}

/** out T, with the bound Fruit: values only come out. */
interface Dispenser<out T : Fruit> { fun next(): T }

/** in T: values only go in. */
interface Bin<in T> { fun drop(item: T) }

/** Invariant T: values come out and go in. */
class Box<T>(var item: T)

fun peek(dispenser: Dispenser<*>): Fruit = dispenser.next()   // the bound stays
fun peek(box: Box<*>): Any? = box.item

fun main() {
    val apples: Dispenser<Apple> = object : Dispenser<Apple> { override fun next() = Apple("Gala", 180) }
    val compost: Bin<Fruit> = object : Bin<Fruit> { override fun drop(item: Fruit) = println("compost: $item") }
    val box: Box<Int> = Box(180)

    println("peek(dispenser) = ${peek(apples)}, peek(box) = ${peek(box)}")

    compost.drop(Lemon("Eureka", 95))           // through the full type
    val someBin: Bin<*> = compost               // through the star: nothing goes in
    val someBox: Box<*> = box
    println("same bin: ${someBin === compost}, someBox.item = ${someBox.item}")

    // Remove the slashes of one line at a time, predict the error, and run.
    // someBin.drop(Apple("Fuji", 150))         // wrong line 1
    // someBox.item = 150                       // wrong line 2
    // val a: Apple = peek(apples)              // wrong line 3
}
