package workbench.executors.l01;

import java.util.concurrent.CountDownLatch;
import java.util.concurrent.Executors;
import java.util.concurrent.ThreadPoolExecutor;
import java.util.concurrent.atomic.AtomicInteger;

/** 3,000 tasks that all wait for one slow service: count the threads that are alive at the same time. */
public class NoLimitDemo {
    public static void main(String[] args) throws Exception {
        int tasks = args.length > 0 ? Integer.parseInt(args[0]) : 3_000;
        System.out.printf("%,d tasks arrive, and each task waits for one slow service%n", tasks);

        // 1. a new thread for each task
        CountDownLatch service = new CountDownLatch(1);         // the slow service: it answers when main opens it
        AtomicInteger waiting = new AtomicInteger();
        Runnable task = () -> {
            waiting.incrementAndGet();
            try { service.await(); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
        };
        int started = 0;
        try {
            for (int i = 0; i < tasks; i++) {
                Thread t = new Thread(task);
                t.setDaemon(true);
                t.start();
                started++;
            }
            while (waiting.get() < started) Thread.sleep(1);
            System.out.printf("new thread each: %,d threads alive at the same time%n", waiting.get());
        } catch (OutOfMemoryError e) {
            System.out.printf("new thread each: stopped after %,d threads: %s%n", started, e);
        }
        service.countDown();                                    // the service answers, and the threads end

        // 2. the same tasks on a pool of 4 threads
        CountDownLatch service2 = new CountDownLatch(1);
        AtomicInteger waiting2 = new AtomicInteger();
        Runnable task2 = () -> {
            waiting2.incrementAndGet();
            try { service2.await(); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
        };
        ThreadPoolExecutor pool = (ThreadPoolExecutor) Executors.newFixedThreadPool(4);
        for (int i = 0; i < tasks; i++) pool.execute(task2);
        while (waiting2.get() < Math.min(4, tasks)) Thread.sleep(1);
        System.out.printf("pool of 4:       %,d threads alive at the same time, %,d tasks in the queue%n",
                waiting2.get(), pool.getQueue().size());
        service2.countDown();
        pool.close();                                           // waits for all tasks
    }
}
