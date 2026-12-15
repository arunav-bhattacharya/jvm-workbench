package workbench.patterns.l09

// A handler that calls next two times: each step after it runs two times too.

private var teapots = 0
private var calls = 0

private val retry = Handler { c, next ->
    val r = next(c)
    if (r.says == "line busy") next(c) else r                        // next is the full rest of the chain
}
private val sendTeapot = Handler { c, next ->
    teapots++                                                        // a new teapot goes into the post
    next(c)
}

private fun run(name: String, handlers: List<Handler>) {
    teapots = 0
    calls = 0
    val headOffice = { _: Complaint -> Reply("head office", if (++calls == 1) "line busy" else "sorted") }   // busy for the first call
    val r = desk(handlers, headOffice)(Complaint("7781", "cracked teapot", 1_800, true))
    println("$name${r.from} says ${r.says}, teapots sent: $teapots")
}

fun main() {
    run("retry first: ", listOf(retry, sendTeapot))
    run("retry last:  ", listOf(sendTeapot, retry))
}
