package workbench.kotlin.l01.demo;

import com.sun.management.ThreadMXBean;

import java.lang.management.ManagementFactory;
import java.util.function.Function;
import java.util.function.IntToLongFunction;
import java.util.function.LongUnaryOperator;

/**
 * Java twin of LambdaCostDemo.kt. Java has no inline. It has a second set of interfaces for primitive
 * types: LongUnaryOperator takes a long and gives a long, so no Long object is necessary.
 */
public class LambdaCostDemoJava {
    static final int MILLION = 1_000_000;
    static final ThreadMXBean THREADS = (ThreadMXBean) ManagementFactory.getThreadMXBean();

    static long sumFunction(int jobs, Function<Long, Long> perJob) {
        long total = 0;
        for (long job = 1; job <= jobs; job++) total += perJob.apply(job * 1_000);
        return total;
    }

    static long sumOperator(int jobs, LongUnaryOperator perJob) {
        long total = 0;
        for (long job = 1; job <= jobs; job++) total += perJob.applyAsLong(job * 1_000);
        return total;
    }

    static long fourFunction(int jobs) {
        return sumFunction(jobs / 4, p -> p * 3 / 100) + sumFunction(jobs / 4, p -> p * 5)
                + sumFunction(jobs / 4, p -> p / 500) + sumFunction(jobs / 4, p -> p + 12);
    }

    static long fourOperator(int jobs) {
        return sumOperator(jobs / 4, p -> p * 3 / 100) + sumOperator(jobs / 4, p -> p * 5)
                + sumOperator(jobs / 4, p -> p / 500) + sumOperator(jobs / 4, p -> p + 12);
    }

    /** Prints the bytes of new objects and the nanoseconds for each job. */
    static void report(String name, int jobs, IntToLongFunction work) {
        long bytes = THREADS.getCurrentThreadAllocatedBytes();
        long start = System.nanoTime();
        work.applyAsLong(jobs);
        long ns = System.nanoTime() - start;
        System.out.printf("%-34s %3.0f bytes %6.1f ns%n", name,
                (THREADS.getCurrentThreadAllocatedBytes() - bytes) / (double) jobs, ns / (double) jobs);
    }

    public static void main(String[] args) {
        fourFunction(4);
        fourOperator(4);                                         // load each lambda first
        System.out.println("for each job:");
        report("Function, first 2,000 jobs", 2_000, LambdaCostDemoJava::fourFunction);
        for (int i = 0; i < 50; i++) {
            fourFunction(MILLION);
            fourOperator(MILLION);
        }
        report("Function, four lambdas", 20 * MILLION, LambdaCostDemoJava::fourFunction);
        report("LongUnaryOperator, four lambdas", 20 * MILLION, LambdaCostDemoJava::fourOperator);
    }
}
