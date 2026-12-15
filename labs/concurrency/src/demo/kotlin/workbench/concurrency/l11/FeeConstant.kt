package workbench.concurrency.l11

// A delivery fee of 300 cents in a val. Three orders of 1,000 cents each add the fee.
// MutableMoney.add changes the object. Money.add returns a new object.
private class MutableMoney(var cents: Long) {
    fun add(other: MutableMoney): MutableMoney {     // changes this object, and returns it
        cents += other.cents
        return this
    }
}

private data class Money(val cents: Long) {          // the field is final
    fun add(other: Money) = Money(cents + other.cents)   // a new object for each result
}

private val MUTABLE_FEE = MutableMoney(300)          // val: the reference cannot change
private val FEE = Money(300)

fun main() {
    for (order in 1..3) {
        val total = MUTABLE_FEE.add(MutableMoney(1_000)).cents
        println("mutable class, order %d: total %,d   fee now %,d".format(order, total, MUTABLE_FEE.cents))
    }
    for (order in 1..3) {
        val total = FEE.add(Money(1_000)).cents
        println("data class,    order %d: total %,d   fee now %,d".format(order, total, FEE.cents))
    }
}
