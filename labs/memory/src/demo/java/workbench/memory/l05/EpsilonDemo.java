package workbench.memory.l05;

import workbench.memory.Jvm;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Epsilon never frees anything, so a heap of 64 MB is an allocation budget. Two versions of the upload
 * report (the bytes of each user) run against that budget. Each case is a child JVM.
 */
public class EpsilonDemo {
    static final int UPLOADS = 5_000_000, USERS = 500;
    static final List<String> EPSILON = List.of("-XX:+UnlockExperimentalVMOptions", "-XX:+UseEpsilonGC");

    static long boxedTotals(int uploads) {
        Map<Integer, Long> totals = new HashMap<>();
        for (int i = 0; i < uploads; i++) totals.merge(i % USERS, 1_000L + i % 9_000, Long::sum);   // each sum is a new Long
        return totals.values().stream().mapToLong(Long::longValue).sum();
    }

    static long primitiveTotals(int uploads) {
        long[] totals = new long[USERS];
        for (int i = 0; i < uploads; i++) totals[i % USERS] += 1_000L + i % 9_000;                  // no new object
        long sum = 0;
        for (long t : totals) sum += t;
        return sum;
    }

    /** Runs one version in a child JVM, and returns the last line of its output. */
    static String run(List<String> gc, String heap, String version, int uploads) {
        List<String> flags = new ArrayList<>(gc);
        flags.addAll(List.of("-Xmx" + heap, "-Xlog:gc"));
        List<String> out = Jvm.lines(flags, EpsilonDemo.class.getName(), version, "" + uploads);
        return out.stream().filter(line -> line.startsWith("finished") || line.startsWith("Terminating")).findFirst().orElse("?")
                + (heap.equals("1g") ? ", " + out.getLast().replaceAll(".* (\\d+[KM]) \\(.*used", "$1 used") : "");
    }

    public static void main(String[] args) {
        if (args.length > 0) {
            int uploads = Integer.parseInt(args[1]);
            long sum = args[0].equals("boxed") ? boxedTotals(uploads) : primitiveTotals(uploads);
            System.out.println("finished, total " + sum);
            return;
        }
        System.out.println("Epsilon, 64 MB, primitive: " + run(EPSILON, "64m", "primitive", UPLOADS));
        System.out.println("Epsilon, 64 MB, boxed:     " + run(EPSILON, "64m", "boxed", UPLOADS));
        System.out.println("G1,      64 MB, boxed:     " + run(List.of("-XX:+UseG1GC"), "64m", "boxed", UPLOADS));
        System.out.println();
        System.out.println("Epsilon, 1 GB, primitive, 5,000,000 uploads: " + run(EPSILON, "1g", "primitive", UPLOADS));
        for (int uploads : new int[] {1_000_000, 2_000_000, UPLOADS}) {
            System.out.printf("Epsilon, 1 GB, boxed, %,d uploads:     %s%n", uploads, run(EPSILON, "1g", "boxed", uploads));
        }
    }
}
