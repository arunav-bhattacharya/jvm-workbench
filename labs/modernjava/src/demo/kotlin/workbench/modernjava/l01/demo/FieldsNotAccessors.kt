package workbench.modernjava.l01.demo

// A constructor property of Kotlin cannot have its own getter.
// So the only place for the mask is toString, and that is the right place.
data class MaskedText(val phone: String) {
    override fun toString() = "MaskedText(phone=XXXX${phone.takeLast(4)})"
}

data class Rating(val stars: Double)
data class Pages(val numbers: IntArray)

/** A data class compares each property with equals, and toString is the place for a mask. */
fun main() {
    val b = MaskedText("01614960123")
    println("mask in toString(): phone gives ${b.phone}, a log gets $b")
    println("  a copy from the property equals the first one: ${MaskedText(b.phone) == b}")

    println("NaN:         data class ${Rating(Double.NaN) == Rating(Double.NaN)}, Double ${Double.NaN == Double.NaN}")
    println("0.0 / -0.0:  data class ${Rating(0.0) == Rating(-0.0)}, Double ${0.0 == -0.0}")
    println("IntArray {7}: data class ${Pages(intArrayOf(7)) == Pages(intArrayOf(7))}")
}
