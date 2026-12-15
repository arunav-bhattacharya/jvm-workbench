package workbench.patterns.l09;

/** A label with a default: a new state gets the wrong label, and the build says nothing. */
public class DefaultLabelDemo {
    sealed interface State permits Requested, Approved, Binned, OnHold {}
    record Requested(String id) implements State {}
    record Approved(String id) implements State {}
    record Binned(String id) implements State {}
    record OnHold(String id) implements State {}             // the new state: nobody changed the label

    static String label(State s) {
        return switch (s) {
            case Requested r -> "waiting for approval";
            case Approved a -> "approved";
            default -> "binned";                             // correct until OnHold came
        };
    }

    public static void main(String[] args) {
        System.out.println("rt-31: " + label(new Binned("rt-31")));
        System.out.println("rt-33: " + label(new OnHold("rt-33")));
    }
}
