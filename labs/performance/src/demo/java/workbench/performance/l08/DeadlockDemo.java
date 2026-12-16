package workbench.performance.l08;

import java.util.concurrent.CountDownLatch;

/** Two threads merge two chapters, and each one locks its own chapter first. Then the JVM takes a thread dump of itself. */
public class DeadlockDemo {
    static final Object CHAPTER_1 = new Object(), CHAPTER_2 = new Object();
    static final CountDownLatch bothHaveOne = new CountDownLatch(2);

    static void merge(Object first, Object second) {
        synchronized (first) {
            bothHaveOne.countDown();
            try { bothHaveOne.await(); } catch (InterruptedException e) { return; }
            synchronized (second) { System.out.println("merged"); }   // nobody gets here
        }
    }

    public static void main(String[] args) throws Exception {
        Thread.ofPlatform().daemon().name("merge-A").start(() -> merge(CHAPTER_1, CHAPTER_2));
        Thread.ofPlatform().daemon().name("merge-B").start(() -> merge(CHAPTER_2, CHAPTER_1));
        bothHaveOne.await();
        Thread.sleep(200);
        String dump = TakeDumps.jcmd(ProcessHandle.current().pid(), "Thread.print");
        int start = dump.indexOf("Found one Java-level deadlock");
        System.out.println(start < 0 ? "no deadlock in the dump" : dump.substring(start));
    }
}
