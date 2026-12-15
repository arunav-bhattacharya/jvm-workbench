package workbench.executors.l08;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.LinkedList;
import java.util.List;
import java.util.stream.LongStream;

/** The sum of n numbers with a sequential stream and with a parallel stream: the mean time of one run. Args: [list]. */
public class WorthItDemo {
    static long sink;                                  // uses each result, so the JIT compiler keeps the work

    /** The mean time of one sum, in microseconds. */
    static double micros(long[] numbers, boolean parallel, int runs) {
        long t = System.nanoTime();
        for (int r = 0; r < runs; r++) {
            LongStream stream = Arrays.stream(numbers);
            sink += (parallel ? stream.parallel() : stream).sum();
        }
        return (System.nanoTime() - t) / 1_000.0 / runs;
    }

    /** The mean time of one sum over a list, in microseconds. */
    static double micros(List<Long> numbers, boolean parallel, int runs) {
        long t = System.nanoTime();
        for (int r = 0; r < runs; r++) {
            sink += (parallel ? numbers.parallelStream() : numbers.stream()).mapToLong(Long::longValue).sum();
        }
        return (System.nanoTime() - t) / 1_000.0 / runs;
    }

    /** The same 1,000,000 numbers in an ArrayList and in a LinkedList. */
    static void lists() {
        List<Long> array = new ArrayList<>();
        for (long i = 0; i < 1_000_000; i++) array.add(i % 1_000);
        List<Long> linked = new LinkedList<>(array);
        System.out.printf("%12s  %14s  %14s%n", "1,000,000 in", "sequential", "parallel");
        for (List<Long> list : List.of(array, linked)) {
            micros(list, false, 30);                                // two rounds with no measure: the JIT compiler works
            micros(list, true, 30);
            System.out.printf("%12s  %,11.1f us  %,11.1f us%n", list.getClass().getSimpleName(), micros(list, false, 30), micros(list, true, 30));
        }
    }

    public static void main(String[] args) {
        if (args.length > 0 && args[0].equals("list")) {
            lists();
            return;
        }
        System.out.printf("%12s  %14s  %14s%n", "numbers", "sequential", "parallel");
        for (int n : new int[] {1_000, 100_000, 10_000_000}) {
            long[] numbers = new long[n];
            for (int i = 0; i < n; i++) numbers[i] = i % 1_000;
            int runs = Math.max(30, 30_000_000 / n);
            micros(numbers, false, runs);                           // two rounds with no measure: the JIT compiler works
            micros(numbers, true, runs);
            System.out.printf("%,12d  %,11.1f us  %,11.1f us%n", n, micros(numbers, false, runs), micros(numbers, true, runs));
        }
        if (sink == 42) System.out.println(sink);
    }
}
