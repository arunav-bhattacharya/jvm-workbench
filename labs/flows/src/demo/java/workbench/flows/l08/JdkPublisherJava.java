package workbench.flows.l08;

import com.sun.net.httpserver.HttpServer;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse.BodyHandlers;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.Flow;
import org.reactivestreams.FlowAdapters;
import reactor.core.publisher.Flux;

// Java equivalent: the JDK publisher becomes a Flux, with the same FlowAdapters.
public class JdkPublisherJava {

    static String text(List<ByteBuffer> chunks) {
        StringBuilder sb = new StringBuilder();
        for (ByteBuffer b : chunks) sb.append(StandardCharsets.UTF_8.decode(b));
        return sb.toString().trim();
    }

    public static void main(String[] args) throws Exception {
        System.out.println("== 1. a JDK publisher with 150 items, read as a Flux");
        List<String> requests = new ArrayList<>();
        Flow.Publisher<Integer> jdkPublisher = FlowAdapters.toFlowPublisher(
                Flux.range(1, 150).doOnRequest(n -> requests.add(n == Long.MAX_VALUE ? "MAX" : Long.toString(n))));
        List<Integer> items = Flux.from(FlowAdapters.toPublisher(jdkPublisher)).collectList().block();
        System.out.println("  items=" + items.size() + ", requests=" + requests);

        System.out.println("== 2. the body of an HTTP response as a Flux (REAL time, your numbers differ)");
        HttpServer server = SlowPlates.start();
        try (HttpClient client = HttpClient.newHttpClient()) {
            HttpRequest request = HttpRequest.newBuilder(URI.create("http://127.0.0.1:" + server.getAddress().getPort() + "/plates")).build();
            var response = client.sendAsync(request, BodyHandlers.ofPublisher()).join();
            long t0 = System.nanoTime();
            List<String> lines = Flux.from(FlowAdapters.toPublisher(response.body()))
                    .map(chunks -> text(chunks) + " at " + (System.nanoTime() - t0) / 1_000_000 + " ms")
                    .collectList().block();
            System.out.println("  status=" + response.statusCode());
            lines.forEach(line -> System.out.println("  " + line));
        }
        server.stop(0);
    }
}
