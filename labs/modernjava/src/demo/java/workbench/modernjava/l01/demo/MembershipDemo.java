package workbench.modernjava.l01.demo;

import java.util.ArrayList;
import java.util.List;
import java.util.Objects;

/** The worked example: a form with setters becomes a record that checks itself. */
public class MembershipDemo {

    static class OldForm {
        private String name;
        private String phone;
        private List<String> branches = new ArrayList<>();

        public void setName(String name) { this.name = name; }
        public void setPhone(String phone) { this.phone = phone; }
        public List<String> getBranches() { return branches; }    // gives out the live list
        @Override public String toString() { return "OldForm[name=" + name + ", branches=" + branches + "]"; }
    }

    record Phone(String digits) {
        Phone {
            digits = digits.replace(" ", "");
            if (!digits.matches("[0-9]{7,15}")) throw new IllegalArgumentException("a phone number has 7 to 15 digits");
        }
    }

    record Form(String name, Phone phone, List<String> branches) {
        Form {
            Objects.requireNonNull(phone, "phone");                              // 1. reject
            if (name.isBlank()) throw new IllegalArgumentException("blank name");
            branches = List.copyOf(branches);                                    // 2. copy
            if (branches.isEmpty()) throw new IllegalArgumentException("no home branch");
        }

        Form withPhone(Phone newPhone) {                                         // 3. one wither
            return new Form(name, newPhone, branches);
        }
    }

    public static void main(String[] args) {
        OldForm old = new OldForm();
        old.setName("Ada");
        old.getBranches().add("NORTH");
        System.out.println("checked: " + old);
        old.setName("  ");                                        // after the check, and nobody sees it
        old.getBranches().clear();
        System.out.println("later:   " + old);

        Form form = new Form("Ada", new Phone("0161 496 0123"), List.of("NORTH"));
        System.out.println("form:    " + form);
        System.out.println("changed: " + form.withPhone(new Phone("0161 496 0999")));
        try { new Form("  ", form.phone(), form.branches()); } catch (IllegalArgumentException e) { System.out.println("IAE:     " + e.getMessage()); }
        try { form.branches().clear(); } catch (UnsupportedOperationException e) { System.out.println("clear(): " + e); }
    }
}
