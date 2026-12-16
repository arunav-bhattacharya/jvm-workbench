package workbench.container.l02.demo;

import workbench.container.l02.Container;
import workbench.container.l02.Retry;
import workbench.container.l02.Timed;

import java.util.List;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;

/** close calls this.verify. Do the interceptors of verify run? One class with no interface, and one with an interface. */
public class SelfCallDemo {
    static final AtomicInteger CLOSE = new AtomicInteger(), VERIFY = new AtomicInteger();
    static final AtomicBoolean VERIFY_FAILS = new AtomicBoolean();

    public static class Closer {                                          // gets a subclass
        @Timed @Retry(attempts = 3, on = IllegalStateException.class)
        public void close() { CLOSE.incrementAndGet(); this.verify(); }

        @Timed @Retry(attempts = 3, on = IllegalStateException.class)
        public void verify() { check(); }
    }

    public interface Desk {
        @Timed @Retry(attempts = 3, on = IllegalStateException.class)
        void close();

        @Timed @Retry(attempts = 3, on = IllegalStateException.class)
        void verify();
    }

    public static class DeskCloser implements Desk {                      // gets a JDK proxy in front of it
        public void close() { CLOSE.incrementAndGet(); this.verify(); }
        public void verify() { check(); }
    }

    static void check() {
        VERIFY.incrementAndGet();
        if (VERIFY_FAILS.get()) throw new IllegalStateException("bad night");
    }

    public static void main(String[] args) {
        Container subclass = new Container(List.of(Closer.class));
        Container jdkProxy = new Container(List.of(DeskCloser.class));
        for (boolean fails : new boolean[] {false, true}) {
            System.out.println(fails ? "verify always fails:" : "verify works:");
            VERIFY_FAILS.set(fails);
            run("subclass ", subclass, () -> subclass.get(Closer.class).close());
            run("JDK proxy", jdkProxy, () -> jdkProxy.get(Desk.class).close());
        }
    }

    static void run(String name, Container c, Runnable call) {
        CLOSE.set(0);
        VERIFY.set(0);
        int before = c.callLog().names().size();
        String end = "returned";
        try {
            call.run();
        } catch (IllegalStateException e) {
            end = "threw " + e.getMessage();
        }
        List<String> timed = c.callLog().names();
        System.out.printf("  %s  close ran %d times, verify ran %d times, %s, timed %s%n",
                name, CLOSE.get(), VERIFY.get(), end, timed.subList(before, timed.size()));
    }
}
