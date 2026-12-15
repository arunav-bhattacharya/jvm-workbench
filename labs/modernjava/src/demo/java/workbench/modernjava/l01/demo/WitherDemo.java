package workbench.modernjava.l01.demo;

import java.util.ArrayList;
import java.util.List;

/** Java has no copy(): you write each wither by hand, and each one calls the canonical constructor. */
public class WitherDemo {

    record Loan(String memberId, int days, List<String> titles) {
        Loan {
            if (days <= 0) throw new IllegalArgumentException("days must be positive: " + days);
            titles = List.copyOf(titles);
        }

        Loan withDays(int newDays) { return new Loan(memberId, newDays, titles); }
        Loan withTitle(String extra) {
            var more = new ArrayList<>(titles);
            more.add(extra);
            return new Loan(memberId, days, more);
        }
    }

    public static void main(String[] args) {
        Loan first = new Loan("M-1042", 21, List.of("Dune"));
        Loan renewed = first.withDays(35);

        System.out.println("first:    " + first);
        System.out.println("renewed:  " + renewed);
        System.out.println("extended: " + renewed.withTitle("Emma"));
        System.out.println("first and renewed have the same list object: " + (first.titles() == renewed.titles()));
        try {
            first.withDays(-1);
        } catch (IllegalArgumentException e) {
            System.out.println("wither ran the checks: " + e.getMessage());
        }
    }
}
