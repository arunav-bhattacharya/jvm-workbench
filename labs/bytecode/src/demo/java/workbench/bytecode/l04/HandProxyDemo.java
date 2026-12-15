package workbench.bytecode.l04;

import java.lang.reflect.InvocationHandler;
import java.lang.reflect.Method;
import java.lang.reflect.Proxy;
import java.lang.reflect.UndeclaredThrowableException;
import java.util.Arrays;

/** One stand-in written by hand, and one that the JDK writes. The two send each call to the same handler. */
public class HandProxyDemo {
    public interface Wardrobe {
        int costumes(String role);
    }

    static final class HandProxy implements Wardrobe {
        private static final Method COSTUMES;                             // 1. looked up one time
        static {
            try {
                COSTUMES = Wardrobe.class.getMethod("costumes", String.class);
            } catch (NoSuchMethodException e) {
                throw new NoSuchMethodError(e.getMessage());
            }
        }

        private final InvocationHandler h;
        HandProxy(InvocationHandler h) { this.h = h; }

        @Override
        public int costumes(String role) {
            try {
                return (Integer) h.invoke(this, COSTUMES, new Object[]{role});   // 2. pack, ask, unpack
            } catch (RuntimeException | Error e) {
                throw e;                                                  // 3. unchecked: no change
            } catch (Throwable t) {
                throw new UndeclaredThrowableException(t);                // 4. checked: put in a wrapper
            }
        }
    }

    public static void main(String[] args) {
        InvocationHandler h = (proxy, method, a) -> {
            System.out.println("  handler: " + method.getName() + Arrays.toString(a));
            return 3;
        };
        Wardrobe byHand = new HandProxy(h);
        Wardrobe byJdk = (Wardrobe) Proxy.newProxyInstance(
                Wardrobe.class.getClassLoader(), new Class<?>[]{Wardrobe.class}, h);
        for (Wardrobe w : new Wardrobe[]{byHand, byJdk}) {
            System.out.println(w.getClass().getName());
            System.out.println("  answer: " + w.costumes("Hamlet"));
        }
    }
}
