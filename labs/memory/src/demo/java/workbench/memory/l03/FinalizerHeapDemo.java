package workbench.memory.l03;

import java.lang.ref.Cleaner;

/** The heap after each collection: a 40 MB object with finalize(), and one with a Cleaner. */
public class FinalizerHeapDemo {
    static final Cleaner CLEANER = Cleaner.create();
    static volatile int calls;

    static class Finalized {
        final byte[] pixels = new byte[40 << 20];
        @Override
        @SuppressWarnings({"removal", "deprecation"})
        protected void finalize() { calls++; }                     // the JVM ignores an empty finalize()
        static void make() { new Finalized(); }
    }

    static class Cleaned {
        final byte[] pixels = new byte[40 << 20];
        static void make() { CLEANER.register(new Cleaned(), () -> {}); }
    }

    static long usedMb() {
        Runtime rt = Runtime.getRuntime();
        return (rt.totalMemory() - rt.freeMemory()) >> 20;
    }

    static void measure(String name, Runnable make) throws InterruptedException {
        make.run();
        System.out.printf("%-10s %3d MB", name, usedMb());
        for (int i = 1; i <= 3; i++) {
            System.gc();
            System.out.printf("   after GC %d: %3d MB", i, usedMb());
            Thread.sleep(100);                                     // time for the finalizer thread
        }
        System.out.println();
    }

    public static void main(String[] args) throws InterruptedException {
        measure("finalize()", Finalized::make);
        measure("Cleaner", Cleaned::make);
    }
}
