package workbench.bytecode.l01;

/** A new object initializes an interface only when the interface has a default method. */
public class InterfaceInitDemo {
    static int trace(String name) { System.out.println("    " + name + ".<clinit>"); return 1; }

    interface WithDefault { int X = trace("WithDefault"); default void hello() {} }
    interface NoDefault { int Y = trace("NoDefault"); }
    static class Impl implements WithDefault, NoDefault { static int z = trace("Impl"); }

    public static void main(String[] args) {
        System.out.println("new Impl()");
        new Impl();
        System.out.println("read NoDefault.Y");
        int y = NoDefault.Y;
    }
}
