package workbench.modernjava.l04.demo

// the reply as it came: each field can be null
data class RawHold(val status: String?, val pickupCode: String?, val holdShelf: Int?, val waitDays: Int?)

// the model: each class refuses wrong values
sealed interface Hold {
    data class Ready(val pickupCode: String, val shelf: Int) : Hold {
        init { require(shelf >= 1) { "hold shelves start at 1: $shelf" } }
    }
    data class Waitlisted(val days: Int) : Hold {
        init { require(days >= 1) { "a wait is 1 day or more: $days" } }
    }
}

// the result of the reading
sealed interface ParsedHold {
    data class Ok(val hold: Hold) : ParsedHold
    data class Rejected(val problem: String) : ParsedHold
}

fun parseHold(raw: RawHold): ParsedHold = try {
    when (raw.status) {
        "READY" ->
            if (raw.pickupCode == null || raw.holdShelf == null) ParsedHold.Rejected("ready with no code or no shelf")
            else ParsedHold.Ok(Hold.Ready(raw.pickupCode, raw.holdShelf))
        "WAITLISTED" ->
            if (raw.waitDays == null) ParsedHold.Rejected("waiting list with no days")
            else ParsedHold.Ok(Hold.Waitlisted(raw.waitDays))
        else -> ParsedHold.Rejected("unknown status: '${raw.status}'")
    }
} catch (e: IllegalArgumentException) {
    ParsedHold.Rejected(e.message ?: "wrong value")     // a constructor refused a value
}

/** One function reads the reply from outside. It gives a value of the model, or a reason why not. */
fun main() {
    val replies = listOf(
        RawHold("READY", "K7P2QX", 12, null),
        RawHold("READY", null, 12, null),
        RawHold("READY ", "K7P2QX", 12, null),   // a space at the end
        RawHold("WAITLISTED", null, null, 0),
        RawHold(null, null, null, null),
    )
    for (r in replies) {
        println(parseHold(r))
    }
}
