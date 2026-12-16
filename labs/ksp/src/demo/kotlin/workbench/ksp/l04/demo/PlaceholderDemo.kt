package workbench.ksp.l04.demo

import com.squareup.kotlinpoet.ClassName
import com.squareup.kotlinpoet.CodeBlock
import com.squareup.kotlinpoet.FileSpec
import com.squareup.kotlinpoet.FunSpec
import com.squareup.kotlinpoet.MemberName
import com.squareup.kotlinpoet.PropertySpec
import com.squareup.kotlinpoet.STRING

// Lesson 4: what KotlinPoet prints for each placeholder. No processor and no build: KotlinPoet only makes text.
//   ./gradlew :ksp:demo -Pmain=workbench.ksp.l04.demo.PlaceholderDemoKt
fun main() {
    println("--- one function")
    print(FunSpec.builder("greet").returns(STRING).addStatement("return %S", "Hello from Lamp").build())

    println("--- placeholders")
    val note = "Write \$room on each \"fragile\" box"
    println("%N  " + CodeBlock.of("%N", "in"))
    println("%S  " + CodeBlock.of("%S", note))
    println("%L  " + CodeBlock.of("%L", note))
    println("%P  " + CodeBlock.of("%P", "Write \$room"))

    println("--- one mark for null, also after two calls")
    println(STRING.copy(nullable = true).copy(nullable = true))

    println("--- %T and %M in a file: the imports, and two classes with the name Box")
    print(
        FileSpec.builder("move", "Boxes")
            .addProperty(PropertySpec.builder("ours", ClassName("move.van", "Box").copy(nullable = true)).initializer("null").build())
            .addProperty(PropertySpec.builder("theirs", ClassName("storage", "Box").copy(nullable = true)).initializer("null").build())
            .addFunction(FunSpec.builder("rooms").addStatement("val rooms = %M<String, Int>()", MemberName("kotlin.collections", "mutableMapOf")).build())
            .build(),
    )

    println("--- a wrong body: KotlinPoet does not see it")
    print(FunSpec.builder("wrong").returns(STRING).addStatement("return bulbs").build())
}
