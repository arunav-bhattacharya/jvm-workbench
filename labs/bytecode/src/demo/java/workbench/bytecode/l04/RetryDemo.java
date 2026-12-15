package workbench.bytecode.l04;

import java.lang.reflect.InvocationHandler;
import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Proxy;
import java.util.ArrayList;
import java.util.List;

/** A retry around a default method: the full method again, or only the call that failed. */
public class RetryDemo {
    public interface SeatDesk {
        String hold(String guest);
        String confirm(String holdId);
        default String holdAndConfirm(String guest) { return confirm(hold(guest)); }   // two calls on `this`
    }

    /** Writes down each call. The first confirm fails. */
    static class RealDesk implements SeatDesk {
        final List<String> calls = new ArrayList<>();
        public String hold(String guest) { calls.add("hold"); return "H" + calls.size(); }
        public String confirm(String holdId) {
            calls.add("confirm " + holdId);
            if (calls.stream().filter(c -> c.startsWith("confirm")).count() == 1) throw new IllegalStateException("no answer");
            return "confirmed " + holdId;
        }
    }

    static SeatDesk retrying(SeatDesk target, boolean useInvokeDefault) {
        InvocationHandler h = (proxy, m, args) -> {
            if (useInvokeDefault && m.isDefault()) return InvocationHandler.invokeDefault(proxy, m, args);
            for (int attempt = 1; ; attempt++) {
                try {
                    return m.invoke(target, args);
                } catch (InvocationTargetException e) {
                    if (attempt == 2) throw e.getCause();
                }
            }
        };
        return (SeatDesk) Proxy.newProxyInstance(SeatDesk.class.getClassLoader(), new Class<?>[]{SeatDesk.class}, h);
    }

    public static void main(String[] args) {
        for (boolean useInvokeDefault : new boolean[]{false, true}) {
            RealDesk desk = new RealDesk();
            String answer = retrying(desk, useInvokeDefault).holdAndConfirm("ana");
            System.out.println((useInvokeDefault ? "invokeDefault: " : "the full method again: ") + answer);
            System.out.println("  the desk saw " + desk.calls);
        }
    }
}
