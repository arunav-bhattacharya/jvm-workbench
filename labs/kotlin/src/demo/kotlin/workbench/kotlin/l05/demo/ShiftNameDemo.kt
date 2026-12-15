package workbench.kotlin.l05.demo

import kotlin.concurrent.thread

/** The old way: a value for each thread. A thread that did not set it reads null. */
object CurrentShift {
    val name = ThreadLocal<String?>()
}

fun oldNote(line: String) = println("[${CurrentShift.name.get()}] $line")

/** The new way: the signature says that the function needs a shift. */
context(shift: Shift)
fun shiftNote(line: String) = println("[${shift.name}] $line")

context(shift: Shift)
fun printJob(jobId: String) = shiftNote("printing $jobId")

fun main() {
    CurrentShift.name.set("early")
    oldNote("printing job-7")
    thread { oldNote("printing job-8") }.join()           // a new thread: nobody set the name there

    context(Shift("early")) {
        printJob("job-7")
        thread { printJob("job-8") }.join()               // the shift goes with the call, and not with the thread
    }
}
