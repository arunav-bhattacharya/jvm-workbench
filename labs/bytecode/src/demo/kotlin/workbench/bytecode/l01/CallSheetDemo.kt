package workbench.bytecode.l01

/** A call sheet that is built one line too early. No line throws, and one answer is wrong. */
class KCallSheet private constructor() {
    val fallbackMinutes = DEFAULT_MINUTES                        // still 0 here

    fun minutesBefore(role: String): Int = MINUTES_BY_ROLE[role] ?: fallbackMinutes

    companion object {
        val MINUTES_BY_ROLE = mapOf("LEAD" to 90, "CHORUS" to 45)
        val INSTANCE = KCallSheet()                              // runs here
        val DEFAULT_MINUTES = System.getProperty("calls.default.minutes", "60").toInt()
    }
}

fun main() {
    println("CHORUS: ${KCallSheet.INSTANCE.minutesBefore("CHORUS")}")
    println("VIOLIN: ${KCallSheet.INSTANCE.minutesBefore("VIOLIN")}")
    println("DEFAULT_MINUTES now: ${KCallSheet.DEFAULT_MINUTES}")
}
