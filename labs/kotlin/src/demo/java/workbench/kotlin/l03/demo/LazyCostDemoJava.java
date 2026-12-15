package workbench.kotlin.l03.demo;

import com.sun.management.ThreadMXBean;

import java.lang.management.ManagementFactory;
import java.util.function.IntFunction;

/** Java twin of LazyCostDemo.kt. A lazy field by hand is one reference: the lock is the page itself. */
public class LazyCostDemoJava {
    static final class GetterPageJava {
        final int number;
        GetterPageJava(int number) { this.number = number; }
        String size() { return LazyCostDemoKt.sizeOf(number); }
    }

    static final class HandLazyPage {
        final int number;
        private volatile String size;                    // null means "not computed"
        HandLazyPage(int number) { this.number = number; }

        String size() {
            String s = size;
            if (s == null) {
                synchronized (this) {
                    s = size;
                    if (s == null) size = s = LazyCostDemoKt.sizeOf(number);
                }
            }
            return s;
        }
    }

    static final int PAGES = 100_000;
    static final ThreadMXBean THREADS = (ThreadMXBean) ManagementFactory.getThreadMXBean();

    static void pageBytes(String name, IntFunction<Object> make) {
        Object[] kept = new Object[PAGES];
        make.apply(0);                             // loads the classes before the count starts
        long before = THREADS.getCurrentThreadAllocatedBytes();
        for (int i = 0; i < PAGES; i++) kept[i] = make.apply(i);
        long bytes = THREADS.getCurrentThreadAllocatedBytes() - before;
        System.out.printf("%-18s %3.0f bytes%n", name, bytes / (double) PAGES);
    }

    public static void main(String[] args) {
        System.out.println("for each page, and nobody reads the size:");
        pageBytes("getter", GetterPageJava::new);
        pageBytes("lazy by hand", HandLazyPage::new);
    }
}
