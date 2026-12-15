package workbench.bytecode.l01;

import java.io.InputStream;
import java.lang.ref.WeakReference;
import java.util.ArrayList;
import java.util.List;

/** One object of a plugin in a list of the host keeps the loader of the plugin, and each class of it, in memory. */
public class PluginLeakDemo {
    static final List<Object> REGISTRY = new ArrayList<>();   // the host has this list

    public static class Plugin {
        static final byte[] POSTER = new byte[10 * 1024 * 1024];   // 10 MB in a static field
    }

    static class PluginLoader extends ClassLoader {
        PluginLoader() { super("plugin", PluginLeakDemo.class.getClassLoader()); }

        @Override
        protected Class<?> loadClass(String name, boolean resolve) throws ClassNotFoundException {
            if (!name.equals(Plugin.class.getName())) return super.loadClass(name, resolve);
            try (InputStream in = getParent().getResourceAsStream(name.replace('.', '/') + ".class")) {
                byte[] b = in.readAllBytes();
                return defineClass(name, b, 0, b.length);
            } catch (java.io.IOException e) {
                throw new ClassNotFoundException(name, e);
            }
        }
    }

    static WeakReference<ClassLoader> runPlugin(boolean register) throws Exception {
        ClassLoader loader = new PluginLoader();
        Object plugin = loader.loadClass(Plugin.class.getName()).getDeclaredConstructor().newInstance();
        if (register) REGISTRY.add(plugin);
        return new WeakReference<>(loader);
    }

    static void report(String what, WeakReference<ClassLoader> loader) throws InterruptedException {
        for (int i = 0; i < 10 && loader.get() != null; i++) { System.gc(); Thread.sleep(20); }
        System.out.println(what + ": the loader is " + (loader.get() == null ? "gone" : "still in memory after 10 collections"));
    }

    public static void main(String[] args) throws Exception {
        report("plugin with no entry in the registry", runPlugin(false));
        WeakReference<ClassLoader> kept = runPlugin(true);
        report("plugin with one entry in the registry", kept);
        REGISTRY.clear();
        report("the same plugin after REGISTRY.clear()", kept);
    }
}
