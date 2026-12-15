package workbench.jmm.l06;

import java.lang.invoke.MethodHandles;
import java.lang.invoke.VarHandle;

/**
 * One thread writes one field 100,000,000 times in each of three access modes, and the demo times each mode.
 * A loop this small gives a rough number. Read the later runs: the first run includes the work of the JIT compiler.
 */
public class WriteCostDemo {
    static final class Slot { long value; }

    static final VarHandle VALUE;
    static {
        try {
            VALUE = MethodHandles.lookup().findVarHandle(Slot.class, "value", long.class);
        } catch (ReflectiveOperationException e) {
            throw new ExceptionInInitializerError(e);
        }
    }

    static final int WRITES = 100_000_000;

    public static void main(String[] args) {
        Slot slot = new Slot();
        for (int run = 1; run <= 5; run++) {
            long t0 = System.nanoTime();
            for (int i = 0; i < WRITES; i++) VALUE.setOpaque(slot, (long) i);
            long t1 = System.nanoTime();
            for (int i = 0; i < WRITES; i++) VALUE.setRelease(slot, (long) i);
            long t2 = System.nanoTime();
            for (int i = 0; i < WRITES; i++) VALUE.setVolatile(slot, (long) i);
            long t3 = System.nanoTime();
            System.out.printf("run %d: setOpaque %,4d ms   setRelease %,4d ms   setVolatile %,4d ms%n",
                    run, (t1 - t0) / 1_000_000, (t2 - t1) / 1_000_000, (t3 - t2) / 1_000_000);
        }
        System.out.printf("each time: %,d writes of one field by one thread (last value %,d)%n", WRITES, slot.value);
    }
}
