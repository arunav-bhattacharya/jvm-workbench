// JDK 24 or later, with kotlinc on that JDK. From labs/, after the demo StackDemo of the lesson on bytecode:
//   kotlinc bytecode/preview/ClassFileLimits.kt -jvm-target 21 -include-runtime -d bytecode/build/cflimits.jar && java -jar bytecode/build/cflimits.jar
// Two facts of the ClassFile API: a copy with no change is not the same bytes, and a damaged method is found late.

import java.lang.classfile.ClassFile
import java.lang.classfile.ClassTransform
import java.nio.file.Files
import java.nio.file.Path

fun main() {
    val cf = ClassFile.of()
    val bytes = Files.readAllBytes(Path.of("bytecode/build/classes/java/demo/workbench/bytecode/l02/StackDemo.class"))

    // 1. a transform that keeps every element
    val copy = cf.transformClass(cf.parse(bytes), ClassTransform.ACCEPT_ALL)
    println("copy: ${bytes.size} and ${copy.size} bytes, the same bytes: ${bytes.contentEquals(copy)}")

    // 2. i2l, lmul in seconds: replace lmul (0x69) with 0xd0, a number that is no instruction
    for (i in 1 until bytes.size) {
        if (bytes[i - 1] == 0x85.toByte() && bytes[i] == 0x69.toByte()) bytes[i] = 0xd0.toByte()
    }
    val damaged = cf.parse(bytes)
    println("parse: no error, ${damaged.methods().size} methods")
    for (m in damaged.methods()) {
        try {
            println("  ${m.methodName().stringValue()}: ${m.code().orElseThrow().elementStream().count()} elements")
        } catch (e: IllegalArgumentException) {
            println("  ${m.methodName().stringValue()}: ${e.message}")
        }
    }
}
