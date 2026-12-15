package workbench.memory.l01;

import org.openjdk.jol.info.GraphLayout;
import workbench.memory.Jvm;

import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.UUID;

/**
 * A map from upload id to thumbnail size, with 1,000,000 entries: the bytes of all its objects, for two types of key.
 * With JVM flags as arguments, for example -Pargs=-XX:+UseCompactObjectHeaders, it runs again in a child JVM.
 */
public class MapFootprintDemo {
    static final int ENTRIES = 1_000_000;

    static <K> void show(String name, Map<K, Long> done) {
        GraphLayout all = GraphLayout.parseInstance(done);               // visits each object that the map can reach
        System.out.printf("%-12s %,10d objects %,12d bytes %6.1f per entry%n", name, all.totalCount(), all.totalSize(),
                (double) all.totalSize() / done.size());
    }

    public static void main(String[] args) {
        if (args.length > 0) {
            Jvm.run(Arrays.asList(args), MapFootprintDemo.class.getName());
            return;
        }
        System.setProperty("jol.skipHotspotSAAttach", "true");           // see LayoutDemo
        Random random = new Random(1);
        List<UUID> ids = random.longs(ENTRIES).mapToObj(n -> new UUID(n, random.nextLong())).toList();

        Map<String, Long> byText = new HashMap<>();
        for (UUID id : ids) byText.put(id.toString(), 10_000L + random.nextInt(50_000));
        show("String keys", byText);

        Map<UUID, Long> byUuid = new HashMap<>();
        for (UUID id : ids) byUuid.put(id, 10_000L + random.nextInt(50_000));
        show("UUID keys", byUuid);
    }
}
