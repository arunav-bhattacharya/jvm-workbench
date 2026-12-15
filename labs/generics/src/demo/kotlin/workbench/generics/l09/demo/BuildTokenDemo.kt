package workbench.generics.l09.demo

import java.lang.reflect.ParameterizedType

/** A box, and a subclass that names its type argument in its declaration. */
open class Box<T>
class AppleBox : Box<Apple>()

fun main() {
    // 1. Ask an object. The type argument is not there.
    val plain = Box<Apple>()
    println("1. ${plain.javaClass}")

    // 2. Ask a declaration. AppleBox says "Box<Apple>" in its class file.
    println("2. ${AppleBox::class.java.genericSuperclass}")

    // 3. A subclass with no name does the same job, at the place where you need it.
    val unnamed = object : Box<Apple>() {}
    println("3. ${unnamed.javaClass.genericSuperclass}")

    // 4. Take the argument out.
    val superclass = unnamed.javaClass.genericSuperclass as ParameterizedType
    println("4. ${superclass.actualTypeArguments[0]}")
}
