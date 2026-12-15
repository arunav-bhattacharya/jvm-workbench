package workbench.bytecode.l04;

import java.lang.reflect.InvocationHandler;
import java.lang.reflect.Modifier;
import java.lang.reflect.Proxy;

/** Where does the class of a proxy go, and what does Proxy refuse? */
public class ProxyRulesDemo {
    public interface Desk { String name(); }
    public interface Stand { String name(); }                    // the same method as in Desk
    interface BackStage { String name(); }                       // not public
    public static class Actor { public String name() { return "actor"; } }

    static final InvocationHandler H = (proxy, m, args) -> m.getDeclaringClass().getSimpleName();

    static Object make(ClassLoader loader, Class<?>... types) { return Proxy.newProxyInstance(loader, types, H); }

    static void place(String name, Object proxy) {
        Class<?> c = proxy.getClass();
        System.out.println(name + ": " + Modifier.toString(c.getModifiers()) + " " + c.getName() + ", module " + c.getModule().getName());
    }

    interface Try { Object run() throws Exception; }
    static void refuse(String name, Try t) {
        try {
            System.out.println(name + ": " + t.run());
        } catch (Exception e) {
            System.out.println(name + ": " + e.getClass().getSimpleName() + ": " + e.getMessage());
        }
    }

    public static void main(String[] args) {
        ClassLoader app = ProxyRulesDemo.class.getClassLoader();
        place("public interface", make(app, Desk.class));
        place("not public", make(app, BackStage.class));
        place("Runnable, bootstrap loader", make(null, Runnable.class));

        Object both = make(app, Desk.class, Stand.class);
        System.out.println("one method in two interfaces: ((Stand) both).name() gives the Method of " + ((Stand) both).name());

        refuse("a class", () -> make(app, Actor.class));
        refuse("an interface two times", () -> make(app, Desk.class, Desk.class));
        refuse("the wrong loader", () -> make(null, Desk.class));
        refuse("the constructor", () -> both.getClass().getConstructor(InvocationHandler.class).newInstance(H).getClass().getName());
    }
}
