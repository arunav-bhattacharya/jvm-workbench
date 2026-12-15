package workbench.kotlin.l02.demo;

import com.sun.management.ThreadMXBean;

import java.lang.management.ManagementFactory;
import java.util.function.LongFunction;

/** Java twin of ParcelBytesDemo.kt. Java has a long or an object: there is no third way. */
public class ParcelBytesDemoJava {
    record GramsRecord(long value) {}

    record LongParcelJava(long grams) {}
    record RecordParcel(GramsRecord weight) {}

    static final int PARCELS = 100_000;
    static final ThreadMXBean THREADS = (ThreadMXBean) ManagementFactory.getThreadMXBean();

    static void parcelBytes(String name, LongFunction<Object> make) {
        Object[] kept = new Object[PARCELS];
        long before = THREADS.getCurrentThreadAllocatedBytes();
        for (int i = 0; i < PARCELS; i++) kept[i] = make.apply(1_000L + i);
        long bytes = THREADS.getCurrentThreadAllocatedBytes() - before;
        System.out.printf("%-20s %3.0f bytes%n", name, bytes / (double) PARCELS);
    }

    public static void main(String[] args) {
        System.out.println("for each parcel, with its weight:");
        parcelBytes("long", LongParcelJava::new);
        parcelBytes("record GramsRecord", g -> new RecordParcel(new GramsRecord(g)));
    }
}
