package workbench.bytecode.l04

import java.lang.reflect.InvocationHandler
import java.lang.reflect.Modifier
import java.lang.reflect.Proxy

interface KDesk { fun name(): String }
interface KStand { fun name(): String }                   // the same method as in KDesk
internal interface KInside { fun name(): String }         // internal is public in the class file
private interface KBackStage { fun name(): String }       // private at the top level is not public in the class file
class KActor { fun name() = "actor" }

private val H = InvocationHandler { _, m, _ -> m.declaringClass.simpleName }

private fun make(loader: ClassLoader?, vararg types: Class<*>): Any = Proxy.newProxyInstance(loader, types, H)

private fun place(name: String, proxy: Any) {
    val c = proxy.javaClass
    println("$name: ${Modifier.toString(c.modifiers)} ${c.name}, module ${c.module.name}")
}

private fun refuse(name: String, work: () -> Any) =
    println("$name: " + runCatching(work).getOrElse { "${it.javaClass.simpleName}: ${it.message}" })

/** Where does the class of a proxy go, and what does Proxy refuse? */
fun main() {
    val app = KDesk::class.java.classLoader
    place("public interface", make(app, KDesk::class.java))
    place("internal", make(app, KInside::class.java))
    place("private", make(app, KBackStage::class.java))
    place("Runnable, bootstrap loader", make(null, Runnable::class.java))

    val both = make(app, KDesk::class.java, KStand::class.java)
    println("one method in two interfaces: (both as KStand).name() gives the Method of ${(both as KStand).name()}")

    refuse("a class") { make(app, KActor::class.java) }
    refuse("an interface two times") { make(app, KDesk::class.java, KDesk::class.java) }
    refuse("the wrong loader") { make(null, KDesk::class.java) }
    refuse("the constructor") { both.javaClass.getConstructor(InvocationHandler::class.java).newInstance(H).javaClass.name }
}
