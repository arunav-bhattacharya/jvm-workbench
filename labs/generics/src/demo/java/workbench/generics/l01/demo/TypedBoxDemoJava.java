package workbench.generics.l01.demo;

/** Java twin of TypedBoxDemo.kt: the storeroom of AnyBoxDemoJava, with a label on the box. */
public class TypedBoxDemoJava {

    static class Box<T> {
        T value;
        Box(T value) { this.value = value; }
    }

    // the back room: the label says String, so javac checks each value that goes in
    static void restockTyped(Box<String> box) {
        box.value = "Fuji";
        // box.value = 12;                          // wrong move: remove the two slashes, and run
    }

    // the counter: no cast, because the value of a Box<String> is a String
    static String signForTyped(Box<String> box) {
        return "Today's apple: " + box.value;
    }

    public static void main(String[] args) {
        Box<String> box = new Box<>("Gala");        // diamond: javac infers <String>
        restockTyped(box);
        System.out.println("restockTyped() returned.");
        System.out.println(signForTyped(box));
    }
}
