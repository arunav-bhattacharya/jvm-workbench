package workbench.kotlin.l05.demo;

/** Java twin of ScopeDemo.kt. Java has no context: each call names the logbook, so there is no search and no doubt. */
public class ScopeDemoJava {
    public static void main(String[] args) {
        Logbook front = new NamedLogbook("front desk");
        Logbook back = new NamedLogbook("back room");

        ScopeDemoKt.note(front, "one logbook");
        ScopeDemoKt.note(back, "two levels");
        ScopeDemoKt.note(front, "a receiver is also good");
    }
}
