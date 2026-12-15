package workbench.executors.l07;

import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.CompletionException;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;

/**
 * A pool of 2 threads makes HTTP calls to two suppliers on this computer: /slow answers after 1,500 ms, /fast at once.
 * Each future has orTimeout(200 ms). Pass "client" to give each HTTP request its own time limit of 150 ms.
 */
public class ThreadBackDemo {
    static long t0;
    static String base;
    static boolean clientLimit;
    static final HttpClient client = HttpClient.newHttpClient();

    static void log(String msg) {
        System.out.printf("%5d ms  %-38s %s%n", (System.nanoTime() - t0) / 1_000_000, Thread.currentThread().getName(), msg);
    }

    /** The call itself: it holds its thread until the supplier answers, or until the limit of the request. */
    static String get(String path) throws Exception {
        HttpRequest.Builder request = HttpRequest.newBuilder(URI.create(base + path));
        if (clientLimit) request.timeout(Duration.ofMillis(150));           // the time limit of the call
        return client.send(request.build(), HttpResponse.BodyHandlers.ofString()).body();
    }

    static CompletableFuture<String> ask(String name, String path, ExecutorService io) {
        CompletableFuture<String> price = CompletableFuture.supplyAsync(() -> {
            try {
                String body = get(path);
                log(name + ": the call returned " + body + ", the thread is free");
                return body;
            } catch (Exception e) {
                log(name + ": the call ended with " + e.getClass().getSimpleName() + ", the thread is free");
                throw new CompletionException(e);
            }
        }, io).orTimeout(200, TimeUnit.MILLISECONDS);                       // the time limit of the caller
        price.whenComplete((v, ex) -> log(name + ": the future " + (ex == null ? "has " + v
                : "failed with " + (ex.getCause() != null ? ex.getCause() : ex).getClass().getSimpleName())));
        return price;
    }

    public static void main(String[] args) throws Exception {
        clientLimit = args.length > 0 && args[0].equals("client");
        HttpServer server = HttpServer.create(new InetSocketAddress(InetAddress.getLoopbackAddress(), 0), 0);
        server.createContext("/slow", exchange -> reply(exchange, 1500, "19.80"));
        server.createContext("/fast", exchange -> reply(exchange, 0, "21.50"));
        server.setExecutor(Executors.newVirtualThreadPerTaskExecutor());
        server.start();
        base = "http://127.0.0.1:" + server.getAddress().getPort();
        try (ExecutorService io = Executors.newFixedThreadPool(2, Thread.ofPlatform().name("io-", 1).factory())) {
            for (int i = 0; i < 2; i++) {                                   // start the threads, open a connection
                CompletableFuture.supplyAsync(() -> String.format("%5d", 0), io).orTimeout(1, TimeUnit.SECONDS).join();
                get("/fast");
            }
            t0 = System.nanoTime();                                         // the clock starts here
            log("starts two calls to the slow supplier");
            ask("slow 1", "/slow", io);
            ask("slow 2", "/slow", io);
            Thread.sleep(300);
            log("starts one call to the fast supplier");
            ask("fast", "/fast", io).handle((v, ex) -> v).join();
        }   // close() waits for each call that still holds a thread
        log("the pool closed");
        client.close();
        server.stop(0);
    }

    static void reply(HttpExchange exchange, long ms, String body) {
        try (exchange) {
            Thread.sleep(ms);
            exchange.sendResponseHeaders(200, body.length());
            exchange.getResponseBody().write(body.getBytes());
        } catch (Exception e) {
            // the client closed the connection before the answer
        }
    }
}
