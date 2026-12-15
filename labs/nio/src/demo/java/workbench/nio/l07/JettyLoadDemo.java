package workbench.nio.l07;

import org.eclipse.jetty.io.Content;
import org.eclipse.jetty.server.Handler;
import org.eclipse.jetty.server.Request;
import org.eclipse.jetty.server.Response;
import org.eclipse.jetty.server.Server;
import org.eclipse.jetty.server.ServerConnector;
import org.eclipse.jetty.util.Callback;
import org.eclipse.jetty.util.VirtualThreads;
import org.eclipse.jetty.util.thread.QueuedThreadPool;
import org.eclipse.jetty.util.thread.ThreadPool;
import org.eclipse.jetty.util.thread.VirtualThreadPool;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * 40 requests at the same moment to a handler that blocks for 300 ms, on three kinds of thread pool.
 * Argument: the permits of the VirtualThreadPool (default 8).
 */
public class JettyLoadDemo {
    static { System.setProperty("org.slf4j.simpleLogger.defaultLogLevel", "warn"); }   // no INFO lines of Jetty
    static final HttpClient CLIENT = HttpClient.newBuilder()
            .proxy(HttpClient.Builder.NO_PROXY).version(HttpClient.Version.HTTP_1_1).build();

    static class SlowPriceDesk extends Handler.Abstract {
        final AtomicInteger inFlight = new AtomicInteger(), max = new AtomicInteger();

        @Override public boolean handle(Request req, Response res, Callback cb) throws Exception {
            max.accumulateAndGet(inFlight.incrementAndGet(), Math::max);
            try {
                Thread.sleep(300);                                  // the slow lookup in a database
            } finally {
                inFlight.decrementAndGet();
            }
            Content.Sink.write(res, true, "ok", cb);
            return true;
        }
    }

    static void run(String label, ThreadPool pool) throws Exception {
        SlowPriceDesk desk = new SlowPriceDesk();
        Server server = new Server(pool);
        ServerConnector connector = new ServerConnector(server);
        connector.setHost("127.0.0.1");
        connector.setPort(0);
        server.addConnector(connector);
        server.setHandler(desk);
        server.start();
        URI uri = URI.create("http://127.0.0.1:" + connector.getLocalPort() + "/");
        long t0 = System.nanoTime();
        List<CompletableFuture<HttpResponse<String>>> calls = new ArrayList<>();
        for (int i = 0; i < 40; i++) calls.add(CLIENT.sendAsync(HttpRequest.newBuilder(uri).build(), HttpResponse.BodyHandlers.ofString()));
        for (var call : calls) call.get(30, TimeUnit.SECONDS);
        System.out.printf("%-34s selectors=%d, 40 x 300 ms -> %,5d ms, at most %2d in the handler at once%n",
                label, connector.getSelectorManager().getSelectorCount(), (System.nanoTime() - t0) / 1_000_000, desk.max.get());
        server.stop();
    }

    public static void main(String[] args) throws Exception {
        run("QueuedThreadPool(12)", new QueuedThreadPool(12));
        QueuedThreadPool withVirtual = new QueuedThreadPool(12);
        withVirtual.setVirtualThreadsExecutor(VirtualThreads.getNamedVirtualThreadsExecutor("jetty-vt-"));
        run("QueuedThreadPool(12) + virtual", withVirtual);
        int permits = args.length > 0 ? Integer.parseInt(args[0]) : 8;
        run("VirtualThreadPool(" + permits + ")", new VirtualThreadPool(permits));
    }
}
