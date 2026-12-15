package workbench.functional.l02.demo;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.atomic.LongAdder;
import java.util.stream.IntStream;

/** Java twin of ImportRecipes.kt: one shared box, own counts, and a LongAdder. */
public class ImportRecipesJava {

    /** A fake recipe book. It saves each recipe, and refuses each recipe with the number 0 at its end. */
    static boolean save(int recipe) { return recipe % 10 != 0; }

    static List<List<Integer>> chunks(List<Integer> all, int size) {
        List<List<Integer>> parts = new ArrayList<>();
        for (int i = 0; i < all.size(); i += size) parts.add(all.subList(i, Math.min(i + size, all.size())));
        return parts;
    }

    /** The bug: each task adds to one shared box. The box is an array that the programmer wrote. */
    static int importShared(List<Integer> recipes, ExecutorService pool) throws Exception {
        int[] saved = {0};
        List<Future<?>> tasks = new ArrayList<>();
        for (List<Integer> chunk : chunks(recipes, 50_000)) {
            tasks.add(pool.submit(() -> { for (int r : chunk) if (save(r)) saved[0] += 1; }));
        }
        for (Future<?> f : tasks) f.get();
        return saved[0];
    }

    /** The fix: each task returns its own count, and the calling thread adds the counts. */
    static int importAll(List<Integer> recipes, ExecutorService pool) throws Exception {
        List<Future<Integer>> tasks = new ArrayList<>();
        for (List<Integer> chunk : chunks(recipes, 50_000)) {
            tasks.add(pool.submit(() -> {
                int mine = 0;
                for (int r : chunk) if (save(r)) mine++;
                return mine;
            }));
        }
        int total = 0;
        for (Future<Integer> f : tasks) total += f.get();
        return total;
    }

    /** When a progress bar must read the number during the import, share a LongAdder. */
    static void importWithProgress(List<Integer> recipes, ExecutorService pool, LongAdder savedSoFar) throws Exception {
        List<Future<?>> tasks = new ArrayList<>();
        for (List<Integer> chunk : chunks(recipes, 50_000)) {
            tasks.add(pool.submit(() -> { for (int r : chunk) if (save(r)) savedSoFar.increment(); }));
        }
        for (Future<?> f : tasks) f.get();
    }

    public static void main(String[] args) throws Exception {
        ExecutorService pool = Executors.newFixedThreadPool(4);
        List<Integer> recipes = IntStream.range(0, 1_000_000).boxed().toList();
        List<Integer> shared = new ArrayList<>();
        List<Integer> own = new ArrayList<>();
        for (int i = 0; i < 5; i++) shared.add(importShared(recipes, pool));
        for (int i = 0; i < 5; i++) own.add(importAll(recipes, pool));
        System.out.println("correct count:  900000");
        System.out.println("one shared box: " + shared);
        System.out.println("own counts:     " + own);
        LongAdder progress = new LongAdder();
        importWithProgress(recipes, pool, progress);
        System.out.println("LongAdder:      " + progress.sum());
        pool.shutdown();
    }
}
