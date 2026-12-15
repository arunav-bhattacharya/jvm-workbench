package workbench.memory.l01

import org.openjdk.jol.vm.VM
import workbench.memory.Jvm

private fun show(moment: String, o: Any) {
    println("%-24s 0x%016x".format(moment, VM.current().getLong(o, 0)))             // the first 8 bytes of the object
}

/** Prints the mark word of one object: new, after a call of identityHashCode, and inside a synchronized block. */
fun main(args: Array<String>) {
    if (args.isNotEmpty()) {                                     // flags given: run in a JVM that has them
        Jvm.run(args.toList(), "workbench.memory.l01.MarkWordDemoKt")
        return
    }
    System.setProperty("jol.skipHotspotSAAttach", "true")        // see LayoutDemo
    val box = Any()
    show("new", box)
    println("identityHashCode         0x%x".format(System.identityHashCode(box)))
    show("after the hash", box)
    synchronized(box) { show("inside synchronized", box) }
    show("after synchronized", box)
}
