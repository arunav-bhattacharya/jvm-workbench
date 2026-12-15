package workbench.startup.l03.demo.worldkt

/** A small program for ClosedWorldDemo. It calls one class in its code, and one class by a name from outside. */
fun main(args: Array<String>) {
    println(TrackRequest().answer("PX-1042"))                             // the code names the class
    val event = Class.forName(args[0]).getConstructor().newInstance()     // the argument names the class
    println(event)
}

class TrackRequest {
    fun answer(parcelId: String) = "$parcelId is OUT FOR DELIVERY"
}

/** An event of a depot. No code names this class: its name comes in a message. */
class ParcelScanned {
    override fun toString() = "a parcel was scanned"
}

/** Nobody uses this class. */
class YearReport
