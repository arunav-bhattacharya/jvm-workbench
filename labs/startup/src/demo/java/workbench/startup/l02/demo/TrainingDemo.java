package workbench.startup.l02.demo;

import workbench.startup.l01.demo.FirstRequestTimer;

import java.nio.file.Path;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Makes two AOT caches for the parcel service (JDK 25). The first training run only starts and stops the service.
 * The second one also sends requests. Then it compares the first request of a new start.
 */
public class TrainingDemo {
    public static void main(String[] args) throws Exception {
        Path jar = ServiceArchiveDemo.serviceJar();
        Path start = jar.resolveSibling("start-only.aot"), real = jar.resolveSibling("with-requests.aot");
        FirstRequestTimer.warmUpClient();
        ServiceArchiveDemo.train(jar, "-XX:AOTCacheOutput=" + start, 0);
        ServiceArchiveDemo.train(jar, "-XX:AOTCacheOutput=" + real, 2);

        Map<String, List<String>> setups = new LinkedHashMap<>();
        setups.put("no AOT cache", List.of());
        setups.put("trained: start and stop", List.of("-XX:AOTCache=" + start));
        setups.put("trained: with requests", List.of("-XX:AOTCache=" + real));
        ServiceArchiveDemo.measure(jar, setups);
    }
}
