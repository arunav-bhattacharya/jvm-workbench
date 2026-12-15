package workbench.functional.l04.demo

/** The loop: a start value, and one step for each cookie. */
fun jarLoop(start: Int, cookies: List<Cookie>): Int {
    var jar = start
    for (c in cookies) {
        if (c.status == Status.GOLDEN) jar += c.grams - (c.nibbledGrams ?: 0)
    }
    return jar
}

/** The step alone: the result so far and one cookie go in, and the next result comes out. */
fun addCookie(jar: Int, c: Cookie): Int = when (c.status) {
    Status.GOLDEN -> jar + c.grams - (c.nibbledGrams ?: 0)
    Status.RAW, Status.BURNT -> jar
}

/** The same loop with `fold`: the start, and the step. */
fun jarGrams(start: Int, cookies: List<Cookie>): Int = cookies.fold(start) { jar, c -> addCookie(jar, c) }

fun main() {
    println("loop:        ${jarLoop(200, sampleDay)}")
    println("fold:        ${jarGrams(200, sampleDay)}")
    println("each step:   ${sampleDay.runningFold(200) { jar, c -> addCookie(jar, c) }}")
    println("no cookies:  ${jarGrams(200, emptyList())}")
    println("reduce:      ${sampleDay.map { it.grams }.reduce { a, b -> a + b }}")
}
