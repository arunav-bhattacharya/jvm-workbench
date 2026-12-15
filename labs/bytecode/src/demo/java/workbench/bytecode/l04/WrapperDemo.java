package workbench.bytecode.l04;

import java.io.IOException;
import java.lang.reflect.InvocationHandler;
import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Proxy;

/** The same failure through three handlers, and two wrong answers. What does the caller get? */
public class WrapperDemo {
    public interface PropStore {
        String fetch(String prop) throws IOException;   // declares IOException
        int count(String prop);                         // declares nothing, returns an int
    }

    static class LateStore implements PropStore {
        public String fetch(String prop) throws IOException { throw new IOException("the store is late"); }
        public int count(String prop) { return 2; }
    }

    static PropStore proxy(InvocationHandler h) {
        return (PropStore) Proxy.newProxyInstance(PropStore.class.getClassLoader(), new Class<?>[]{PropStore.class}, h);
    }

    interface Call { Object run() throws Exception; }

    static void show(String name, Call call) {
        System.out.println(name);
        try {
            System.out.println("  " + call.run());
        } catch (Throwable t) {
            for (Throwable c = t; c != null; c = c.getCause()) System.out.println("  " + c.getClass().getSimpleName());
        }
    }

    public static void main(String[] args) {
        PropStore store = new LateStore();
        PropStore careless = proxy((p, m, a) -> m.invoke(store, a));
        PropStore careful = proxy((p, m, a) -> {
            try {
                return m.invoke(store, a);
            } catch (InvocationTargetException e) {
                throw e.getCause();
            }
        });
        PropStore late = proxy((p, m, a) -> { throw new IOException("the store is late"); });

        show("1. no unwrapping, fetch", () -> careless.fetch("crown"));
        show("2. getCause, fetch", () -> careful.fetch("crown"));
        show("3. IOException from count, which declares nothing", () -> late.count("crown"));
        show("4. the handler gives null for an int", () -> proxy((p, m, a) -> null).count("crown"));
        show("5. the handler gives a text for an int", () -> proxy((p, m, a) -> "two").count("crown"));
    }
}
