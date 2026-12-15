package workbench.bytecode.l02;

import java.lang.reflect.Method;

/** The Kotlin function greet(name = "Ana", punct = '!'), called from Java. The mask says which arguments are missing. */
public class DefaultArgsJava {
    public static void main(String[] args) throws Exception {
        System.out.println(KotlinShapesKt.greet("Bo", '?'));          // Java must give each argument

        // javac does not see greet$default, because it is synthetic. Reflection sees it.
        Method m = KotlinShapesKt.class.getMethod("greet$default", String.class, char.class, int.class, Object.class);
        System.out.println(m + ", synthetic: " + m.isSynthetic());
        for (int mask = 0; mask < 4; mask++) {
            System.out.println("mask " + Integer.toBinaryString(4 | mask).substring(1) + ": " + m.invoke(null, "Bo", '?', mask, null));
        }
    }
}
