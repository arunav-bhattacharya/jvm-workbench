package workbench.startup.l01.demo;

import com.sun.net.httpserver.HttpServer;

import java.io.IOException;
import java.lang.management.ManagementFactory;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.ServerSocket;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse.BodyHandlers;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;

/**
 * Starts the parcel service in a second JVM and reads three clocks: the line "Create VM" of the JVM, the line
 * "started in" of the service, and the time to the first 200 from outside. Arguments go to the second JVM as flags.
 */
public class FirstRequestTimer {
    /** One start, in ms: the three clocks, and then the first and the second request alone. With -Xlog:class+load, also the class loads. */
    public record Start(double createVm, double startedIn, double first200, double firstRequest, double secondRequest, long classes) { }

    /** The client of the measurement has its own class, so the service never makes it. */
    private static class Outside {
        static final HttpClient CLIENT = HttpClient.newBuilder().proxy(HttpClient.Builder.NO_PROXY).build();
    }

    public static void main(String[] args) throws Exception {
        if (args.length > 1 && args[0].equals("--serve")) { serve(Integer.parseInt(args[1])); sayStarted(); return; }
        warmUpClient();
        Start s = start(FirstRequestTimer.class, List.of(args));
        System.out.printf("JDK %s, flags %s%n", Runtime.version(), List.of(args));
        System.out.printf("  Create VM, from the JVM       %5.0f ms%n", s.createVm);
        System.out.printf("  started in, from the service  %5.0f ms%n", s.startedIn);
        System.out.printf("  first 200, from outside       %5.0f ms%n", s.first200);
        System.out.printf("  the first request alone       %7.1f ms%n", s.firstRequest);
        System.out.printf("  the second request alone      %7.1f ms%n", s.secondRequest);
    }

    static Start start(Class<?> serviceClass, List<String> flags) throws Exception {
        return start(serviceClass, flags, System.getProperty("java.class.path"));
    }

    /** One start of the service: launch it, ask every 2 ms until the first 200, and stop it. */
    public static Start start(Class<?> serviceClass, List<String> flags, String classPath) throws Exception {
        int port = freePort();
        List<String> cmd = new ArrayList<>(List.of(Path.of(System.getProperty("java.home"), "bin", "java").toString()));
        cmd.addAll(flags);
        cmd.addAll(List.of("-Xlog:startuptime", "-cp", classPath,
                serviceClass.getName(), "--serve", "" + port));
        HttpRequest track = HttpRequest.newBuilder(URI.create("http://127.0.0.1:" + port + "/track")).build();

        long t0 = System.nanoTime();                                  // the outside clock starts before the process
        Process service = new ProcessBuilder(cmd).redirectErrorStream(true).start();
        List<String> log = new CopyOnWriteArrayList<>();
        Thread reader = Thread.ofPlatform().start(() -> service.inputReader().lines().forEach(log::add));
        long asked = System.nanoTime();
        while (!answers(track)) {
            if (!service.isAlive()) throw new IllegalStateException("the service stopped: " + log);
            Thread.sleep(2);
            asked = System.nanoTime();
        }
        long t1 = System.nanoTime();
        answers(track);
        long t2 = System.nanoTime();
        while (service.isAlive() && log.stream().noneMatch(l -> l.contains("started in "))) Thread.sleep(1);
        service.destroy();
        reader.join();
        return new Start(number(log, "Create VM, ", " secs"), number(log, "started in ", " s"),
                (t1 - t0) / 1e6, (t1 - asked) / 1e6, (t2 - t1) / 1e6, log.stream().filter(l -> l.contains(" source: ")).count());
    }

    /** The first customer of the day: true when the service answers 200. Refused only means "not up yet". */
    public static boolean answers(HttpRequest request) throws InterruptedException {
        try {
            return Outside.CLIENT.send(request, BodyHandlers.ofString()).statusCode() == 200;
        } catch (IOException notUpYet) {
            return false;
        }
    }

    /** Our own client must be warm, or the outside clock also counts the classes that the client loads. */
    public static void warmUpClient() throws Exception {
        int port = freePort();
        HttpServer practice = serve(port);
        HttpRequest track = HttpRequest.newBuilder(URI.create("http://127.0.0.1:" + port + "/track")).build();
        for (int i = 0; i < 300; i++) answers(track);
        practice.stop(0);
        answers(track);                                               // refused: this path is warm now too
    }

    public static int freePort() throws IOException {
        try (ServerSocket s = new ServerSocket(0, 1, InetAddress.getLoopbackAddress())) { return s.getLocalPort(); }
    }

    /** The number in a log line, in ms. The log gives seconds. */
    private static double number(List<String> log, String before, String after) {
        String line = log.stream().filter(l -> l.contains(before)).findFirst().orElseThrow();
        String rest = line.substring(line.indexOf(before) + before.length());
        return Double.parseDouble(rest.substring(0, rest.indexOf(after))) * 1000;
    }

    /** The service: one address that answers with the state of a parcel. */
    static HttpServer serve(int port) throws IOException {
        HttpServer server = HttpServer.create(new InetSocketAddress(InetAddress.getLoopbackAddress(), port), 0);
        server.createContext("/track", exchange -> {
            byte[] body = "{\"parcel\":\"PX-1042\",\"status\":\"OUT_FOR_DELIVERY\"}".getBytes(StandardCharsets.UTF_8);
            exchange.getResponseHeaders().add("Content-Type", "application/json");
            exchange.sendResponseHeaders(200, body.length);
            exchange.getResponseBody().write(body);
            exchange.close();
        });
        server.start();
        return server;
    }

    /** The line that a framework prints at the end of its start: the time since the JVM started. */
    static void sayStarted() {
        System.out.println(String.format("started in %.3f s", ManagementFactory.getRuntimeMXBean().getUptime() / 1000.0));
    }
}
