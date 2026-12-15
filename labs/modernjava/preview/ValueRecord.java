// NOT IN JDK 25, 26 OR 27: value classes are a preview feature of JDK 28 (JEP 401).
// Run from labs/modernjava, with JDK 25, to see that it does not compile:
//   java --enable-preview --source 25 preview/ValueRecord.java
// With an early-access build of JDK 28, use --source 28. This file was not tested with JDK 28.

value record Spot(short floor, short row) {}

public class ValueRecord {
    public static void main(String[] args) {
        Spot a = new Spot((short) 2, (short) 14), b = new Spot((short) 2, (short) 14);
        System.out.println("a == b: " + (a == b));
    }
}
