package workbench.generics.l01.demo;

/** Java twin of BoxDemo.kt: one class with one blank, T. */
public class BoxDemoJava {

    static class Box<T> {
        private T value;
        Box(T value) { this.value = value; }
        T get() { return value; }

        /** Puts newValue in and returns the old value. Both have type T. */
        T replace(T newValue) {
            T old = value;
            value = newValue;
            return old;
        }
    }

    public static void main(String[] args) {
        Box<String> variety = new Box<>("Gala");     // diamond: javac infers <String>
        Box<Integer> count = new Box<>(12);
        String old = variety.replace("Fuji");
        System.out.println("variety was " + old + ", now " + variety.get());
        System.out.println("count was " + count.replace(30) + ", now " + count.get());
        // javac sees two types, and the JVM runs one class
        System.out.println("at run time: variety is a " + variety.getClass().getSimpleName()
                + ", count is a " + count.getClass().getSimpleName());

        // Wrong moves. Uncomment ONE at a time, predict the error, then run.
        // count.replace("Fuji");
        // Box<String> wrong = new Box<>(42);
    }
}
