package workbench.bytecode.l04;

import java.lang.reflect.InvocationHandler;
import java.lang.reflect.Proxy;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Map;

/** A fake seat desk for a test: no class implements the interface, the handler gives the answers. */
public class FakeDeskDemo {
    public interface SeatDesk {
        String hold(String show, String guest);
        String confirm(String holdId);
        default String holdAndConfirm(String show, String guest) { return confirm(hold(show, guest)); }
    }

    static SeatDesk fakeDesk(Map<String, Object> answers, List<String> calls) {
        InvocationHandler h = (proxy, m, args) -> {
            if (m.getDeclaringClass() == Object.class) {                       // 1. the three Object methods
                return switch (m.getName()) {
                    case "equals" -> proxy == args[0];
                    case "hashCode" -> System.identityHashCode(proxy);
                    default -> "FakeDesk" + answers.keySet();
                };
            }
            if (m.isDefault()) {                                               // 2. the body of the interface
                return InvocationHandler.invokeDefault(proxy, m, args);
            }
            calls.add(m.getName() + Arrays.toString(args));                    // 3. write it down, and answer
            if (!answers.containsKey(m.getName())) throw new UnsupportedOperationException(m.getName());
            return answers.get(m.getName());
        };
        return (SeatDesk) Proxy.newProxyInstance(SeatDesk.class.getClassLoader(), new Class<?>[]{SeatDesk.class}, h);
    }

    public static void main(String[] args) {
        List<String> calls = new ArrayList<>();
        SeatDesk desk = fakeDesk(Map.of("hold", "hold-hamlet", "confirm", "confirmed hold-hamlet"), calls);
        System.out.println(desk.holdAndConfirm("Hamlet", "ana"));
        System.out.println(calls);

        SeatDesk wrong = fakeDesk(Map.of("hold", 12), new ArrayList<>());
        try {
            String id = wrong.hold("Hamlet", "ana");
            System.out.println(id);
        } catch (ClassCastException e) {
            System.out.println("ClassCastException in " + e.getStackTrace()[0].getClassName());
        }
        try {
            wrong.confirm("hold-hamlet");
        } catch (UnsupportedOperationException e) {
            System.out.println("no answer for: " + e.getMessage());
        }
    }
}
