package workbench.generics.l10.demo;

/** The Java twin of AliasDemo.kt. Java has no alias. A record is a type of its own. */
public class AliasDemoJava {

    record CrateId(String value) {}

    static String findByName(String name) { return "crate " + name; }
    static String findById(CrateId id) { return "crate " + id.value(); }

    public static void main(String[] args) {
        String supplier = "Orchard Hill";
        System.out.println(findByName(supplier));          // it compiles, and it is a mistake
        System.out.println(findById(new CrateId("C-7")));

        // Wrong line. Remove the slashes, predict the error, and run.
        // System.out.println(findById(supplier));
    }
}
