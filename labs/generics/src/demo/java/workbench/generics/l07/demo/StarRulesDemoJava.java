package workbench.generics.l07.demo;

/**
 * The Java twin of StarRulesDemo.kt. The wildcard ? also keeps the bound of the declaration.
 * Fruit, Apple and Lemon are the Kotlin types of StarRulesDemo.kt.
 */
public class StarRulesDemoJava {

    interface Dispenser<T extends Fruit> { T next(); }
    interface Bin<T> { void drop(T item); }
    static final class Box<T> {
        T item;
        Box(T item) { this.item = item; }
    }

    static Fruit peek(Dispenser<?> dispenser) { return dispenser.next(); }   // the bound stays
    static Object peek(Box<?> box) { return box.item; }

    public static void main(String[] args) {
        Dispenser<Apple> apples = () -> new Apple("Gala", 180);
        Bin<Fruit> compost = item -> System.out.println("compost: " + item);
        Box<Integer> box = new Box<>(180);

        System.out.println("peek(dispenser) = " + peek(apples) + ", peek(box) = " + peek(box));

        compost.drop(new Lemon("Eureka", 95));      // through the full type
        Bin<?> someBin = compost;                   // through the ?: only null goes in
        someBin.drop(null);                         // Java allows null here, and Kotlin does not
        Box<?> someBox = box;
        System.out.println("someBox.item = " + someBox.item);

        // Remove the slashes of one line at a time, predict the error, and run.
        // someBin.drop(new Apple("Fuji", 150));   // wrong line 1
        // someBox.item = 150;                     // wrong line 2
        // Apple a = peek(apples);                 // wrong line 3
    }
}
