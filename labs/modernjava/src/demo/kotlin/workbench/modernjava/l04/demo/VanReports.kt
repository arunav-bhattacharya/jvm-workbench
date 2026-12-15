package workbench.modernjava.l04.demo

import java.time.LocalDate

// DELIVERED has a date, DELAYED has a reason, and DAMAGED has a number of books. Only this comment says so.
data class RawReport(val type: String?, val crateId: String?, val arrived: LocalDate?, val reason: String?, val books: Int?)

sealed interface VanReport {
    data class Delivered(val crateId: String, val arrived: LocalDate) : VanReport
    data class Delayed(val crateId: String, val reason: String) : VanReport
    data class Damaged(val crateId: String, val books: Int) : VanReport {
        init { require(books >= 1) { "damaged books: $books" } }
    }
}

sealed interface ReadResult {
    data class Good(val report: VanReport) : ReadResult
    data class Bad(val problem: String) : ReadResult
}

fun <T : Any> need(value: T?, name: String): T = requireNotNull(value) { "missing: $name" }

fun read(raw: RawReport): ReadResult = try {
    val crate = need(raw.crateId, "crateId")
    when (raw.type) {
        "DELIVERED" -> ReadResult.Good(VanReport.Delivered(crate, need(raw.arrived, "arrived")))
        "DELAYED" -> ReadResult.Good(VanReport.Delayed(crate, need(raw.reason, "reason")))
        "DAMAGED" -> ReadResult.Good(VanReport.Damaged(crate, need(raw.books, "books")))
        else -> ReadResult.Bad("unknown type: ${raw.type}")
    }
} catch (e: IllegalArgumentException) {
    ReadResult.Bad(e.message ?: "wrong value")
}

fun nextJob(report: VanReport): String = when (report) {
    is VanReport.Delivered -> "unpack ${report.crateId}, arrived ${report.arrived}"
    is VanReport.Delayed -> "tell the branch about ${report.crateId}: ${report.reason}"
    is VanReport.Damaged -> "order ${report.books} books for ${report.crateId}"
}

/** The worked example: reports from a delivery van, from text fields to a model with three classes. */
fun main() {
    val inbox = listOf(
        RawReport("DELIVERED", "C-7", LocalDate.of(2026, 9, 14), null, null),
        RawReport("DELAYED", "C-8", null, "snow", null),
        RawReport("DAMAGED", "C-9", null, null, 3),
        RawReport("DELIVERED", "C-10", null, null, null),
        RawReport("DAMAGED", "C-11", null, null, 0),
    )
    for (raw in inbox) {
        println(
            when (val result = read(raw)) {
                is ReadResult.Good -> nextJob(result.report)
                is ReadResult.Bad -> "REJECTED: ${result.problem}"
            },
        )
    }
}
