package workbench.functional.l04.demo

/** Prints the order of the work in a chain on a list, and shows where `any` stops. */
fun main() {
    val ids = sampleDay
        .filter { println("  filter ${it.id}"); it.status == Status.GOLDEN }
        .map { println("  map ${it.id}"); it.id }
    println("result: $ids")

    var looks = 0
    val anyBig = sampleDay.any { looks++; it.grams > 75 }
    println("any: $anyBig after $looks cookies")
}
