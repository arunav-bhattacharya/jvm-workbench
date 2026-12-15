package workbench.functional.l04.demo

// Cookie, Status and sampleDay are in SampleDay.kt, next to this file.
fun main() {
    val byFlavor = sampleDay.groupBy({ it.flavor }, { it.id })
    println("groupBy:      $byFlavor")
    println("map class:    ${byFlavor.javaClass.name}")

    // One value for each key. Two cookies are oat, and two are chocolate.
    println("associateBy:  ${sampleDay.associateBy({ it.flavor }, { it.id })}")

    // The keys that come more than one time.
    println("repeated:     ${sampleDay.groupingBy { it.flavor }.eachCount().filterValues { it > 1 }.keys}")

    // One number for each key, with no list for a group.
    println("eachCount:    ${sampleDay.groupingBy { it.flavor }.eachCount()}")
    println("grams:        ${sampleDay.groupingBy { it.flavor }.fold(0) { sum, c -> sum + c.grams }}")

    val (golden, rest) = sampleDay.partition { it.status == Status.GOLDEN }
    println("partition:    ${golden.map { it.id }} and ${rest.map { it.id }}")
}
