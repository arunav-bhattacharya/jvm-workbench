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
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.TimeUnit;

/**
 * The contract of handle(Request, Response, Callback), in five handlers. The client waits 1 second for a response.
 * 1. true, and the callback is complete in handle.   2. false.
 * 3. true, and the callback is complete 200 ms later, on a different thread.   4. true, and nobody completes the callback.
 * 5. true, and the handler reads the body of a POST with no blocking call.
 */
public class HandlerContractDemo {
    static { System.setProperty("org.slf4j.simpleLogger.defaultLogLevel", "warn"); }   // no INFO lines of Jetty
    static final HttpClient CLIENT = HttpClient.newBuilder().proxy(HttpClient.Builder.NO_PROXY).build();

    static String thread() {
        return Thread.currentThread().getName().replaceAll("qtp\\d+", "qtp");
    }

    static class Done extends Handler.Abstract {
        @Override public boolean handle(Request request, Response response, Callback callback) {
            Content.Sink.write(response, true, "written in handle on " + thread(), callback);   // completes the callback
            return true;                                                                        // this request is mine
        }
    }

    static class NotMine extends Handler.Abstract {
        @Override public boolean handle(Request request, Response response, Callback callback) {
            return false;                                                                       // not mine: Jetty answers
        }
    }

    static class Later extends Handler.Abstract.NonBlocking {
        @Override public boolean handle(Request request, Response response, Callback callback) {
            String handleThread = thread();
            CompletableFuture.delayedExecutor(200, TimeUnit.MILLISECONDS).execute(() ->
                    Content.Sink.write(response, true, "handle on " + handleThread + ", written on " + thread(), callback));
            return true;                                                                        // handle returns at once
        }
    }

    static class Never extends Handler.Abstract.NonBlocking {
        @Override public boolean handle(Request request, Response response, Callback callback) {
            return true;                                                                        // the promise is broken
        }
    }

    static class Echo extends Handler.Abstract.NonBlocking {
        @Override public boolean handle(Request request, Response response, Callback callback) {
            Content.Source.asStringAsync(request, StandardCharsets.UTF_8).whenComplete((body, failure) -> {
                if (failure != null) {
                    Response.writeError(request, response, callback, failure);                   // completes the callback
                    return;
                }
                Content.Sink.write(response, true, "echo: " + body, callback);                  // completes the callback
            });
            return true;                                                                        // before the body is here
        }
    }

    static void run(String label, Handler handler) throws Exception {
        Server server = new Server(new QueuedThreadPool());
        ServerConnector connector = new ServerConnector(server);
        connector.setHost("127.0.0.1");
        connector.setPort(0);
        server.addConnector(connector);
        server.setHandler(handler);
        server.start();
        HttpRequest request = HttpRequest.newBuilder(URI.create("http://127.0.0.1:" + connector.getLocalPort() + "/"))
                .timeout(Duration.ofSeconds(1))
                .method(handler instanceof Echo ? "POST" : "GET", HttpRequest.BodyPublishers.ofString(handler instanceof Echo ? "letter-42" : "")).build();
        long t0 = System.nanoTime();
        String result;
        try {
            HttpResponse<String> r = CLIENT.send(request, HttpResponse.BodyHandlers.ofString());
            result = r.statusCode() + (r.statusCode() == 200 ? " \"" + r.body() + "\"" : "");
        } catch (Exception e) {
            result = "no response: " + e.getClass().getSimpleName();
        }
        System.out.printf("%-42s -> %s, after %,d ms%n", label, result, (System.nanoTime() - t0) / 1_000_000);
        server.stop();
    }

    public static void main(String[] args) throws Exception {
        run("true, callback complete in handle", new Done());
        run("false", new NotMine());
        run("true, callback complete 200 ms later", new Later());
        run("true, callback never complete", new Never());
        run("true, body of a POST read with no block", new Echo());
    }
}
