package workbench.patterns.l05;

import java.lang.annotation.ElementType;
import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.annotation.Target;
import java.lang.reflect.InvocationHandler;
import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;
import java.lang.reflect.Proxy;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Predicate;

/** A retry repeats an order too. The warehouse takes each order, and its first answer does not arrive. */
public class SafeRetryDemo {

    @Retention(RetentionPolicy.RUNTIME)            // the handler reads the mark while the program runs
    @Target(ElementType.METHOD)
    @interface SafeToRepeat {}

    interface OrderLine {
        String place(String item);                 // no mark: one attempt
        @SafeToRepeat String status(String item);  // a read: you can repeat it
    }

    static final class Warehouse implements OrderLine {
        final List<String> orders = new ArrayList<>();
        public String place(String item) {
            orders.add(item);                      // the order is in
            if (orders.size() == 1) throw new IllegalStateException("no answer");
            return "order " + orders.size();
        }
        public String status(String item) { return orders.contains(item) ? "ordered" : "unknown"; }
    }

    // the last step: the caller gives each order a number, and the warehouse keeps its answer for that number
    interface NumberedLine { @SafeToRepeat String place(String number, String item); }

    static final class RememberingWarehouse implements NumberedLine {
        final Map<String, String> orders = new HashMap<>();
        int calls;
        public String place(String number, String item) {
            orders.putIfAbsent(number, item);      // a number that it knows is not a new order
            if (++calls == 1) throw new IllegalStateException("no answer");
            return "order " + number;
        }
    }

    static <T> T retrying(Class<T> iface, T target, int max, Predicate<Method> mayRepeat) {
        InvocationHandler handler = (proxy, method, args) -> {
            int attempts = mayRepeat.test(method) ? max : 1;
            Throwable last = null;
            for (int i = 1; i <= attempts; i++) {
                try {
                    return method.invoke(target, args);
                } catch (InvocationTargetException e) {
                    last = e.getCause();
                }
            }
            throw last;
        };
        return iface.cast(Proxy.newProxyInstance(iface.getClassLoader(), new Class<?>[]{iface}, handler));
    }

    public static void main(String[] args) {
        Warehouse first = new Warehouse();
        String answer = retrying(OrderLine.class, first, 3, method -> true).place("rye bread");
        System.out.println("repeat each method:  " + answer + ", the warehouse has " + first.orders);

        Warehouse second = new Warehouse();
        OrderLine line = retrying(OrderLine.class, second, 3, method -> method.isAnnotationPresent(SafeToRepeat.class));
        try {
            line.place("rye bread");
        } catch (IllegalStateException e) {
            System.out.println("repeat with a mark:  " + e.getMessage() + ", the warehouse has " + second.orders + ", status: " + line.status("rye bread"));
        }

        RememberingWarehouse third = new RememberingWarehouse();
        answer = retrying(NumberedLine.class, third, 3, method -> method.isAnnotationPresent(SafeToRepeat.class)).place("7781", "rye bread");
        System.out.println("with an order number: " + answer + " after " + third.calls + " calls, the warehouse has " + third.orders);
    }
}
