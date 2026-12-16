package workbench.quotes.l01;

import io.netty.channel.EventLoop;
import io.netty.channel.EventLoopGroup;
import io.netty.channel.MultiThreadIoEventLoopGroup;
import io.netty.channel.nio.NioIoHandler;

import java.util.HashSet;
import java.util.Set;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.function.BiConsumer;

/** The loop adds each waiting quote to a HashSet. Which thread removes it: the thread of the courier, or the loop? */
public class CallbackThreadDemo {
    static final int REQUESTS = 200_000;

    public static void main(String[] args) throws Exception {
        run(false);
        run(true);
    }

    static void run(boolean onLoop) throws Exception {
        EventLoopGroup group = new MultiThreadIoEventLoopGroup(1, NioIoHandler.newFactory());
        ExecutorService courier = Executors.newSingleThreadExecutor(r -> new Thread(r, "courier"));
        EventLoop loop = group.next();
        Set<CompletableFuture<String>> inFlight = new HashSet<>();        // a plain set, with no lock
        Set<String> threads = ConcurrentHashMap.newKeySet();
        CountDownLatch done = new CountDownLatch(REQUESTS);
        try {
            for (int i = 0; i < REQUESTS; i++) {
                loop.execute(() -> {                                      // one request, on the loop
                    CompletableFuture<String> quote = new CompletableFuture<>();
                    inFlight.add(quote);
                    BiConsumer<String, Throwable> callback = (q, e) -> {
                        threads.add(Thread.currentThread().getName().startsWith("courier") ? "the courier thread" : "the event loop");
                        try {
                            inFlight.remove(quote);
                        } finally {
                            done.countDown();
                        }
                    };
                    if (onLoop) quote.whenCompleteAsync(callback, loop);
                    else quote.whenComplete(callback);
                    courier.execute(() -> quote.complete("12.42"));       // the price arrives on another thread
                });
            }
            done.await();
            int left = loop.submit(inFlight::size).get();
            System.out.printf("%-18s callback on %-28s size of the set after %,d answers: %,d%n",
                    onLoop ? "whenCompleteAsync" : "whenComplete", threads, REQUESTS, left);
        } finally {
            courier.shutdown();
            group.shutdownGracefully(0, 1, TimeUnit.SECONDS).sync();
        }
    }
}
