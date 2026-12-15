package workbench.modernjava.l02.demo;

import java.util.List;

/** The worked example: the events of the self-service machine, with an open type and with a sealed type. */
public class MachineEvents {

    interface OpenEvent {}                                           // any class can implement it
    record OldCheckedOut(String memberId, String isbn) implements OpenEvent {}
    record OldCheckedIn(String isbn) implements OpenEvent {}
    record OldRenewed(String memberId, String isbn, int extraDays) implements OpenEvent {}   // came later

    static String handleOld(OpenEvent e) {
        if (e instanceof OldCheckedOut c) return "lend " + c.isbn() + " to " + c.memberId();
        else if (e instanceof OldCheckedIn c) return "take back " + c.isbn();
        else throw new IllegalArgumentException("unknown event " + e);                       // a renewal comes here
    }

    /**
     * Each event that the self-service machine sends. It is sealed because a handler must handle each one.
     * New events will come. Then your switch does not compile: handle the new case.
     */
    sealed interface MachineEvent permits CheckedOut, CheckedIn, Renewed {}
    record CheckedOut(String memberId, String isbn) implements MachineEvent {}
    record CheckedIn(String isbn) implements MachineEvent {}
    record Renewed(String memberId, String isbn, int extraDays) implements MachineEvent {}

    static String handle(MachineEvent e) {
        return switch (e) {                                          // no default
            case CheckedOut c -> "lend " + c.isbn() + " to " + c.memberId();
            case CheckedIn c -> "take back " + c.isbn();
            case Renewed r -> "add " + r.extraDays() + " days for " + r.memberId();
        };
    }

    public static void main(String[] args) {
        for (OpenEvent e : List.of(new OldCheckedOut("M-1042", "0441013597"), new OldCheckedIn("0441013597"), new OldRenewed("M-1042", "0441013597", 14))) {
            try { System.out.println("open:   " + handleOld(e)); } catch (IllegalArgumentException x) { System.out.println("open:   " + x.getMessage()); }
        }
        for (MachineEvent e : List.of(new CheckedOut("M-1042", "0441013597"), new CheckedIn("0441013597"), new Renewed("M-1042", "0441013597", 14))) {
            System.out.println("sealed: " + handle(e));
        }
    }
}
