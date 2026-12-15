package workbench.startup.l01.demo;

import java.net.URI;
import java.net.http.HttpRequest;
import java.nio.file.Path;
import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;

/**
 * Starts the service with a log of its class loads, and waits until it is ready and quiet. Then it sends five requests,
 * and shows for each one the time and the number of classes that the service loaded for it.
 */
public class FirstRequestCostDemo {
    public static void main(String[] args) throws Exception {
        FirstRequestTimer.warmUpClient();
        int port = FirstRequestTimer.freePort();
        Process service = new ProcessBuilder(Path.of(System.getProperty("java.home"), "bin", "java").toString(), "-Xlog:class+load",
                "-cp", System.getProperty("java.class.path"), FirstRequestTimer.class.getName(), "--serve", "" + port)
                .redirectErrorStream(true).start();
        List<String> log = new CopyOnWriteArrayList<>();
        Thread.ofPlatform().daemon().start(() -> service.inputReader().lines().filter(l -> l.contains(" source: ")).forEach(log::add));
        Thread.sleep(1500);                                           // the service is ready, and nothing more loads

        HttpRequest track = HttpRequest.newBuilder(URI.create("http://127.0.0.1:" + port + "/track")).build();
        System.out.printf("ready: %,d classes loaded, and no request yet%n", log.size());
        for (int i = 1; i <= 5; i++) {
            int before = log.size();
            long t0 = System.nanoTime();
            FirstRequestTimer.answers(track);
            double ms = (System.nanoTime() - t0) / 1e6;
            Thread.sleep(200);                                        // the last lines of the log arrive
            System.out.printf("request %d: %5.1f ms, %4d more classes%n", i, ms, log.size() - before);
        }
        service.destroy();
    }
}
