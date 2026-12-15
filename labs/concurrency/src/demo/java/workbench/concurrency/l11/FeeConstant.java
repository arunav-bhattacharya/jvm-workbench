package workbench.concurrency.l11;

/**
 * A delivery fee of 300 cents in a static final field. Three orders of 1,000 cents each add the fee.
 * MutableMoney.add changes the object. Money.add returns a new object.
 */
public class FeeConstant {
    static class MutableMoney {
        private long cents;
        MutableMoney(long cents) { this.cents = cents; }
        MutableMoney add(MutableMoney other) {       // changes this object, and returns it
            this.cents += other.cents;
            return this;
        }
        long cents() { return cents; }
    }

    record Money(long cents) {                       // the field is final
        Money add(Money other) {                     // a new object for each result
            return new Money(cents + other.cents);
        }
    }

    static final MutableMoney MUTABLE_FEE = new MutableMoney(300);   // final: the reference cannot change
    static final Money FEE = new Money(300);

    public static void main(String[] args) {
        for (int order = 1; order <= 3; order++) {
            long total = MUTABLE_FEE.add(new MutableMoney(1_000)).cents();
            System.out.printf("mutable class, order %d: total %,d   fee now %,d%n", order, total, MUTABLE_FEE.cents());
        }
        for (int order = 1; order <= 3; order++) {
            long total = FEE.add(new Money(1_000)).cents();
            System.out.printf("record,        order %d: total %,d   fee now %,d%n", order, total, FEE.cents());
        }
    }
}
