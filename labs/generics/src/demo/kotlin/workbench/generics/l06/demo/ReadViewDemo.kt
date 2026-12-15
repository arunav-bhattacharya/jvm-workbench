package workbench.generics.l06.demo

/** Weighs a mutable crate of some fruit. It only takes fruit out, so it asks for an out-projection. */
fun totalGrams(crate: MutableList<out Fruit>): Int {
    var sum = 0
    for (f in crate) sum += f.grams              // a read gives a Fruit
    // crate.add(Apple("Gala", 180))             // wrong line 1
    // val first: Apple = crate[0]               // wrong line 2
    return sum
}

fun main() {
    val apples: MutableList<Apple> = mutableListOf(Apple("Gala", 180), Apple("Fuji", 150))
    val lemons: MutableList<Lemon> = mutableListOf(Lemon("Eureka", 120))
    println("apples: ${totalGrams(apples)} g, lemons: ${totalGrams(lemons)} g")

    val view: MutableList<out Fruit> = apples   // the same projection on a variable
    view.removeAt(0)                            // removeAt takes an Int, and no T
    println("after removeAt through the view: $apples")
    view.clear()                                // clear takes nothing
    println("after clear through the view: $apples")

    // Wrong line 3. Remove the slashes, predict the error, and run.
    // val strict: MutableList<Fruit> = apples
}

/** A read-only List needs no projection. */
fun totalGramsOfList(crate: List<Fruit>): Int = crate.sumOf { it.grams }
// fun totalGramsRedundant(crate: List<out Fruit>): Int = crate.sumOf { it.grams }    // line 4: a warning
