package workbench.patterns.l10;

import java.util.ArrayList;
import java.util.ConcurrentModificationException;
import java.util.Iterator;
import java.util.List;

/** An iterator knows about its own remove, and not about a change of the list. */
public class RemoveInWalkDemo {
    public static void main(String[] args) {
        List<String> shelf = new ArrayList<>(List.of("tea", "jam", "milk"));
        Iterator<String> walk = shelf.iterator();
        while (walk.hasNext()) if (walk.next().equals("tea")) walk.remove();       // through the iterator
        System.out.println("through the iterator: " + shelf);

        List<String> second = new ArrayList<>(List.of("tea", "jam", "milk"));
        try {
            for (String item : second) if (item.equals("tea")) second.remove(item); // through the list
            System.out.println("through the list: " + second);
        } catch (ConcurrentModificationException e) {
            System.out.println("through the list: " + e.getClass().getSimpleName());
        }
    }
}
