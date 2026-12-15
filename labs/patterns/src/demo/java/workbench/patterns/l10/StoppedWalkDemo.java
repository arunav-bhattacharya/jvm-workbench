package workbench.patterns.l10;

import java.util.Collections;
import java.util.Iterator;
import java.util.List;
import java.util.NoSuchElementException;
import workbench.patterns.l10.PagingDemoJava.StockPage;

/** Each walk starts again, and a walk that stops early never gets to its last line. */
public class StoppedWalkDemo {
    static int pagesSent;

    static StockPage fetch(int cursor) {
        pagesSent++;
        return PagingDemoJava.PAGES.get(cursor);
    }

    /** The iterator opens the connection for itself, and closes it after the last page. */
    static Iterator<String> stock() {
        return new Iterator<>() {
            private Iterator<String> current = Collections.emptyIterator();
            private Integer cursor = 0;
            private boolean open;

            @Override public boolean hasNext() {
                if (!open && cursor != null) { open = true; System.out.println("  connection: open"); }
                while (!current.hasNext() && cursor != null) {
                    StockPage page = fetch(cursor);
                    current = page.items().iterator();
                    cursor = page.next();
                }
                if (open && !current.hasNext()) { open = false; System.out.println("  connection: closed"); }
                return current.hasNext();
            }

            @Override public String next() {
                if (!hasNext()) throw new NoSuchElementException();
                return current.next();
            }
        };
    }

    record Connection() implements AutoCloseable {
        Connection { System.out.println("  connection: open"); }
        @Override public void close() { System.out.println("  connection: closed"); }
    }

    public static void main(String[] args) {
        Iterable<String> shelf = StoppedWalkDemo::stock;             // each loop asks for a new iterator
        int count = 0;
        for (String item : shelf) count++;
        System.out.println("count: " + count + ", pages sent: " + pagesSent);
        for (String item : shelf) count--;
        System.out.println("a second walk, pages sent: " + pagesSent);
        for (String item : shelf) {
            System.out.println("first: " + item);
            break;                                                   // the walk stops here
        }
        try (Connection c = new Connection()) {                      // the caller opens it, so the caller closes it
            System.out.println("first: " + PagingDemoJava.take(PagingDemoJava.stock(StoppedWalkDemo::fetch), 1));
        }
    }
}
