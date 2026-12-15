package workbench.generics.l06.demo

/** The first draft: two plain types. */
fun unpackPlain(delivery: MutableList<Apple>, floor: MutableList<Apple>): Int {
    var grams = 0
    for (a in delivery) {
        floor.add(a)
        grams += a.grams
    }
    delivery.clear()
    return grams
}

/** `delivery` gives apples, and `floor` takes them. */
fun unpack(delivery: MutableList<out Apple>, floor: MutableList<in Apple>): Int {
    var grams = 0
    for (a in delivery) {     // take out: a is an Apple
        floor.add(a)          // put in: the floor takes an Apple
        grams += a.grams
    }
    delivery.clear()          // clear takes no T, so the view allows it
    return grams
}

fun main() {
    val delivery = mutableListOf(Apple("Gala", 180), Apple("Fuji", 150))
    val floor = mutableListOf<Fruit>(Lemon("Eureka", 120))

    // Wrong line. Remove the slashes, predict the error, and run.
    // unpackPlain(delivery, floor)

    println("unpacked ${unpack(delivery, floor)} g")
    println("floor = $floor, delivery = $delivery")
}
