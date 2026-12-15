package workbench.patterns.l09;

import java.util.List;
import workbench.patterns.l09.ComplaintDeskDemo.Chain;
import workbench.patterns.l09.ComplaintDeskDemo.Complaint;
import workbench.patterns.l09.ComplaintDeskDemo.Handler;
import workbench.patterns.l09.ComplaintDeskDemo.Reply;

/** A handler that calls next two times: each step after it runs two times too. */
public class RetryDeskDemo {
    static int teapots, calls;

    static final Handler retry = (c, next) -> {
        Reply r = next.passOn(c);
        return r.says().equals("line busy") ? next.passOn(c) : r;    // next is the full rest of the chain
    };
    static final Handler sendTeapot = (c, next) -> {
        teapots++;                                                   // a new teapot goes into the post
        return next.passOn(c);
    };

    static void run(String name, List<Handler> handlers) {
        teapots = 0;
        calls = 0;
        Chain headOffice = c -> new Reply("head office", ++calls == 1 ? "line busy" : "sorted");   // busy for the first call
        Reply r = ComplaintDeskDemo.chain(handlers, headOffice).passOn(new Complaint("7781", "cracked teapot", 1_800, true));
        System.out.println(name + r.from() + " says " + r.says() + ", teapots sent: " + teapots);
    }

    public static void main(String[] args) {
        run("retry first: ", List.of(retry, sendTeapot));
        run("retry last:  ", List.of(sendTeapot, retry));
    }
}
