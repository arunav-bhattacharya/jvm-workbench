package workbench.modernjava.l01.demo

// List<String> is a read-only view in Kotlin, not an immutable list: the caller can still hold a MutableList
data class Crate(val branch: String, val titles: List<String>)

// Kotlin cannot reassign a constructor parameter, so the copy goes in a factory
data class SafeCrate(val branch: String, val titles: List<String>) {
    companion object {
        fun of(branch: String, titles: List<String>) = SafeCrate(branch, java.util.List.copyOf(titles))
    }
}

/** A data class is only as fixed as its properties: a list that changes also changes its hashCode. */
fun main() {
    val titles = mutableListOf("Dune", "Emma")
    val crate = Crate("NORTH", titles)
    val sent = hashSetOf(crate)
    val before = crate.hashCode()
    println("bucket before:      ${bucket(crate)}, sent contains: ${crate in sent}")

    titles += "Ulysses"                                         // someone uses the list again

    println("crate now:          $crate")
    println("hashCode changed:   ${before != crate.hashCode()}")
    println("bucket after:       ${bucket(crate)}, sent contains: ${crate in sent}")
    println("size of the set:    ${sent.size}")

    val copy = crate.copy(branch = "SOUTH")                     // copy() copies the reference, not the list
    titles += "Persuasion"
    println("copy shares list:   $copy")

    val titles2 = mutableListOf("Dune", "Emma")
    val safe = SafeCrate.of("SOUTH", titles2)
    titles2 += "Ulysses"
    println("safe crate:         $safe")
}

// the bucket that a HashSet with 16 buckets uses (the same calculation as java.util.HashMap)
private fun bucket(o: Any): Int {
    val h = o.hashCode()
    return (h xor (h ushr 16)) and 15
}
