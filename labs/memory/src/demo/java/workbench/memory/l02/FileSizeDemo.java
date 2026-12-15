package workbench.memory.l02;

import com.sun.management.ThreadMXBean;
import workbench.memory.Jvm;

import java.lang.management.ManagementFactory;
import java.util.List;

/** Adds 10,000 file sizes with a type of their own. -Xint: the interpreter only, so no compiler removes an object. */
public class FileSizeDemo {
    record FileSize(long bytes) {
        FileSize plus(FileSize other) { return new FileSize(bytes + other.bytes); }
    }

    static FileSize total(long[] sizes) {
        FileSize total = new FileSize(0);
        for (long s : sizes) total = total.plus(new FileSize(s));
        return total;
    }

    public static void main(String[] args) {
        if (args.length == 0) {
            Jvm.run(List.of("-Xint"), FileSizeDemo.class.getName(), "measure");
            return;
        }
        ThreadMXBean threads = (ThreadMXBean) ManagementFactory.getThreadMXBean();
        long[] sizes = new long[10_000];
        java.util.Arrays.setAll(sizes, i -> 1_000 + i);
        total(new long[] {1, 2});                                  // load the classes first
        long before = threads.getCurrentThreadAllocatedBytes();
        FileSize sum = total(sizes);
        long bytes = threads.getCurrentThreadAllocatedBytes() - before;
        System.out.printf("record: total %,d, allocated %,d bytes%n", sum.bytes(), bytes);
    }
}
