package workbench.memory.l07;

import workbench.memory.Jvm;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/** The thumbnail cache with a limit of 1,000 entries, next to the one of LeakDemo. How much memory does each one keep alive? */
public class CacheLimitDemo {
    static Map<String, LeakDemo.CachedThumbnail> lru(int maxEntries) {
        return new LinkedHashMap<>(16, 0.75f, true) {                          // true: get() moves an entry to the end
            @Override
            protected boolean removeEldestEntry(Map.Entry<String, LeakDemo.CachedThumbnail> eldest) {
                return size() > maxEntries;                                    // the first entry is the one that nobody used for the longest time
            }
        };
    }

    public static void main(String[] args) throws Exception {
        if (args.length == 0) {
            Map<Integer, String> small = new LinkedHashMap<>(16, 0.75f, true) {
                @Override
                protected boolean removeEldestEntry(Map.Entry<Integer, String> eldest) { return size() > 3; }
            };
            for (int id = 1; id <= 3; id++) small.put(id, "thumbnail");
            System.out.println("put 1, 2, 3:  " + small.keySet());
            small.get(1);
            System.out.println("then get 1:   " + small.keySet());
            small.put(4, "thumbnail");
            System.out.println("then put 4:   " + small.keySet());
            for (String uploads : List.of("20000", "100000")) Jvm.run(List.of("-Xmx512m"), CacheLimitDemo.class.getName(), uploads);
            return;
        }
        int uploads = Integer.parseInt(args[0]);
        LeakDemo.liveBytes();                                                  // the first call loads its own classes
        long start = LeakDemo.liveBytes();
        Map<String, LeakDemo.CachedThumbnail> cache = lru(1_000);
        for (int i = 0; i < uploads; i++) {
            String id = UUID.randomUUID().toString();
            cache.computeIfAbsent(id, key -> new LeakDemo.CachedThumbnail(key, System.currentTimeMillis(), LeakDemo.FORMATS.get(0), new byte[2_048]));
        }
        long limited = LeakDemo.liveBytes() - start;
        for (int i = 0; i < uploads; i++) LeakDemo.handle(UUID.randomUUID().toString());
        long noLimit = LeakDemo.liveBytes() - start - limited;
        System.out.printf("%,7d uploads: %5.1f MB with a limit of %,d entries, %5.1f MB with no limit%n", uploads, limited / 1e6, cache.size(), noLimit / 1e6);
    }
}
