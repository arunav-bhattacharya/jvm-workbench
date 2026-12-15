package workbench.memory.l02;

import com.sun.management.ThreadMXBean;

import java.lang.management.ManagementFactory;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;

/** 20,000 uploads from 500 users: the bytes that some usual lines of code allocate. No line has a visible `new Long`. */
public class HiddenAllocationDemo {
    static final ThreadMXBean THREADS = (ThreadMXBean) ManagementFactory.getThreadMXBean();
    static final int UPLOADS = 20_000, USERS = 500;
    static volatile Object sink;                                   // results escape here

    static Map<Integer, Long> boxedTotals(int[] userIds, long[] sizes) {
        Map<Integer, Long> totals = new HashMap<>();
        for (int i = 0; i < userIds.length; i++) {
            totals.merge(userIds[i], sizes[i], Long::sum);         // boxes the key, the size and the sum
        }
        return totals;
    }

    static long[] arrayTotals(int[] userIds, long[] sizes) {
        long[] totals = new long[USERS];
        for (int i = 0; i < userIds.length; i++) totals[userIds[i]] += sizes[i];
        return totals;
    }

    static void show(String what, Runnable work) {
        work.run();                                                // the first run pays for the setup
        long before = THREADS.getCurrentThreadAllocatedBytes();
        work.run();
        System.out.printf("%-30s %,10d bytes%n", what, THREADS.getCurrentThreadAllocatedBytes() - before);
    }

    public static void main(String[] args) {
        Random random = new Random(42);
        int[] ids = random.ints(UPLOADS, 0, USERS).toArray();
        long[] sizes = random.longs(UPLOADS, 1_000, 250_000).toArray();
        List<Long> sizeList = new ArrayList<>();
        for (long s : sizes) sizeList.add(s);

        show("totals in a HashMap", () -> sink = boxedTotals(ids, sizes));
        show("totals in a long[]", () -> sink = arrayTotals(ids, sizes));
        show("a name for each upload", () -> { for (int id : ids) sink = "img-" + id; });
        show("double each size in a list", () -> sink = sizeList.stream().map(s -> s * 2).toList());
        show("a lambda for each upload", () -> { for (int id : ids) sink = (Runnable) () -> System.out.println(id); });
    }
}
