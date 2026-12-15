package workbench.patterns.l09;

import java.util.ArrayList;
import java.util.List;
import workbench.patterns.l09.ComplaintDeskDemo.Chain;
import workbench.patterns.l09.ComplaintDeskDemo.Complaint;
import workbench.patterns.l09.ComplaintDeskDemo.Handler;
import workbench.patterns.l09.ComplaintDeskDemo.Reply;

/** A later handler throws. Does the complaint get its line in the book? */
public class BookFinallyDemo {
    static final List<String> lines = new ArrayList<>();

    static final Handler plainBook = (c, next) -> {
        Reply r = next.passOn(c);
        lines.add(c.orderNo() + " -> " + r.from());                  // only after a reply
        return r;
    };
    static final Handler safeBook = (c, next) -> {
        String from = "no reply";
        try {
            Reply r = next.passOn(c);
            from = r.from();
            return r;
        } finally {
            lines.add(c.orderNo() + " -> " + from);                  // after a reply, and after an exception
        }
    };
    static final Handler manager = (c, next) -> { throw new IllegalStateException("the cash box is locked"); };

    static void run(String name, Handler book) {
        lines.clear();
        Chain desk = ComplaintDeskDemo.chain(List.of(book, manager), c -> new Reply("head office", "sorted"));
        try {
            desk.passOn(new Complaint("7781", "cracked teapot", 1_800, true));
        } catch (IllegalStateException e) {
            System.out.println(name + lines + ", and the caller gets: " + e.getMessage());
        }
    }

    public static void main(String[] args) {
        run("plain book:   ", plainBook);
        run("with finally: ", safeBook);
    }
}
