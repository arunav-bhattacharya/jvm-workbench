package workbench.modernjava.l02.demo;

/** A sealed class that is not abstract is a value too, so its subtypes do not cover it. */
public class ConcreteParent {

    // how many days a renewal adds to a loan
    sealed static class Extension permits FixedDays, SameAgain {}

    static final class FixedDays extends Extension {
        final int days;
        FixedDays(int days) { this.days = days; }
    }

    static final class SameAgain extends Extension {}

    static String extraDays(Extension e, int loanDays) {
        return switch (e) {
            case FixedDays f -> f.days + " days";
            case SameAgain s -> loanDays + " days";
            case Extension plain -> "no rule";              // needed, because new Extension() is possible
        };
    }

    public static void main(String[] args) {
        System.out.println("FixedDays(7):     " + extraDays(new FixedDays(7), 21));
        System.out.println("SameAgain():      " + extraDays(new SameAgain(), 21));
        System.out.println("new Extension():  " + extraDays(new Extension(), 21));
    }
}
