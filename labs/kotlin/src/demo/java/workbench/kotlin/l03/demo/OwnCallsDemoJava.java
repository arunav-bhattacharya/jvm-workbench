package workbench.kotlin.l03.demo;

import java.util.List;

/** Java twin of OwnCallsDemo.kt: the forwarding by hand gives the same result as `by`. */
public class OwnCallsDemoJava {
    static final class CountingDeskJava implements PrintDesk {
        private final PrintDesk inner;
        int count = 0;

        CountingDeskJava(PrintDesk inner) { this.inner = inner; }

        @Override public void printOne(String document) { count++; inner.printOne(document); }
        @Override public void printAll(List<String> documents) { inner.printAll(documents); }   // by hand
    }

    static final class CountingSubclassJava extends LaserDesk {
        int count = 0;

        @Override public void printOne(String document) { count++; super.printOne(document); }
    }

    public static void main(String[] args) {
        List<String> three = List.of("flyer.pdf", "poster.pdf", "menu.pdf");
        CountingDeskJava wrapper = new CountingDeskJava(new LaserDesk());
        CountingSubclassJava subclass = new CountingSubclassJava();
        wrapper.printAll(three);
        subclass.printAll(three);
        System.out.println("wrapper:     3 documents, count = " + wrapper.count);
        System.out.println("inheritance: 3 documents, count = " + subclass.count);
    }
}
