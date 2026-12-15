package workbench.vthreads.l01;

import java.util.concurrent.CompletableFuture;
import java.util.concurrent.CompletionException;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/**
 * One checkout fails at the bank, in three styles: blocking code on a platform thread,
 * an async chain on a pool, and the same blocking code on a virtual thread.
 * Each style prints the stack trace of the failure, one frame for each line.
 */
public class AsyncTraceDemo {
    static String reserve(String basket) {
        return "stock for " + basket;
    }

    static String charge(String basket, String stock) {
        throw new IllegalStateException("the bank said no to " + basket);
    }

    // blocking: one thread runs the full checkout
    static String checkout(String basket) {
        String stock = reserve(basket);
        return charge(basket, stock);
    }

    static String handle(String basket) {
        return checkout(basket);
    }

    // async: each step runs on a pool thread that is free at that time
    static CompletableFuture<String> checkoutAsync(String basket, ExecutorService pool) {
        return CompletableFuture.supplyAsync(() -> reserve(basket), pool)
                .thenApplyAsync(stock -> charge(basket, stock), pool);
    }

    static CompletableFuture<String> handleAsync(String basket, ExecutorService pool) {
        return checkoutAsync(basket, pool);
    }

    public static void main(String[] args) throws InterruptedException {
        try {
            handle("basket-7");
        } catch (IllegalStateException e) {
            print("blocking code, platform thread", e);
        }

        try (ExecutorService pool = Executors.newFixedThreadPool(4)) {
            handleAsync("basket-7", pool).join();
        } catch (CompletionException e) {
            print("async chain, pool of 4", e.getCause());
        }

        Thread.startVirtualThread(() -> {
            try {
                handle("basket-7");
            } catch (IllegalStateException e) {
                print("blocking code, virtual thread", e);
            }
        }).join();
    }

    static void print(String style, Throwable e) {
        System.out.println(style + ": " + e.getMessage());
        for (StackTraceElement frame : e.getStackTrace()) {
            String cls = frame.getClassName();
            System.out.println("    at " + cls.substring(cls.lastIndexOf('.') + 1) + "." + frame.getMethodName());
        }
    }
}
