package workbench.kotlin.l04.demo;

import kotlin.Unit;

/** Java calls the Kotlin builder of ParcelDemo.kt, first with the Kotlin function type, and then with a Consumer. */
public class JavaCallsDemoJava {
    public static void main(String[] args) {
        Parcel one = ParcelDemoKt.parcel("P-21", b -> {
            b.setNote("ring the bell");
            b.item("menus", 900);
            return Unit.INSTANCE;                               // Function1 must give an object back
        });
        System.out.println(one);

        Parcel two = JavaCallsDemoKt.parcelForJava("P-22", b -> {
            b.setNote("ring the bell");
            b.item("menus", 900);                               // a Consumer gives nothing back
        });
        System.out.println(two);

        System.out.println(ParcelDemoKt.parcel("P-23", b -> { ParcelDemoKt.fragile(b, "glass frame", 800); return Unit.INSTANCE; }).getItems());
    }
}
