package workbench.kotlin.l04.demo;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;

/** Java twin of ParcelDemo.kt: the same builder in Java. The block gets the builder as a parameter, and each line names it. */
public class ParcelDemoJava {
    static final int LIMIT_GRAMS = 2000;

    record ItemJava(String name, int grams) {}

    record ParcelJava(String id, String note, List<ItemJava> items) {}

    static final class ParcelBuilderJava {
        private final String id;
        private String note = "";
        private final List<ItemJava> items = new ArrayList<>();

        ParcelBuilderJava(String id) { this.id = id; }

        void note(String note) { this.note = note; }

        void item(String name, int grams) {
            if (grams <= 0) throw new IllegalArgumentException(name + " has " + grams + " g");        // one value: check it here
            items.add(new ItemJava(name, grams));
        }

        ParcelJava build() {
            int total = items.stream().mapToInt(ItemJava::grams).sum();
            if (total > LIMIT_GRAMS)                                                                  // all values: check here
                throw new IllegalArgumentException("parcel " + id + " has " + total + " g, and the limit is " + LIMIT_GRAMS + " g");
            return new ParcelJava(id, note, List.copyOf(items));
        }
    }

    /** The entry method: make a builder, give it to the block, and build. */
    static ParcelJava parcel(String id, Consumer<ParcelBuilderJava> block) {
        ParcelBuilderJava b = new ParcelBuilderJava(id);
        block.accept(b);
        return b.build();
    }

    /** Java has no extension functions. The new word is a static method that gets the builder. */
    static void fragile(ParcelBuilderJava b, String name, int grams) {
        b.item(name, grams);
        b.item("paper for " + name, grams / 10);
    }

    public static void main(String[] args) {
        ParcelJava menus = parcel("P-17", b -> {
            b.note("ring the bell");
            b.item("menus", 900);
            b.item("flyers", 600);
        });
        System.out.println(menus);

        try { parcel("P-18", b -> b.item("menus", -900)); } catch (IllegalArgumentException e) { System.out.println("in the block: " + e.getMessage()); }
        try { parcel("P-19", b -> { b.item("menus", 900); b.item("posters", 1400); }); } catch (IllegalArgumentException e) { System.out.println("in build():  " + e.getMessage()); }

        System.out.println(parcel("P-20", b -> fragile(b, "glass frame", 800)).items());
    }
}
