package workbench.bytecode.l05;

import java.lang.reflect.Method;
import java.util.concurrent.Callable;
import net.bytebuddy.ByteBuddy;
import net.bytebuddy.implementation.MethodDelegation;
import net.bytebuddy.implementation.bind.annotation.AllArguments;
import net.bytebuddy.implementation.bind.annotation.Origin;
import net.bytebuddy.implementation.bind.annotation.RuntimeType;
import net.bytebuddy.implementation.bind.annotation.SuperCall;

import static net.bytebuddy.matcher.ElementMatchers.named;

/** The price of a generated subclass, and of a call through it. A rough measure: JMH is the correct tool. */
public class SubclassCostDemo {
    public static class Seats { public int add(int a, int b) { return a + b; } }

    public static class OnTheObject {
        @RuntimeType
        public Object intercept(@SuperCall Callable<?> original) throws Exception { return original.call(); }
    }

    public static class Forwarding {
        private final Object target;
        public Forwarding(Object target) { this.target = target; }
        @RuntimeType
        public Object intercept(@Origin Method m, @AllArguments Object[] args) throws Exception { return m.invoke(target, args); }
    }

    static final int CALLS = 20_000_000;
    static int sum;                                                  // the results go here, so the JIT keeps the calls

    static Seats proxy(String name, Object interceptor) throws Exception {
        long start = System.nanoTime();
        Seats s = new ByteBuddy().subclass(Seats.class).method(named("add"))
                .intercept(MethodDelegation.withDefaultConfiguration().filter(named("intercept")).to(interceptor))
                .make().load(Seats.class.getClassLoader()).getLoaded().getDeclaredConstructor().newInstance();
        System.out.printf("%s: %,d microseconds for the class%n", name, (System.nanoTime() - start) / 1000);
        return s;
    }

    interface Work { int run(int i); }

    /** Runs the work five times, and prints the fastest run. */
    static void measure(String name, Work work) {
        double best = Double.MAX_VALUE;
        for (int round = 0; round < 5; round++) {
            long start = System.nanoTime();
            int s = 0;
            for (int i = 0; i < CALLS; i++) s += work.run(i);
            best = Math.min(best, (System.nanoTime() - start) / (double) CALLS);
            sum += s;
        }
        System.out.printf("%-22s %5.1f ns for each call%n", name, best);
    }

    public static void main(String[] args) throws Exception {
        Seats real = new Seats();
        Seats object = proxy("the first subclass", new OnTheObject());
        Seats forwards = proxy("the second subclass", new Forwarding(real));
        measure("direct call", i -> real.add(i, 4));
        measure("the proxy is the object", i -> object.add(i, 4));
        measure("the proxy forwards", i -> forwards.add(i, 4));
    }
}
