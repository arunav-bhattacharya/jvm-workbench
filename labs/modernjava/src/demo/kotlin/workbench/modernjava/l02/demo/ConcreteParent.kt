package workbench.modernjava.l02.demo

// A sealed class of Kotlin is always abstract, so there is no plain Extension.
sealed class Extension {
    class FixedDays(val days: Int) : Extension()
    object SameAgain : Extension()
}

// how many days a renewal adds to a loan
fun extraDays(e: Extension, loanDays: Int): String = when (e) {
    is Extension.FixedDays -> "${e.days} days"
    Extension.SameAgain -> "$loanDays days"                 // two branches are sufficient
}

/** The subtypes cover a sealed class of Kotlin. */
fun main() {
    println("FixedDays(7):     ${extraDays(Extension.FixedDays(7), 21)}")
    println("SameAgain:        ${extraDays(Extension.SameAgain, 21)}")
    // println("Extension():      ${extraDays(Extension(), 21)}")     // remove the slashes and compile
}
