package workbench.bytecode.l03;

/** A switch over the types of a sealed interface. One case is a record, and one is the constant of an enum. */
public class SwitchDemo {
    sealed interface Step permits Light, House {}
    record Light(int seconds) implements Step {}
    enum House implements Step { OPEN }

    static String say(Step step) {
        return switch (step) {
            case Light l -> "light at " + l.seconds() + " s";
            case House.OPEN -> "open the doors";
        };
    }

    public static void main(String[] args) {
        System.out.println(say(new Light(90)));
        System.out.println(say(House.OPEN));
    }
}
