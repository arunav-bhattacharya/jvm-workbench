// Java equivalent of StateFlowConflation.kt with Reactor: a sink that replays its latest value,
// distinctUntilChanged for the equality rule, and onBackpressureLatest so a slow subscriber only
// gets the newest value. StateFlow does all three by itself.
// With the argument "class", the menu is a plain class with no equals.
package workbench.coroutines.l08;

import reactor.core.Disposable;
import reactor.core.publisher.Sinks;
import reactor.core.scheduler.Schedulers;

public class StateFlowConflationJava {
    interface Soup { String soup(); }
    record Menu(String soup) implements Soup {}                  // two menus with the same soup are equal
    static final class PlainMenu implements Soup {               // no equals: a menu is equal to itself only
        private final String soup;
        PlainMenu(String soup) { this.soup = soup; }
        public String soup() { return soup; }
    }
    static boolean plain;
    static Soup menu(String soup) { return plain ? new PlainMenu(soup) : new Menu(soup); }

    public static void main(String[] args) throws InterruptedException {
        plain = args.length > 0 && args[0].equals("class");
        System.out.println(plain ? "the menu is a plain class" : "the menu is a record");
        Sinks.Many<Soup> board = Sinks.many().replay().latestOrDefault(menu("tomato"));
        Disposable hall = board.asFlux()
            .distinctUntilChanged()
            .onBackpressureLatest()
            .publishOn(Schedulers.single(), 1)   // request one value at a time
            .subscribe(menu -> {
                System.out.println("the board in the hall shows " + menu.soup() + " soup");
                sleep(100); // to write the menu on the board is slow
            });
        Thread.sleep(20);
        // the cook sets three menus while the helper writes the first one
        board.tryEmitNext(menu("leek"));
        board.tryEmitNext(menu("pea"));
        board.tryEmitNext(menu("onion"));
        Thread.sleep(250);
        System.out.println("the cook sets onion again (a new object, the same soup)");
        board.tryEmitNext(menu("onion"));
        Thread.sleep(150);
        hall.dispose();
    }

    static void sleep(long ms) { try { Thread.sleep(ms); } catch (InterruptedException e) { Thread.currentThread().interrupt(); } }
}
