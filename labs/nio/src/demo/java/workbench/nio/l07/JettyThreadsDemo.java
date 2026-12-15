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

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;

/**
 * The threads of a Jetty 12 server. First: the acceptors, the selectors and the pool, for three sizes of the pool.
 * Then: the thread that runs a handler, for the two labels, with and without a virtual threads executor.
 */
public class JettyThreadsDemo {
    static { System.setProperty("org.slf4j.simpleLogger.defaultLogLevel", "warn"); }   // no INFO lines of Jetty
    static final HttpClient CLIENT = HttpClient.newBuilder().proxy(HttpClient.Builder.NO_PROXY).build();

    static String where() {
        Thread t = Thread.currentThread();
        return t.getName() + " virtual=" + t.isVirtual();
    }

    static class Blocking extends Handler.Abstract {                  // declares BLOCKING
        @Override public boolean handle(Request req, Response res, Callback cb) {
            Content.Sink.write(res, true, where(), cb);
            return true;
        }
    }

    static class NonBlocking extends Handler.Abstract.NonBlocking {   // declares NON_BLOCKING
        @Override public boolean handle(Request req, Response res, Callback cb) {
            Content.Sink.write(res, true, where(), cb);
            return true;
        }
    }

    static Server start(ThreadPool pool, Handler handler) throws Exception {
        Server server = new Server(pool);
        ServerConnector connector = new ServerConnector(server);
        connector.setHost("127.0.0.1");
        connector.setPort(0);
        server.addConnector(connector);
        server.setHandler(handler);
        server.start();
        return server;
    }

    static String get(Server server) throws Exception {
        int port = ((ServerConnector) server.getConnectors()[0]).getLocalPort();
        return CLIENT.send(HttpRequest.newBuilder(URI.create("http://127.0.0.1:" + port + "/")).build(),
                HttpResponse.BodyHandlers.ofString()).body();
    }

    public static void main(String[] args) throws Exception {
        System.out.println("cpus=" + Runtime.getRuntime().availableProcessors());
        for (int max : new int[] {200, 64, 12}) {
            QueuedThreadPool pool = max == 200 ? new QueuedThreadPool() : new QueuedThreadPool(max);
            Server server = start(pool, new Blocking());
            ServerConnector c = (ServerConnector) server.getConnectors()[0];
            System.out.printf("QueuedThreadPool min=%d max=%-3d -> acceptors=%d selectors=%d, threads started=%d, leased=%d%n",
                    pool.getMinThreads(), pool.getMaxThreads(), c.getAcceptors(), c.getSelectorManager().getSelectorCount(),
                    pool.getThreads(), pool.getLeasedThreads());
            server.stop();
        }
        for (boolean virtual : new boolean[] {false, true}) {
            for (boolean blocking : new boolean[] {true, false}) {
                QueuedThreadPool pool = new QueuedThreadPool();
                if (virtual) pool.setVirtualThreadsExecutor(VirtualThreads.getNamedVirtualThreadsExecutor("jetty-vt-"));
                Server server = start(pool, blocking ? new Blocking() : new NonBlocking());
                System.out.println((virtual ? "[pool + virtual threads] " : "[platform pool]          ")
                        + (blocking ? "BLOCKING handler     -> " : "NON_BLOCKING handler -> ") + get(server));
                server.stop();
            }
        }
    }
}
