package workbench.modernjava.l02.demo

interface OpenEvent                                                  // any class can implement it
data class OldCheckedOut(val memberId: String, val isbn: String) : OpenEvent
data class OldCheckedIn(val isbn: String) : OpenEvent
data class OldRenewed(val memberId: String, val isbn: String, val extraDays: Int) : OpenEvent   // came later

fun handleOld(e: OpenEvent): String =
    if (e is OldCheckedOut) "lend ${e.isbn} to ${e.memberId}"
    else if (e is OldCheckedIn) "take back ${e.isbn}"
    else throw IllegalArgumentException("unknown event $e")                                     // a renewal comes here

/**
 * Each event that the self-service machine sends. It is sealed because a handler must handle each one.
 * New events will come. Then your when does not compile: handle the new case.
 */
sealed interface MachineEvent {
    data class CheckedOut(val memberId: String, val isbn: String) : MachineEvent
    data class CheckedIn(val isbn: String) : MachineEvent
    data class Renewed(val memberId: String, val isbn: String, val extraDays: Int) : MachineEvent
}

fun handle(e: MachineEvent): String = when (e) {                     // no else
    is MachineEvent.CheckedOut -> "lend ${e.isbn} to ${e.memberId}"
    is MachineEvent.CheckedIn -> "take back ${e.isbn}"
    is MachineEvent.Renewed -> "add ${e.extraDays} days for ${e.memberId}"
}

/** The worked example: the events of the self-service machine, with an open type and with a sealed type. */
fun main() {
    for (e in listOf(OldCheckedOut("M-1042", "0441013597"), OldCheckedIn("0441013597"), OldRenewed("M-1042", "0441013597", 14))) {
        try { println("open:   ${handleOld(e)}") } catch (x: IllegalArgumentException) { println("open:   ${x.message}") }
    }
    for (e in listOf(MachineEvent.CheckedOut("M-1042", "0441013597"), MachineEvent.CheckedIn("0441013597"), MachineEvent.Renewed("M-1042", "0441013597", 14))) {
        println("sealed: ${handle(e)}")
    }
}
