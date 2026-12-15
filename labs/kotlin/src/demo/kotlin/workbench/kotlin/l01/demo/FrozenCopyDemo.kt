package workbench.kotlin.l01.demo

import java.util.function.Supplier

/** The shop app. It was compiled against version 1 of PrintTools.kt, and nobody builds it again. */
class ShopApp : Supplier<String> {
    override fun get(): String = "inline: ${stampInline { "flyer" }}   not inline: ${stampPlain { "flyer" }}"
}

/**
 * Plays the new jar. It loads the app from its class file with no change, and it loads the class of
 * PrintTools.kt with v2 in the place of v1. So the library is new, and the app is old.
 */
class NewLibraryJar : ClassLoader(NewLibraryJar::class.java.classLoader) {
    override fun loadClass(name: String, resolve: Boolean): Class<*> {
        val library = name.endsWith(".PrintToolsKt")
        if (!library && "ShopApp" !in name) return super.loadClass(name, resolve)
        findLoadedClass(name)?.let { return it }
        var bytes = parent.getResourceAsStream(name.replace('.', '/') + ".class")!!.readBytes()
        if (library) bytes = String(bytes, Charsets.ISO_8859_1).replace("v1 ", "v2 ").toByteArray(Charsets.ISO_8859_1)
        return defineClass(name, bytes, 0, bytes.size)
    }
}

/** Runs [app] (the name of a class) with the new library. */
fun runWithNewJar(app: String): Any? =
    (NewLibraryJar().loadClass(app).getDeclaredConstructor().newInstance() as Supplier<*>).get()

fun main() {
    println("old jar:  ${ShopApp().get()}")
    println("new jar:  ${runWithNewJar(ShopApp::class.java.name)}")
}
