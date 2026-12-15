package workbench.patterns.l01

// When does each form build its one object? The demo calls a different function first.
private var objectsBuilt = 0

// A value in the companion: built when the class is initialized, as a static field in Java
private class EagerList private constructor() {
    init { objectsBuilt++ }
    companion object {
        val instance = EagerList()
        fun currency() = "EUR"
    }
}

// The holder idiom: built when Holder is initialized, and only getInstance() uses Holder
private class HeldList private constructor() {
    init { objectsBuilt++ }
    companion object {
        private object Holder { val INSTANCE = HeldList() }
        fun getInstance(): HeldList = Holder.INSTANCE
        fun currency() = "EUR"
    }
}

// An object declaration: a class and its one instance. Built at the first use of the object
private object OrderNumbers {
    private var last = 0L
    init { objectsBuilt++ }
    @Synchronized fun next() = ++last
    fun prefix() = "o-"
}

private fun say(call: String, use: () -> Any) {
    val before = objectsBuilt
    use()
    println(call + if (objectsBuilt > before) "builds the object" else "builds nothing")
}

fun main() {
    say("companion val, currency()    ") { EagerList.currency() }
    say("companion val, instance      ") { EagerList.instance }
    say("holder, currency()           ") { HeldList.currency() }
    say("holder, getInstance()        ") { HeldList.getInstance() }
    say("holder, getInstance() again  ") { HeldList.getInstance() }
    say("object, prefix()             ") { OrderNumbers.prefix() }
    println("order numbers: ${OrderNumbers.next()}, ${OrderNumbers.next()}")
}
