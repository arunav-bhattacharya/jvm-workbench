package workbench.bytecode.l02

// greet(name: String = "Ana", punct: Char = '!') is in KotlinShapes.kt. Read this class with javap -c -p:
// for a call with a missing argument, kotlinc calls greet$default and not greet.

fun greetNobody() = greet()

fun greetBo() = greet("Bo")

fun greetMark() = greet(punct = '?')

fun greetAll() = greet("Bo", '?')

fun main() {
    println(greetNobody())
    println(greetBo())
    println(greetMark())
    println(greetAll())
}
