package workbench.bytecode.l06;

import java.lang.reflect.InvocationHandler;
import java.lang.reflect.Proxy;

/**
 * Makes one proxy class and one lambda. Run it with java -Xlog:class+load to see which library of the JDK
 * writes the two class files: jdk.internal.org.objectweb.asm (ASM) or jdk.internal.classfile (the ClassFile API).
 */
public class JdkWriterDemo {
    interface CueBoard { String next(); }

    public static void main(String[] args) {
        InvocationHandler handler = new InvocationHandler() {          // not a lambda, so the proxy comes first
            @Override public Object invoke(Object proxy, java.lang.reflect.Method m, Object[] a) { return "LX-14"; }
        };
        CueBoard board = (CueBoard) Proxy.newProxyInstance(CueBoard.class.getClassLoader(), new Class<?>[]{CueBoard.class}, handler);
        System.out.println("proxy:  " + board.next() + " from " + board.getClass().getSimpleName());

        CueBoard lambda = () -> "LX-15";
        System.out.println("lambda: " + lambda.next());
    }
}
