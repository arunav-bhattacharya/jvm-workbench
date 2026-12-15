package workbench.memory.l03;

import java.util.Map;
import java.util.WeakHashMap;
import java.util.concurrent.atomic.AtomicLong;

/** A WeakHashMap with 1,000 finished uploads. It empties only when the callback does not hold its key. */
public class UploadProgressDemo {
    record Upload(String owner, int id) {}
    record Progress(AtomicLong bytes, Runnable onDone) {}

    static final Map<Upload, Progress> HOLDS_KEY = new WeakHashMap<>();
    static final Map<Upload, Progress> HOLDS_NAME = new WeakHashMap<>();

    static void trackWrong(Upload upload) {
        HOLDS_KEY.put(upload, new Progress(new AtomicLong(), () -> notifyOwner(upload.owner())));
    }

    static void trackRight(Upload upload) {
        String owner = upload.owner();                             // read the name now
        HOLDS_NAME.put(upload, new Progress(new AtomicLong(), () -> notifyOwner(owner)));
    }

    static void notifyOwner(String owner) { System.out.println("done: " + owner); }

    public static void main(String[] args) throws InterruptedException {
        for (int i = 0; i < 1_000; i++) {
            trackWrong(new Upload("mia", i));                      // the upload ends: no other reference to it
            trackRight(new Upload("mia", i));
        }
        for (int i = 0; i < 5; i++) { System.gc(); Thread.sleep(20); }   // demo only: ask for a few GCs
        System.out.println("callback holds the upload: " + HOLDS_KEY.size() + " entries left");
        System.out.println("callback holds the name:   " + HOLDS_NAME.size() + " entries left");
    }
}
