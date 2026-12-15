package workbench.bytecode.l01

import java.lang.ref.WeakReference

private val REGISTRY = mutableListOf<Any>()   // the host has this list

class KPlugin {
    companion object {
        @JvmField val POSTER = ByteArray(10 * 1024 * 1024)   // 10 MB in a static field
    }
}

private class KPluginLoader : ClassLoader("plugin", KPlugin::class.java.classLoader) {
    override fun loadClass(name: String, resolve: Boolean): Class<*> {
        if (!name.startsWith(KPlugin::class.java.name)) return super.loadClass(name, resolve)
        findLoadedClass(name)?.let { return it }
        val b = parent.getResourceAsStream(name.replace('.', '/') + ".class")!!.use { it.readAllBytes() }
        return defineClass(name, b, 0, b.size)
    }
}

private fun runPlugin(register: Boolean): WeakReference<ClassLoader> {
    val loader = KPluginLoader()
    val plugin = loader.loadClass(KPlugin::class.java.name).getDeclaredConstructor().newInstance()
    if (register) REGISTRY += plugin
    return WeakReference(loader)
}

private fun report(what: String, loader: WeakReference<ClassLoader>) {
    var i = 0
    while (i++ < 10 && loader.get() != null) { System.gc(); Thread.sleep(20) }
    println("$what: the loader is " + if (loader.get() == null) "gone" else "still in memory after 10 collections")
}

/** One object of a plugin in a list of the host keeps the loader of the plugin, and each class of it, in memory. */
fun main() {
    report("plugin with no entry in the registry", runPlugin(false))
    val kept = runPlugin(true)
    report("plugin with one entry in the registry", kept)
    REGISTRY.clear()
    report("the same plugin after REGISTRY.clear()", kept)
}
