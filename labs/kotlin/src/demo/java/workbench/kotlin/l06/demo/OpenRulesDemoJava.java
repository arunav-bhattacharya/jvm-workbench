package workbench.kotlin.l06.demo;

import workbench.kotlin.OpenForProxies;

/** Java twin of OpenRulesDemo.kt. The plugin runs only in the Kotlin compiler. In Java, you write final, or you do not. */
public class OpenRulesDemoJava {
    @OpenForProxies
    static final class FrontDeskJava { public String print() { return "front"; } }      // the annotation does nothing here

    static class NightDeskJava { public String print() { return "night"; } }

    public static void main(String[] args) {
        AllOpenDemoKt.describe(FrontDeskJava.class);
        AllOpenDemoKt.describe(NightDeskJava.class);
        AllOpenDemoKt.describe(BackDesk.class);
    }
}
