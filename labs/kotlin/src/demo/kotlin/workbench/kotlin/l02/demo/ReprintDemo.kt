package workbench.kotlin.l02.demo

@JvmInline
value class CustomerId(val value: String) {
    init { require(value.startsWith("c-")) { "not a customer id: $value" } }
}

@JvmInline
value class PrintJobId(val value: String) {
    init { require(value.startsWith("job-")) { "not a job id: $value" } }
}

/** Two strings: a caller can swap them. */
fun reprintLoose(customer: String, job: String): String = "print $job again for $customer"

/** One type for each idea. */
fun reprint(customer: CustomerId, job: PrintJobId): String = "print ${job.value} again for ${customer.value}"

/** The door for Java: it takes plain strings and makes the value classes here, so the two checks run. */
fun reprintForJava(customer: String, job: String): String = reprint(CustomerId(customer), PrintJobId(job))

fun main() {
    println(reprintLoose("job-42", "c-17"))                  // swapped, and it compiles
    println(reprint(CustomerId("c-17"), PrintJobId("job-42")))

    // Wrong move. Remove the two slashes, write the message that you expect, then run.
    // println(reprint(PrintJobId("job-42"), CustomerId("c-17")))
}
