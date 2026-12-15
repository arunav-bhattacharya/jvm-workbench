package workbench.nio.l07;

import org.eclipse.jetty.io.Content;
import org.eclipse.jetty.server.Handler;
import org.eclipse.jetty.server.Request;
import org.eclipse.jetty.server.Response;
import org.eclipse.jetty.server.Server;
import org.eclipse.jetty.server.ServerConnector;
import org.eclipse.jetty.util.Callback;
import org.eclipse.jetty.util.thread.QueuedThreadPool;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.TreeSet;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.TimeUnit;

/**
 * One selector and a price lookup that sleeps for 300 ms. The same body has the label BLOCKING in the first run
 * and the label NON_BLOCKING in the second run. Four price requests arrive at the same moment, each on its own
 * connection. 50 ms later, a request to /status arrives: it does not sleep. How long does each one wait?
 * Argument: the number of price requests (default 4).
 */
public class WrongLabelDemo {
    static { System.setProperty("org.slf4j.simpleLogger.defaultLogLevel", "warn"); }   // no INFO lines of Jetty
    static final HttpClient CLIENT = HttpClient.newBuilder()
            .proxy(HttpClient.Builder.NO_PROXY).version(HttpClient.Version.HTTP_1_1).build();

    static boolean serve(Request request, Response response, Callback callback) throws Exception {
        if (!request.getHttpURI().getPath().equals("/status")) Thread.sleep(300);   // the slow lookup of a price
        Content.Sink.write(response, true, Thread.currentThread().getName().replaceAll("qtp\\d+", "qtp"), callback);
        return true;
    }

    static class Honest extends Handler.Abstract {                 // the label BLOCKING
        @Override public boolean handle(Request request, Response response, Callback callback) throws Exception {
            return serve(request, response, callback);
        }
    }

    static class Wrong extends Handler.Abstract.NonBlocking {      // the label NON_BLOCKING, and the body still sleeps
        @Override public boolean handle(Request request, Response response, Callback callback) throws Exception {
            return serve(request, response, callback);
        }
    }

    static void run(String label, Handler handler, int requests) throws Exception {
        Server server = new Server(new QueuedThreadPool());
        ServerConnector connector = new ServerConnector(server, 1, 1);   // 1 acceptor and 1 selector
        connector.setHost("127.0.0.1");
        connector.setPort(0);
        server.addConnector(connector);
        server.setHandler(handler);
        server.start();
        String base = "http://127.0.0.1:" + connector.getLocalPort();
        long t0 = System.nanoTime();
        List<CompletableFuture<HttpResponse<String>>> prices = new ArrayList<>();
        for (int i = 0; i < requests; i++) {
            prices.add(CLIENT.sendAsync(HttpRequest.newBuilder(URI.create(base + "/price")).build(), HttpResponse.BodyHandlers.ofString()));
        }
        Thread.sleep(50);                                                // the price requests are in the server
        long s0 = System.nanoTime();
        CLIENT.send(HttpRequest.newBuilder(URI.create(base + "/status")).build(), HttpResponse.BodyHandlers.ofString());
        long statusMs = (System.nanoTime() - s0) / 1_000_000;
        Set<String> threads = new TreeSet<>();
        for (var price : prices) threads.add(price.get(30, TimeUnit.SECONDS).body());
        System.out.printf("%-28s %d x 300 ms -> %,5d ms on %d thread(s), /status waited %,5d ms%n",
                label, requests, (System.nanoTime() - t0) / 1_000_000, threads.size(), statusMs);
        server.stop();
    }

    public static void main(String[] args) throws Exception {
        int requests = args.length > 0 ? Integer.parseInt(args[0]) : 4;
        run("Handler.Abstract", new Honest(), requests);
        run("Handler.Abstract.NonBlocking", new Wrong(), requests);
    }
}
