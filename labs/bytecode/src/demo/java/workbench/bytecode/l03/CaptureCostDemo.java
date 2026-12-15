package workbench.bytecode.l03;

import com.sun.management.ThreadMXBean;
import java.lang.management.ManagementFactory;
import java.util.function.IntUnaryOperator;

/** Evaluates each lambda line 1,000,000 times and counts the memory that this thread asked for. */
public class CaptureCostDemo {
    static final int TIMES = 1_000_000;
    static volatile IntUnaryOperator keep;       // a shared place, so the JIT cannot remove the object

    static IntUnaryOperator plusFive() { return s -> s + 5; }                 // captures nothing
    static IntUnaryOperator delay(int extra) { return s -> s + extra; }       // captures one int

    public static void main(String[] args) {
        ThreadMXBean memory = (ThreadMXBean) ManagementFactory.getThreadMXBean();
        for (int i = 0; i < 10; i++) keep = i % 2 == 0 ? plusFive() : delay(i);     // link the two lines first

        long a = memory.getCurrentThreadAllocatedBytes();
        for (int i = 0; i < TIMES; i++) keep = plusFive();
        long b = memory.getCurrentThreadAllocatedBytes();
        for (int i = 0; i < TIMES; i++) keep = delay(i);
        long c = memory.getCurrentThreadAllocatedBytes();
        IntUnaryOperator one = delay(5);
        int sum = 0;
        for (int i = 0; i < TIMES; i++) sum += one.applyAsInt(i);
        long d = memory.getCurrentThreadAllocatedBytes();

        System.out.println("captures nothing:  " + (b - a) / TIMES + " bytes for each evaluation");
        System.out.println("captures an int:   " + (c - b) / TIMES + " bytes for each evaluation");
        System.out.println("one object, called 1,000,000 times: " + (d - c) / TIMES + " bytes for each call, sum " + sum);
    }
}
