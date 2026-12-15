package workbench.memory.l03;

import java.lang.ref.Cleaner;

/** Three buffers that nobody closes. Only one cleaning action runs. */
public class CleanerDemo {
    static final Cleaner CLEANER = Cleaner.create();               // one cleaner thread for all buffers

    static class LambdaBuffer {
        final String handle;
        LambdaBuffer(String handle) {
            this.handle = handle;
            CLEANER.register(this, () -> free(this.handle));       // the action holds `this`
        }
    }

    static class RecordBuffer {
        RecordBuffer(String handle) {
            CLEANER.register(this, new Release(handle));           // the action holds only the handle
        }
        record Release(String handle) implements Runnable {
            public void run() { free(handle); }
        }
    }

    static void free(String handle) {
        System.out.println("free " + handle + " on thread " + Thread.currentThread().getName());
    }

    public static void main(String[] args) throws InterruptedException {
        new LambdaBuffer("A (the lambda holds the buffer)");
        new RecordBuffer("B (the record holds the handle)");
        for (int i = 0; i < 20; i++) { System.gc(); Thread.sleep(20); }   // demo only: ask for 20 GCs
        System.out.println("20 collections are done");

        new RecordBuffer("C (made just before the end)");
        System.out.println("the program ends");                    // no collection occurs, so no action runs
    }
}
