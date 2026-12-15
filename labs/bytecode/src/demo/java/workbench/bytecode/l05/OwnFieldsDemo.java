package workbench.bytecode.l05;

import java.lang.reflect.Constructor;
import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;
import net.bytebuddy.ByteBuddy;
import net.bytebuddy.implementation.MethodDelegation;
import net.bytebuddy.implementation.bind.annotation.AllArguments;
import net.bytebuddy.implementation.bind.annotation.Origin;
import net.bytebuddy.implementation.bind.annotation.RuntimeType;

import static net.bytebuddy.matcher.ElementMatchers.isDeclaredBy;
import static net.bytebuddy.matcher.ElementMatchers.named;

/** A forwarding proxy is a second object. The demo makes it with no constructor, as Spring does for a class. */
public class OwnFieldsDemo {
    public static class SeatStore {
        public void save(String seat) { System.out.println("  saved " + seat); }
    }

    public static class Bookings {
        private final SeatStore store;
        public Bookings(SeatStore store) { System.out.println("the constructor runs"); this.store = store; }

        public void book(String seat) { store.save(seat); }
        public final void bookFinal(String seat) { store.save(seat); }       // no subclass can override this
    }

    public static class Forwarding {
        private final Object target;
        public Forwarding(Object target) { this.target = target; }

        @RuntimeType
        public Object intercept(@Origin Method m, @AllArguments Object[] args) throws Throwable {
            System.out.println("  begin");
            try {
                return m.invoke(target, args);
            } catch (InvocationTargetException e) {
                throw e.getCause();
            }
        }
    }

    /** An object of the type, and no constructor of the type runs. Serialization uses the same factory of the JDK. */
    static <T> T withoutConstructor(Class<T> type) throws Exception {
        Class<?> f = Class.forName("sun.reflect.ReflectionFactory");
        Constructor<?> c = (Constructor<?>) f.getMethod("newConstructorForSerialization", Class.class, Constructor.class)
                .invoke(f.getMethod("getReflectionFactory").invoke(null), type, Object.class.getDeclaredConstructor());
        return type.cast(c.newInstance());
    }

    public static void main(String[] args) throws Exception {
        Bookings target = new Bookings(new SeatStore());
        Class<? extends Bookings> type = new ByteBuddy().subclass(Bookings.class)
                .method(isDeclaredBy(Bookings.class))
                .intercept(MethodDelegation.withDefaultConfiguration().filter(named("intercept")).to(new Forwarding(target)))
                .make().load(Bookings.class.getClassLoader()).getLoaded();
        Bookings proxy = withoutConstructor(type);

        System.out.println("book:");
        proxy.book("B12");
        System.out.println("bookFinal:");
        try {
            proxy.bookFinal("B13");
        } catch (NullPointerException e) {
            System.out.println("  NullPointerException: " + e.getMessage());
        }
    }
}
