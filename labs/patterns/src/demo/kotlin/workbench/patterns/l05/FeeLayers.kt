package workbench.patterns.l05

// Four rules for the price of a delivery. Each rule is one object around the rule before it.

fun interface Fee { fun cents(km: Int, grams: Int): Long }

// the center: it has no fee in it
class PerKm(private val perKm: Long) : Fee {
    override fun cents(km: Int, grams: Int) = step(km * perKm)
}

// three decorators: each one is a Fee, has a Fee, asks it first, and then adds one rule
class Start(private val inner: Fee, private val start: Long) : Fee {
    override fun cents(km: Int, grams: Int) = step(inner.cents(km, grams) + start)
}
class Heavy(private val inner: Fee, private val extra: Long) : Fee {
    override fun cents(km: Int, grams: Int) = step(inner.cents(km, grams) + if (grams > 5_000) extra else 0)
}
class Cap(private val inner: Fee, private val max: Long) : Fee {
    override fun cents(km: Int, grams: Int) = step(minOf(inner.cents(km, grams), max))
}

// the value after each rule, for the output
private val path = mutableListOf<Long>()
private fun step(cents: Long): Long = cents.also { path += it }

private fun show(name: String, fee: Fee, km: Int, grams: Int) {
    path.clear()
    fee.cents(km, grams)
    println("$name, ${grams / 1_000} kg, $km km: $path")
}

fun main() {
    val capOutside = Cap(Heavy(Start(PerKm(50), 200), 300), 800)
    val capInside = Heavy(Cap(Start(PerKm(50), 200), 800), 300)
    show("cap outside", capOutside, 4, 2_000)
    show("cap outside", capOutside, 4, 12_000)
    show("cap outside", capOutside, 20, 12_000)
    show("cap inside", capInside, 20, 12_000)
}
