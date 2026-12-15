package workbench.modernjava.l01.demo;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/** A record is only as fixed as its components: a list that changes also changes the hashCode of the record. */
public class ShallowDemo {

    // a crate of books on its way to a branch library
    record Crate(String branch, List<String> titles) {}

    record SafeCrate(String branch, List<String> titles) {
        SafeCrate { titles = List.copyOf(titles); }               // an unmodifiable copy of the caller's list
    }

    public static void main(String[] args) {
        List<String> titles = new ArrayList<>(List.of("Dune", "Emma"));
        Crate crate = new Crate("NORTH", titles);
        Set<Crate> sent = new HashSet<>(Set.of(crate));
        int before = crate.hashCode();
        System.out.println("bucket before:      " + bucket(crate) + ", sent.contains: " + sent.contains(crate));

        titles.add("Ulysses");                                    // someone uses the list again

        System.out.println("crate now:          " + crate);
        System.out.println("hashCode changed:   " + (before != crate.hashCode()));
        System.out.println("bucket after:       " + bucket(crate) + ", sent.contains: " + sent.contains(crate));
        System.out.println("size of the set:    " + sent.size());

        List<String> titles2 = new ArrayList<>(List.of("Dune", "Emma"));
        SafeCrate safe = new SafeCrate("SOUTH", titles2);
        titles2.add("Ulysses");
        System.out.println("safe crate:         " + safe);
    }

    // the bucket that a HashSet with 16 buckets uses (the same calculation as java.util.HashMap)
    static int bucket(Object o) {
        int h = o.hashCode();
        return (h ^ (h >>> 16)) & 15;
    }
}
