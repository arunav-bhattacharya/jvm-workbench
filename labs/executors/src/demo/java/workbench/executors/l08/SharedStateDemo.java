package workbench.executors.l08;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.stream.IntStream;

/**
 * A parallel stream that writes to shared state, and the same job with a result that the stream builds.
 * Args: [loop] runs the shared ArrayList 300 times in one JVM.
 */
public class SharedStateDemo {
    public static void main(String[] args) {
        List<Integer> ids = IntStream.range(0, 100_000).boxed().toList();
        if (args.length > 0 && args[0].equals("loop")) {
            loop(ids);
            return;
        }

        List<Integer> shared = new ArrayList<>();
        try {
            ids.parallelStream().forEach(id -> shared.add(id));   // many threads, one ArrayList
            System.out.printf("shared ArrayList:   %,d of %,d ids, in order: %b%n", shared.size(), ids.size(), shared.equals(ids));
        } catch (ArrayIndexOutOfBoundsException e) {
            System.out.println("shared ArrayList:   threw " + e);
        }
        List<Integer> locked = Collections.synchronizedList(new ArrayList<>());
        ids.parallelStream().forEach(id -> locked.add(id));       // one thread at a time, in the order of arrival
        System.out.printf("synchronized list:  %,d of %,d ids, in order: %b%n", locked.size(), ids.size(), locked.equals(ids));
        List<Integer> ordered = new ArrayList<>();
        ids.parallelStream().forEachOrdered(id -> ordered.add(id));   // one id at a time, in the order of the source
        System.out.printf("forEachOrdered:     %,d of %,d ids, in order: %b%n", ordered.size(), ids.size(), ordered.equals(ids));
        List<Integer> collected = ids.parallelStream().map(id -> id).toList();   // the stream builds the list
        System.out.printf("toList():           %,d of %,d ids, in order: %b%n", collected.size(), ids.size(), collected.equals(ids));

        long[] total = {0};
        ids.parallelStream().forEach(id -> total[0] += id);       // read, add, write from many threads
        long sum = ids.parallelStream().mapToLong(Integer::longValue).sum();
        System.out.printf("shared long[] sum:  %,d%n", total[0]);
        System.out.printf("mapToLong().sum():  %,d%n", sum);
    }

    /** The shared ArrayList, 300 times: how frequently does it throw, and how frequently is it complete? */
    static void loop(List<Integer> ids) {
        int threw = 0, complete = 0, smallest = Integer.MAX_VALUE;
        for (int round = 0; round < 300; round++) {
            List<Integer> shared = new ArrayList<>();
            try {
                ids.parallelStream().forEach(id -> shared.add(id));
                if (shared.size() == ids.size()) complete++;
                smallest = Math.min(smallest, shared.size());
            } catch (ArrayIndexOutOfBoundsException e) {
                threw++;
            }
        }
        System.out.printf("300 rounds: %d threw ArrayIndexOutOfBoundsException, %d kept all %,d ids, the smallest list had %,d ids%n",
                threw, complete, ids.size(), smallest);
    }
}
