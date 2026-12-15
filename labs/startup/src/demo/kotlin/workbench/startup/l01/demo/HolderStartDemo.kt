package workbench.startup.l01.demo

import java.net.http.HttpClient

/**
 * The parcel service with one more object: an HTTP client for the calls to the depot. No start needs it.
 * In the first version it is a property of the companion. In the second version it waits in a nested object.
 */
class EagerService {
    companion object {
        private val depot: HttpClient = HttpClient.newHttpClient()   // runs at each start

        @JvmStatic
        fun main(args: Array<String>) {
            serve(args[1].toInt())
            sayStarted()
        }
        fun depot() = depot
    }
}

class HolderService {
    private object Holder {
        val depot: HttpClient = HttpClient.newHttpClient()           // runs at the first call of depot()
    }

    companion object {
        @JvmStatic
        fun main(args: Array<String>) {
            serve(args[1].toInt())
            sayStarted()
        }
        fun depot() = Holder.depot
    }
}

fun main() {
    val eager = EagerService::class.java.name
    val holder = HolderService::class.java.name
    warmUpClient()
    start(eager)                                                     // not counted: the files come into memory
    val pairs = List(STARTS) { start(eager) to start(holder) }
    println("JDK ${Runtime.version()}, $STARTS starts each, in ms: lowest, middle, highest")
    printStarts("the client is a property of the companion", pairs.map { it.first })
    printStarts("the client is in a nested object", pairs.map { it.second })
    val logLoads = listOf("-Xlog:class+load")
    println("classes loaded: %,d with the companion, %,d with the nested object".format(start(eager, logLoads).classes, start(holder, logLoads).classes))
}
