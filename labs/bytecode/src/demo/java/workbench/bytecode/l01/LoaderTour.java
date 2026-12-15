package workbench.bytecode.l01;

import java.lang.management.ManagementFactory;

/** Which loader defined which class, the chain of parents, and what each loader can find when you ask it directly. */
public class LoaderTour {
    public static void main(String[] args) {
        show(String.class);                  // java.base
        show(java.sql.Connection.class);     // java.sql, a platform module
        show(LoaderTour.class);              // this program, on the class path
        show(kotlin.Unit.class);             // the Kotlin standard library jar, also on the class path

        StringBuilder chain = new StringBuilder();
        for (ClassLoader l = LoaderTour.class.getClassLoader(); l != null; l = l.getParent()) {
            chain.append(l.getName()).append(" -> ");
        }
        System.out.println("parents: " + chain + "bootstrap (null)");

        System.out.printf("%n%-18s %-12s %-12s %s%n", "ask this loader", "String", "Connection", "LoaderTour");
        for (ClassLoader asked : new ClassLoader[] {null, ClassLoader.getPlatformClassLoader(), LoaderTour.class.getClassLoader()}) {
            System.out.printf("%-18s %-12s %-12s %s%n", name(asked),
                    ask(asked, "java.lang.String"), ask(asked, "java.sql.Connection"), ask(asked, LoaderTour.class.getName()));
        }
        System.out.println("\nclasses loaded so far: " + ManagementFactory.getClassLoadingMXBean().getLoadedClassCount());
    }

    /** Ask one loader for a class, and say which loader defined the class that came back. */
    static String ask(ClassLoader asked, String className) {
        try {
            return name(Class.forName(className, false, asked).getClassLoader());
        } catch (ClassNotFoundException e) {
            return "not found";
        }
    }

    static void show(Class<?> c) {
        System.out.printf("%-34s loader=%-9s module=%s%n", c.getName(), name(c.getClassLoader()), c.getModule().getName());
    }

    static String name(ClassLoader l) { return l == null ? "bootstrap" : l.getName(); }
}
