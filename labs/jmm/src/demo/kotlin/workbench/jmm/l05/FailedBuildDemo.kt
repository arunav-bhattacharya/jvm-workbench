package workbench.jmm.l05

private var printerOn = false   // only the main thread uses this variable

private class Printer {
    init {
        check(printerOn) { "the printer is off" }
    }
}

private class LazyTill {
    val printer: Printer by lazy { Printer() }   // if the lambda throws, the next access runs it again
}

private object PrinterHolder {
    val PRINTER = Printer()                      // if this line throws, the class PrinterHolder is broken for good
}

/**
 * A till connects to its receipt printer at the first use. The printer is off at call 1 and on at call 2.
 * One till uses `by lazy`. The other till keeps the printer in an object, the holder of Kotlin.
 */
fun main() {
    val till = LazyTill()
    println("by lazy, call 1: " + attempt { till.printer })
    println("object,  call 1: " + attempt { PrinterHolder.PRINTER })
    printerOn = true
    println("-- the printer is on now --")
    println("by lazy, call 2: " + attempt { till.printer })
    println("object,  call 2: " + attempt { PrinterHolder.PRINTER })
}

private fun attempt(call: () -> Printer): String =
    try {
        call()
        "got a printer"
    } catch (t: Throwable) {
        t.toString()
    }
