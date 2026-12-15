package workbench.bytecode.l02;

import java.util.Arrays;
import java.util.List;

/** Reads a cast list and hires each actor through the Kotlin class Actor. One row has no name. */
public class ImportCast {
    record Row(String name, int scenes) {}

    public static void main(String[] args) {
        List<Row> rows = Arrays.asList(new Row("ana", 3), new Row(null, 1));
        rows.forEach(r -> {
            Actor a = Actor.hire(r.name());
            System.out.println("hired " + a.getName());
        });
    }
}
