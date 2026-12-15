package workbench.modernjava.l03.demo

sealed interface DeskItem {
    data class Book(val title: String, val newRelease: Boolean) : DeskItem
    data class Disc(val title: String) : DeskItem
    data class Magazine(val title: String) : DeskItem
}

sealed interface DeskEvent {
    data class Returned(val item: DeskItem, val daysLate: Int) : DeskEvent
    data class Borrowed(val memberId: String) : DeskEvent
}

fun oldShelveTo(event: DeskEvent): String {
    if (event is DeskEvent.Returned) {
        val item = event.item
        if (item is DeskItem.Book) {
            if (item.newRelease) return "reservations desk"
            return "book trolley"
        }
        if (item is DeskItem.Disc) return "disc shelf"
    }
    return "nowhere"
}

fun shelveTo(event: DeskEvent): String = when (event) {
    is DeskEvent.Returned -> when (val item = event.item) {
        is DeskItem.Book if item.newRelease -> "reservations desk"
        is DeskItem.Book -> "book trolley"
        is DeskItem.Disc -> "disc shelf"
        is DeskItem.Magazine -> "reading room"   // the rule that the chain forgot
    }
    is DeskEvent.Borrowed -> "nowhere"
}

/** Where does an item go when it comes back? An old chain, and the same rules as one when. */
fun main() {
    val events = listOf(
        DeskEvent.Returned(DeskItem.Book("Orbital", true), 0),
        DeskEvent.Returned(DeskItem.Book("Emma", false), 2),
        DeskEvent.Returned(DeskItem.Disc("Paddington"), 0),
        DeskEvent.Returned(DeskItem.Magazine("Garden Monthly"), 0),
        DeskEvent.Borrowed("M-1042"),
    )
    for (e in events) {
        println("%-18s %s".format(oldShelveTo(e), shelveTo(e)))
    }
}
