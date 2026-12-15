package workbench.bytecode.l05;

import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.reflect.Method;
import java.util.List;
import java.util.concurrent.Callable;
import net.bytebuddy.ByteBuddy;
import net.bytebuddy.implementation.MethodDelegation;
import net.bytebuddy.implementation.bind.annotation.AllArguments;
import net.bytebuddy.implementation.bind.annotation.Origin;
import net.bytebuddy.implementation.bind.annotation.RuntimeType;
import net.bytebuddy.implementation.bind.annotation.SuperCall;

import static net.bytebuddy.matcher.ElementMatchers.isDeclaredBy;
import static net.bytebuddy.matcher.ElementMatchers.named;

/** One class with an annotation, in the two models. No framework: the demo prints "begin" and "commit" itself. */
public class TransactionDemo {
    @Retention(RetentionPolicy.RUNTIME)
    public @interface Transactional {}

    public static class TicketDesk {
        @Transactional
        public void book(String seat) { System.out.println("    book " + seat); }

        public void bookAll(List<String> seats) { for (String s : seats) this.book(s); }    // no annotation
    }

    static Object around(Method m, Callable<?> body) throws Exception {
        if (!m.isAnnotationPresent(Transactional.class)) return body.call();
        System.out.println("  begin");
        Object result = body.call();
        System.out.println("  commit");
        return result;
    }

    public static class ProxyIsTheObject {
        @RuntimeType
        public Object intercept(@Origin Method m, @SuperCall Callable<?> original) throws Exception {
            return around(m, original);                       // the body runs on the generated object
        }
    }

    public static class ProxyForwards {
        private final Object target;
        public ProxyForwards(Object target) { this.target = target; }

        @RuntimeType
        public Object intercept(@Origin Method m, @AllArguments Object[] args) throws Exception {
            return around(m, () -> m.invoke(target, args));   // the body runs on the target
        }
    }

    static TicketDesk proxy(Object interceptor) throws Exception {
        return new ByteBuddy().subclass(TicketDesk.class)
                .method(isDeclaredBy(TicketDesk.class))
                .intercept(MethodDelegation.withDefaultConfiguration().filter(named("intercept")).to(interceptor))
                .make().load(TicketDesk.class.getClassLoader()).getLoaded()
                .getDeclaredConstructor().newInstance();
    }

    public static void main(String[] args) throws Exception {
        TicketDesk forwards = proxy(new ProxyForwards(new TicketDesk()));
        System.out.println("the proxy forwards, book:");
        forwards.book("A1");
        System.out.println("the proxy forwards, bookAll:");
        forwards.bookAll(List.of("B1", "B2"));
        System.out.println("the proxy is the object, bookAll:");
        proxy(new ProxyIsTheObject()).bookAll(List.of("B1", "B2"));
    }
}
