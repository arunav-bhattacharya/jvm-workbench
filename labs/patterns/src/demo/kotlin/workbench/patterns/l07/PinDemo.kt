package workbench.patterns.l07

// Pin the old price code with a grid of parcels, and then compare two new versions with it.

private data class PinJob(val way: String, val grams: Int, val district: String)

// the old code: one if/else chain, and one more special case each year
private fun old(j: PinJob): Long {
    if (j.way == "bike") {
        var price = 200L + j.grams * 30 / 1_000
        if (j.district != "Old Town") price += j.grams * 10 / 1_000      // the hills
        return price
    } else if (j.way == "van") {
        return 450
    } else {
        return 0                                                         // the customer comes to the shop
    }
}

// new version 1: one rate for the kilogram, so one division
private fun oneDivision(j: PinJob): Long = when (j.way) {
    "bike" -> 200L + j.grams * (if (j.district == "Old Town") 30 else 40) / 1_000
    "van" -> 450
    else -> 0
}

// new version 2: two divisions, the same as the old code
private fun twoDivisions(j: PinJob): Long = when (j.way) {
    "bike" -> 200L + j.grams * 30 / 1_000 + if (j.district == "Old Town") 0 else j.grams * 10 / 1_000
    "van" -> 450
    else -> 0
}

private fun pin(name: String, candidate: (PinJob) -> Long) {
    var parcels = 0
    var different = 0
    for (way in listOf("bike", "van", "pickup")) {
        for (grams in listOf(0, 1, 999, 2_500, 5_000)) {
            for (district in listOf("Old Town", "Hilltop")) {
                val j = PinJob(way, grams, district)
                parcels++
                if (candidate(j) != old(j)) {
                    different++
                    println("  $way, $grams g, $district: old ${old(j)}, new ${candidate(j)}")
                }
            }
        }
    }
    println("$name: $parcels parcels, $different different")
}

fun main() {
    pin("one division", ::oneDivision)
    pin("two divisions", ::twoDivisions)
}
