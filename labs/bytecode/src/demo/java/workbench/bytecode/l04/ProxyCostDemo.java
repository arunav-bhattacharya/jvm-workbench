package workbench.bytecode.l04;

import com.sun.management.ThreadMXBean;
import java.lang.management.ManagementFactory;
import java.lang.reflect.InvocationHandler;
import java.lang.reflect.Method;
import java.lang.reflect.Proxy;

/** The price of the class, and the price of each call. A rough measure: JMH is the correct tool. */
public class ProxyCostDemo {
    public interface Seats { int add(int a, int b); }
    public interface Props { int count(); }
    static class RealSeats implements Seats { public int add(int a, int b) { return a + b; } }

    interface Work { int run(int i) throws Throwable; }
    static final int CALLS = 20_000_000;
    static final ThreadMXBean MEMORY = (ThreadMXBean) ManagementFactory.getThreadMXBean();
    static final Method ADD;                                         // as in a generated class
    static {
        try {
            ADD = Seats.class.getMethod("add", int.class, int.class);
        } catch (NoSuchMethodException e) {
            throw new NoSuchMethodError(e.getMessage());
        }
    }
    static int sum;                                                  // the results go here, so the JIT keeps the calls

    /** Runs the work five times, and prints the fastest run. */
    static void measure(String name, Work work) throws Throwable {
        double best = Double.MAX_VALUE, bytes = 0;
        for (int round = 0; round < 5; round++) {
            long memory = MEMORY.getCurrentThreadAllocatedBytes(), start = System.nanoTime();
            int s = 0;
            for (int i = 0; i < CALLS; i++) s += work.run(i);
            best = Math.min(best, (System.nanoTime() - start) / (double) CALLS);
            bytes = (MEMORY.getCurrentThreadAllocatedBytes() - memory) / (double) CALLS;
            sum += s;
        }
        System.out.printf("%-22s %5.1f ns, %3.0f bytes for each call%n", name, best, bytes);
    }

    public static void main(String[] args) throws Throwable {
        Seats real = new RealSeats();
        InvocationHandler h = (proxy, m, a) -> m.invoke(real, a);
        for (Class<?> type : new Class<?>[]{Seats.class, Seats.class, Props.class, Props.class}) {
            long start = System.nanoTime();
            Object p = Proxy.newProxyInstance(type.getClassLoader(), new Class<?>[]{type}, h);
            System.out.printf("%s: %,d microseconds, %s%n", type.getSimpleName(), (System.nanoTime() - start) / 1000, p.getClass().getName());
        }
        Seats proxy = (Seats) Proxy.newProxyInstance(Seats.class.getClassLoader(), new Class<?>[]{Seats.class}, h);
        Method local = ADD;
        measure("direct call", i -> real.add(i, 4));
        measure("proxy", i -> proxy.add(i, 4));
        measure("invoke, static final", i -> (int) ADD.invoke(real, i, 4));
        measure("invoke, local variable", i -> (int) local.invoke(real, i, 4));
    }
}
