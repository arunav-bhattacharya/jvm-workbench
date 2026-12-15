package workbench.bytecode.l06

import java.lang.reflect.InvocationHandler
import java.lang.reflect.Proxy

fun interface KCueBoard { fun next(): String }

/**
 * Makes one proxy class and one lambda. Run it with java -Xlog:class+load to see which library of the JDK
 * writes the two class files: jdk.internal.org.objectweb.asm (ASM) or jdk.internal.classfile (the ClassFile API).
 */
fun main() {
    val handler = InvocationHandler { _, _, _ -> "LX-14" }
    val board = Proxy.newProxyInstance(KCueBoard::class.java.classLoader, arrayOf(KCueBoard::class.java), handler) as KCueBoard
    println("proxy:  ${board.next()} from ${board.javaClass.simpleName}")

    val lambda = KCueBoard { "LX-15" }
    println("lambda: ${lambda.next()}")
}
