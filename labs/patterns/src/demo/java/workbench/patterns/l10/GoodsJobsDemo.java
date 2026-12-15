package workbench.patterns.l10;

import java.util.List;

/** The worked example: goods with gift paper, and one function for each job. No visitor, and no accept. */
public class GoodsJobsDemo {
    sealed interface Goods permits Item, Fresh, Box, Gift {}
    record Item(String name, long cents) implements Goods {}
    record Fresh(String name, long cents, int daysLeft) implements Goods {}
    record Box(List<Goods> contents) implements Goods {}
    record Gift(Goods inside, String paper) implements Goods {}      // the new kind: gift paper around other goods

    static long price(Goods g) {
        return switch (g) {
            case Item i -> i.cents();
            case Fresh f when f.daysLeft() == 0 -> f.cents() / 2;
            case Fresh f -> f.cents();
            case Box(var contents) -> contents.stream().mapToLong(GoodsJobsDemo::price).sum();
            case Gift(Fresh f, var paper) -> price(f);               // the paper for fresh food is free
            case Gift(var inside, var paper) -> price(inside) + 150;
        };
    }

    static String label(Goods g) {
        return switch (g) {
            case Item i -> i.name();
            case Fresh f -> f.name() + " (" + f.daysLeft() + " days left)";
            case Box(var contents) -> "box of " + contents.size();
            case Gift(var inside, var paper) -> label(inside) + " in " + paper + " paper";
        };
    }

    static int count(Goods g) {                                      // a new job: one new function
        return switch (g) {
            case Item i -> 1;
            case Fresh f -> 1;
            case Box(var contents) -> contents.stream().mapToInt(GoodsJobsDemo::count).sum();
            case Gift(var inside, var paper) -> count(inside);
        };
    }

    public static void main(String[] args) {
        Goods jam = new Gift(new Item("jam", 300), "red");
        Goods milk = new Gift(new Fresh("milk", 120, 2), "blue");
        Goods box = new Box(List.of(jam, milk));
        for (Goods g : List.of(jam, milk, box)) System.out.println(label(g) + ": " + price(g) + " cents, things: " + count(g));
    }
}
