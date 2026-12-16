"""Lesson cap4-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cap4-03.py

Each output and each number in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max, 12 cores,
macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in brief/retrofit/cap4-03.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure

UNIT = "l03"
SRC = "labs/container/src"
J, K = f"{SRC}/demo/java/workbench/container/{UNIT}/demo", f"{SRC}/demo/kotlin/workbench/container/{UNIT}/demo"
SOL = f"{SRC}/solution/java/workbench/container/{UNIT}"
MACHINE = "the test Mac (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21)"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew -q :container:demo -Pmain=workbench.container.{UNIT}.demo.{cls} --offline"
def demo(name, first="java"):
    """A demo and its twin in the other language, read from the lab files."""
    j = {"lang": "java", "title": f"{name}.java", "src": read(f"{J}/{name}.java"), "run": run(name), "file": f"{J}/{name}.java"}
    k = {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{K}/{name}.kt"), "run": run(name + "Kt"), "file": f"{K}/{name}.kt"}
    return {**j, "alt": k} if first == "java" else {**k, "alt": j}
def cut(path, first, last, skip=0):
    """The lines of a file from the line that contains `first` to the next line that contains `last`, with no indent."""
    rows = read(path).splitlines()
    a = [i for i, r in enumerate(rows) if first in r][skip]
    b = next(i for i, r in enumerate(rows) if i >= a and last in r)
    return textwrap.dedent("\n".join(rows[a:b + 1]))
def jv(name, first, last, skip=0): return cut(f"{J}/{name}.java", first, last, skip)
def kt(name, first, last, skip=0): return cut(f"{K}/{name}.kt", first, last, skip)
def pair(java, kotlin):
    return f"```java\n{java}\n```\n\n```kotlin\n{kotlin}\n```"
def save(L, video_min=0.0):
    """Write the record, and print the time estimate: read time, boxes, task, questions, drill, video."""
    words = [len(re.sub(r"```.*?```", " ", s["body"], flags=re.S).split()) for s in L["sections"]]
    m = sum(words) / 130 + sum(s["try"]["minutes"] for s in L["sections"] if "try" in s) + 3 * len(L["lab"]["steps"]) + 5 + L["drill"]["minutes"] + video_min
    out = ROOT / f"content/lessons/{L['id']}.json"
    out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
    print(out, words, f"estimate {m:.0f} min, record says {L['minutes']}")

# ------------------------------------------------------------------ part 1
S0 = """Count the bytes of a call, and not only its time. One call through a proxy costs nanoseconds, and most programs never see it.

Two questions decide if the container is good enough. What does each call through a proxy cost? And what does each start cost? This part answers the first one.

`ProxyCallBench` calculates one booking fee in four ways. It uses JMH, the tool from the lesson on benchmarks. Each chain has one interceptor that only calls `proceed()`, so the result is the cost of the proxy itself. The four ways:

- direct: a normal call;
- generated: a class that a program wrote before the start, with the same chain. The third part shows how;
- Byte Buddy: the subclass from the lesson on interceptors;
- JDK proxy: the proxy from the same lesson.

I ran it nine times on """ + MACHINE + """. The bytes were always the same: 0, 0, 160 and 208 for each call. The times were not. The JDK proxy took 42 ns in the best run and 588 ns in the worst, because other programs used the Mac. So compare the bytes.

Where do 208 bytes come from? The method of the proxy puts the `long` into a `Long`, and the `Long` into an array. The handler makes an `Invocation` for each step of the chain. Then `Method.invoke` puts the result into a `Long` again.

The generated class does the same things in its source. But its call is plain code from one end to the other. So the C2 compiler sees that the small objects stay in the method, and it removes them. This is escape analysis. Switch it off with `-XX:-DoEscapeAnalysis`, and the generated class allocates 160 bytes for each call.

Do not build on that 0. A second interceptor in the chain was enough to lose it: then the generated class allocated 128 bytes.

Is 208 bytes much? With 2,000 booking calls in a second, it is 416 KB in a second, and nobody sees this. In a loop over 10,000 seats, it is 2 MB in each pass. So put a proxy in front of a remote service, and not in front of arithmetic.

Next action: run the box below, and compare the column of the bytes with the figure."""
R0 = [("JDK proxy", 208, "208", "peach"), ("Byte Buddy subclass", 160, "160", "peach"), ("Generated class", 0, "0", "mint"), ("Direct call", 0, "0", "stone")]
L0 = "Bytes allocated for each call. JDK proxy: 208. Byte Buddy subclass: 160. Generated class: 0. Direct call: 0."
FIG0 = figure("A call through a JDK proxy leaves 208 bytes behind", "Bytes for each call, with a chain of one interceptor that does nothing.",
              bars(R0, 208, L0, 0), bars(R0, 208, L0, 0, wide=False), "From `ProxyCallBench` on the test Mac, JDK 25.0.5: the same bytes in nine runs. Another JDK can give other numbers.")

# ------------------------------------------------------------------ part 2 (the video belongs here: index 1)
S1 = """Count the classes of a start. The container with reflection loads more than two times as many classes as the same program with plain wiring.

`StartupLadder` packs the box office into a JAR and starts it in new JVMs. It has 14 components, one JDK proxy and one Byte Buddy subclass. The demo counts the lines of `-Xlog:class+load`, one for each class. It starts the program two ways: with the container, and with a generated class that has the same wiring. On the test Mac, with JDK 25:

```text
setup                       loaded  archived  run-time  ready ms  wall ms
reflective + Byte Buddy       2264      1020       125       199      241
    parsed from byte-buddy.jar 820, JDK proxies 30, defined from bytes 3, hidden 92
generated registry            1021       895        21        36       80
    parsed from byte-buddy.jar 0, JDK proxies 0, defined from bytes 0, hidden 21
```

The first start loads 1,243 classes more. Where do they come from? The figure shows it.

- 820 are Byte Buddy itself. It loads its model of types and its class writer, before it writes one subclass.
- 3 are the classes that it then writes: the subclass of `ShowCloser`, and two small helpers.
- 30 are JDK proxy classes, and only one is the booking proxy. Each annotation that you read by reflection is also an object of a proxy class. So the question "is this a component?" makes proxies too.
- The hidden classes are mostly for lambdas and method handles. No loader can find them by name.

The JVM must find, read and check these classes, and their code starts in the interpreter. `ready ms` is the time from the first line of `main` to the first ticket. `wall ms` is the time of the full process, from outside. Both are the middle of nine starts.

The counts were the same in each run. The times were not. In three runs, the full process took 241 to 297 ms with the container. With the generated class, it took 80 to 95 ms. JDK 21 gave the same picture, with 2,197 and 982 classes.

Is Byte Buddy slow? No. It does at each start what a compiler can do one time.

Next action: run the box below, and find the 820 in your output. It takes about 20 seconds, because it starts the program 64 times."""
R1 = [("Byte Buddy itself", 820, "820", "butter"), ("JDK, Kotlin, container", 319, "319", "stone"), ("Hidden classes", 71, "71", "lilac"), ("JDK proxies", 30, "30", "peach"), ("Written by Byte Buddy", 3, "3", "peach")]
L1 = "The 1,243 extra classes of the start with the container. Byte Buddy itself: 820. Classes of the JDK, of Kotlin and of the container: 319. Hidden classes: 71. JDK proxies: 30. Written by Byte Buddy: 3."
R1p = [("JDK, Kotlin, container" if r[0].startswith("JDK, K") else r[0], *r[1:]) for r in R1]
FIG1 = figure("Two of three extra classes are Byte Buddy itself", "The 1,243 classes that the start with the container loads more than the generated one.",
              bars(R1, 820, L1, 0), bars(R1p, 820, L1, 0, wide=False), "From `StartupLadder` on the test Mac, JDK 25.0.5: the counts of the first start minus the counts of the second.")

# ------------------------------------------------------------------ part 3
S2 = """Do the work of the container in the build. All that it finds out at the start depends only on your classes, and your classes do not change after the build.

`RegistryGenerator` is the second half of this capstone. It runs the same `BeanGraph` as the container, but in the build. It picks the constructors, finds the order and refuses a circle. A circle now stops the build, and not the start. Then it writes a Java class, and `javac` compiles it with your other code. The name of this class is a registry.

For each singleton, the registry has a holder class:

""" + pair("""private static final class PriceList_Holder {
    static final PriceList INSTANCE = new PriceList(SeatingPlan_Holder.INSTANCE);
}""", """private object PriceListHolder {
    val INSTANCE = PriceList(SeatingPlanHolder.INSTANCE)    // a Kotlin object is a holder class too
}""") + """

The JVM initializes `PriceList_Holder` at its first use, one time and under its own lock. This is the holder idiom from the lesson on lazy initialization. The read of `SeatingPlan_Holder.INSTANCE` first initializes that holder. So the order comes from the code, and the registry needs no map and no lock of its own. A prototype gets a small factory method in place of a holder.

`get` is a list of comparisons:

""" + pair("""if (type == PriceList.class) return type.cast(PriceList_Holder.INSTANCE);
if (type == Basket.class) return type.cast(new_Basket());          // a prototype: new each time""", """if (type == PriceList::class.java) return type.cast(PriceListHolder.INSTANCE)
if (type == Basket::class.java) return type.cast(newBasket())       // a prototype: new each time""") + """

The proxies are source code too. For `BookingClient`, the generator writes a class that implements the interface. For `ShowCloser`, it writes a subclass with `super.close(p0)`. It reads `@Timed` and `@Retry` in the build, and writes their values into the code. At the start, nobody reads an annotation.

For the 14 components of the demo, the generator wrote 156 lines, with 13 holders, one factory method and two proxy classes.

Frameworks do this too. Quarkus finds the beans in its build. Spring can write Java code for its beans ahead of time. (Not measured on the test Mac. Sources: the CDI guide of Quarkus, and the reference of Spring on ahead-of-time optimizations.)

Next action: run the box below, and find the holder of `BoxOffice`."""
L2 = ("The same steps in two designs. With the container, each start reads the annotations, checks the graph, writes the proxy classes, and then creates the objects. "
      "With the registry, the build does the first three steps one time, and the start only creates the objects.")
def d2(gen):
    def draw(s, x, y):
        steps = ("read the annotations", "check the graph", "write the proxy classes")
        s.rect(x + 20, y, 280, 138, "card ghost")
        s.text(x + 160, y + 17, "in the build, one time" if gen else "at each start", "cap sm")
        for i, t in enumerate(steps):
            s.card(x + 44, y + 26 + i * 36, 232, 28, t, "mint" if gen else "peach")
        s.line(x + 160, y + 142, x + 160, y + 160, "ln", True)
        s.card(x + 44, y + 166, 232, 32, "create the objects", "acc" if gen else "peach")
        s.text(x + 160, y + 218, "each start does only this" if gen else "each start does this too", "cap sm")
    return draw
A2, B2 = ("The container", d2(False)), ("The registry", d2(True))
FIG2 = figure("With a registry, the start only creates the objects", "Peach is work at each start, and mint is work in the build.",
              compare(L2, 224, A2, B2), compare(L2, 224, A2, B2, wide=False), "The steps of `Container` and of `RegistryGenerator` in the lab.")

# ------------------------------------------------------------------ part 4
S3 = """Give a holder only a constructor that cannot fail. If a constructor fails in a holder, the class stays broken until the program stops.

A registry is fast because it decides early. This has two prices.

The first price is the fixed list of components. A container can read a setting at its start and take another class. It can also look into a folder with plugins. A registry has only the classes that the build saw. If you need two versions, generate two registries, and select one of them in `main`.

The second price comes from the holder. `BrokenHolderDemo` has a component that needs an address. The address is missing, so the constructor throws an exception. Then the demo sets the address and asks again. It compares the cell of the container with a holder:

```text
no address:
  cell   IllegalStateException: no address
  holder ExceptionInInitializerError: null
with an address:
  cell   works
  holder NoClassDefFoundError: Could not initialize class ...BrokenHolderDemo$BookingLink_Holder
```

The cell stores nothing after a failure, so the next `get` tries again. The holder is a class, and the JVM runs the static initializer of a class one time only. After the failure, each later use gets `NoClassDefFoundError`. No setting helps now. You must start the program again.

The message of the first error is also worse. The cell gives you the original exception. The holder puts it into an `ExceptionInInitializerError`, and you find "no address" only in its cause.

So a constructor in a registry must only store its parameters. It must not read a file, open a connection or look for a setting. Do this work in a method that the program calls after the wiring. The generated code can then fail only for a reason that a test in the build also finds.

When is a container with reflection the better design? Take it when the program must select its components at the start, or when it starts one time in a week. Take a registry when the program starts many times, or when it must answer soon after its start.

Next action: run the box below, and compare the two last lines."""
L3 = ("Two requests for a component whose constructor needs an address. With the cell, the first get fails, the address is set, and the second get works. "
      "With the holder, the first get fails, the address is set, and the second get fails with NoClassDefFoundError.")
def d3(holder):
    def draw(s, x, y):
        s.card(x + 40, y, 240, 34, "get: no address", "peach")
        s.line(x + 160, y + 38, x + 160, y + 56, "ln", True)
        s.card(x + 40, y + 62, 240, 34, "set the address", "sky")
        s.line(x + 160, y + 100, x + 160, y + 118, "ln", True)
        s.card(x + 40, y + 124, 240, 34, "NoClassDefFoundError" if holder else "get: it works", "acc" if holder else "mint")
    return draw
A3, B3 = ("Cell", d3(False)), ("Holder", d3(True))
FIG3 = figure("A cell tries again, and a holder stays broken", "Two requests for one component. Between them, the missing address comes.",
              compare(L3, 164, A3, B3), compare(L3, 164, A3, B3, wide=False), "From `BrokenHolderDemo` on the test Mac.")

# ------------------------------------------------------------------ part 5
S4 = """To see what a container holds, count its live objects from outside. Then release the container, and look at what stays.

`jcmd` is a tool of the JDK that sends commands to a JVM. `GC.class_histogram` first runs a full collection, and then counts the live objects of each class. `RunningContainer` starts the box office and calls `jcmd` for itself. These are lines from its output, with the first and the third column cut:

```text
#instances  class name
        13  workbench.container.l03.SingletonCell
         1  net.bytebuddy.dynamic.loading.ByteArrayClassLoader
         1  workbench.container.l03.Container
         1  jdk.proxy2.$Proxy6 (jdk.proxy2)
         1  workbench.container.l03.ShowCloser$ByteBuddy$9NW6qXMX
  116 proxy instances: 13 annotation proxy classes, 10 in Byte Buddy's packages, 3 other, 1 of ours
```

Read it as a list of parts. There are 14 components, and one of them is a prototype, so there are 13 cells. One object is the booking proxy, and one is the subclass from Byte Buddy. This subclass has a class loader of its own, the `ByteArrayClassLoader`. The other 115 proxy objects belong to the annotations and to Byte Buddy.

The histogram says what is alive. It does not say who holds it. For this, take a heap dump with `GC.heap_dump <file>`. It writes each object and each reference, here in a file of 8 MB. The program stands still while the JVM writes it.

The demo has a shorter proof. It drops its one reference to the container, and asks for a collection:

```text
after dropping the container:
  Byte Buddy's class loader collected: true
  jdk.proxy2.$Proxy6 still loaded: true
```

The container held the cells, a cell held the subclass object, and this object held its class and its loader. All of it is gone. The class of the JDK proxy stays. It belongs to the app class loader, and that one lives until the end of the program.

A registry has no such end. Its objects are in static fields. They live as long as the class loader of the registry. So the tests of the lab load the registry with a new class loader in each test.

Next action: run the box below, and find the 13 cells."""
L4 = ("Who holds what in the running container. The local variable of main holds the Container. The container holds 13 cells. One cell holds the subclass object of ShowCloser, and its class belongs to a loader of Byte Buddy. "
      "Another cell holds the booking proxy object, and its class belongs to the app class loader, which stays.")
def holds(wide):
    if wide:
        s = Svg(700, 246, L4)
        s.card(14, 96, 110, 48, "main", "stone", sub="a variable")
        s.card(160, 96, 120, 48, "Container", "sky"), s.card(316, 96, 120, 48, "13 cells", "butter")
        s.line(128, 120, 154, 120, "ln", True), s.line(284, 120, 310, 120, "ln", True)
        s.card(490, 14, 196, 36, "ShowCloser object", "sky"), s.card(490, 78, 196, 36, "Byte Buddy loader", "acc")
        s.card(490, 138, 196, 36, "booking proxy object", "sky"), s.card(490, 202, 196, 36, "app class loader", "stone")
        s.line(440, 110, 484, 42, "ln", True), s.line(440, 130, 484, 152, "ln", True)
        s.line(588, 54, 588, 72, "ln", True), s.line(588, 178, 588, 196, "ln", True)
        return s.svg()
    s = Svg(340, 330, L4)
    for i, (t, hue) in enumerate((("main: a variable", "stone"), ("Container", "sky"), ("13 cells", "butter"))):
        s.card(90, 8 + i * 60, 160, 36, t, hue)
        if i:
            s.line(170, 8 + i * 60 - 20, 170, 8 + i * 60 - 6, "ln", True)
    s.line(140, 168, 86, 196, "ln", True), s.line(200, 168, 254, 196, "ln", True)
    s.card(8, 202, 156, 36, "ShowCloser object", "sky", "lbl sm"), s.card(176, 202, 156, 36, "booking proxy", "sky", "lbl sm")
    s.line(86, 242, 86, 268, "ln", True), s.line(254, 242, 254, 268, "ln", True)
    s.card(8, 274, 156, 36, "Byte Buddy loader", "acc", "lbl sm"), s.card(176, 274, 156, 36, "app class loader", "stone", "lbl sm")
    return s.svg()
FIG4 = figure("Release the container, and the loader of Byte Buddy goes with it", "An arrow goes from the holder to what it holds. From an object to a loader, it goes through the class of the object.",
              holds(True), holds(False), "From `RunningContainer` on the test Mac. After the release, only the app class loader and the class of the proxy stay.")

# ------------------------------------------------------------------ part 6
S5 = """Give the rest of the start to an archive. An archive has the classes of your JARs. It does not have the classes that the program makes itself.

The lesson on class data sharing showed two kinds. An AppCDS archive holds parsed classes, and it also works on JDK 21. An AOT cache needs JDK 24 or later. It holds linked classes and lambdas too. `StartupLadder` makes both for the two designs:

```text
setup                       loaded  archived  run-time  ready ms  wall ms
reflective, AppCDS            2205      2125        74       101      143
    parsed from byte-buddy.jar 6, JDK proxies 30, defined from bytes 3, hidden 41
reflective, AOT cache         2315      2225        83        83      132
    parsed from byte-buddy.jar 6, JDK proxies 30, defined from bytes 3, hidden 50
generated, AppCDS              915       910         5        11       54
    parsed from byte-buddy.jar 0, JDK proxies 0, defined from bytes 0, hidden 5
generated, AOT cache          1097      1096         0         1       43
    parsed from byte-buddy.jar 0, JDK proxies 0, defined from bytes 0, hidden 0
```

Look at the column `archived`. Byte Buddy itself came from the archive, and only 6 of its classes did not. This helps the container: the full process took 143 ms in place of 241.

But look at the proxies. With each archive, the container still made 30 proxy classes and 3 classes of Byte Buddy at each start. In the training run, the log had the line `Skipping jdk/proxy2/$Proxy...: Unsupported location`. A class that the program makes as it runs has no file, so the next start cannot check it. The classes of Byte Buddy also have a class loader of their own, and the archive does not know such classes.

The generated registry makes no class at its start. So with the AOT cache, all its classes but one came from the cache.

Do not use `ready ms` for the last line. With an AOT cache, the JVM loads all classes before `main` runs, and the clock in `main` does not see it. Compare `wall ms`, the time from outside. For the registry, the AOT cache took 43 ms, AppCDS took 54 ms, and no archive took 80 ms.

Use JDK 25.0.4 or later for an AOT cache, and make a new one for each new JAR. The lesson on class data sharing has the reasons.

A registry also fits a GraalVM native image. Such an image must know each class in the build, and the registry makes no new ones.

Next action: do the lab. You write the generator."""
R5 = [("Container", 241, "241 ms", "peach"), ("Container, AppCDS", 143, "143 ms", "peach"), ("Container, AOT cache", 132, "132 ms", "peach"),
      ("Registry", 80, "80 ms", "mint"), ("Registry, AppCDS", 54, "54 ms", "mint"), ("Registry, AOT cache", 43, "43 ms", "mint")]
L5 = "The time of the full process for six setups, in milliseconds. " + " ".join(f"{a}: {t}." for a, _, t, _ in R5)
FIG5 = figure("The registry with no archive beats the container with the best one", "The middle of nine starts, from the launch to the end of the process.",
              bars(R5, 241, L5, 3), bars(R5, 241, L5, 3, wide=False), "One of three runs of `StartupLadder` on the test Mac, JDK 25.0.5, with other work on the Mac. The order was the same in each run.")

# ------------------------------------------------------------------ worked example and drill: compiled and run in scratch
W1 = ("""List<Class<?>> components = new ArrayList<>(DemoApp.COMPONENTS);
if ("mock".equals(System.getProperty("booking"))) {
    components.remove(RemoteBookingClient.class);       // decided at the start
    components.add(MockBookingClient.class);
}
Registry registry = new Container(components);""", """val components = DemoApp.COMPONENTS.toMutableList()
if (System.getProperty("booking") == "mock") {
    components -= RemoteBookingClient::class.java       // decided at the start
    components += MockBookingClient::class.java
}
val registry: Registry = Container(components)""")
W2 = ("""// in the build: two lists, two classes
String live = RegistryGenerator.generate("theatre.gen", "LiveRegistry", liveComponents);
String test = RegistryGenerator.generate("theatre.gen", "TestRegistry", testComponents);

// in main: the setting selects a class
Registry registry = "mock".equals(System.getProperty("booking")) ? new TestRegistry() : new LiveRegistry();""",
"""// in the build: two lists, two classes
val live = RegistryGenerator.generate("theatre.gen", "LiveRegistry", liveComponents)
val test = RegistryGenerator.generate("theatre.gen", "TestRegistry", testComponents)

// in main: the setting selects a class
val registry: Registry = if (System.getProperty("booking") == "mock") TestRegistry() else LiveRegistry()""")
DRILL_J = """public final class BoxOfficeRegistry {
    private static final class SeatingPlanHolder {
        static final SeatingPlan INSTANCE = new SeatingPlan();
    }

    private static final class PriceListHolder {                 // initialized one time, under the lock of the JVM
        static final PriceList INSTANCE = new PriceList(SeatingPlanHolder.INSTANCE);
    }

    private static Basket newBasket() {                           // a prototype: new each time
        return new Basket(PriceListHolder.INSTANCE);
    }

    public <T> T get(Class<T> type) {
        if (type == SeatingPlan.class) return type.cast(SeatingPlanHolder.INSTANCE);
        if (type == PriceList.class) return type.cast(PriceListHolder.INSTANCE);
        if (type == Basket.class) return type.cast(newBasket());
        throw new IllegalArgumentException("No component provides " + type.getSimpleName());
    }
}"""
DRILL_K = """object BoxOfficeRegistry {
    private object SeatingPlanHolder { val INSTANCE = SeatingPlan() }
    private object PriceListHolder { val INSTANCE = PriceList(SeatingPlanHolder.INSTANCE) }   // one time, under the lock of the JVM

    private fun newBasket() = Basket(PriceListHolder.INSTANCE)   // a prototype: new each time

    fun <T : Any> get(type: Class<T>): T = type.cast(
        when (type) {
            SeatingPlan::class.java -> SeatingPlanHolder.INSTANCE
            PriceList::class.java -> PriceListHolder.INSTANCE
            Basket::class.java -> newBasket()
            else -> throw IllegalArgumentException("No component provides ${type.simpleName}")
        }
    )
}"""

# ------------------------------------------------------------------ the record
L = {
 "id": "cap4-03", "format": 2,
 "title": "Measure it, then make it start fast",
 "minutes": 69,
 "goal": "By the end, you can measure what a container costs for each call and for each start. You can look inside it as it runs, and write a generator that does its work in the build. You can also say when each of the two designs is the better one.",
 "before": [{"id": "cap4-02", "idea": "The container makes a JDK proxy or a Byte Buddy subclass for a component with interceptors."},
            {"id": "jmm-05", "idea": "A holder class builds its instance one time, at the first use, under a lock of the JVM."},
            {"id": "boot-02", "idea": "An AppCDS archive or an AOT cache gives the JVM classes that are ready to use."}],
 "warmup": {
  "q": "The container wires a box office of 14 components, with one JDK proxy and one Byte Buddy subclass. How many classes does the JVM load before the program ends?",
  "options": ["About 30", "About 1,000", "More than 2,000", "About 15,000"],
  "answer": 2,
  "why": "`StartupLadder` counted 2,264 classes on the test Mac with JDK 25. Of these, 820 are Byte Buddy itself. The same program with generated wiring loaded 1,021."
 },
 "sections": [
  {"h": "A call through a proxy costs little", "body": S0, "figure": FIG0,
   "refs": [{"title": "JMH: the Java Microbenchmark Harness", "url": "https://github.com/openjdk/jmh", "kind": "docs"}],
   "try": {"title": "Count the bytes of a call", "minutes": 5,
    "steps": ["Read the four benchmarks in `ProxyCallBench`. Guess the bytes of each one.",
              "Run the command of the box from the `labs` folder. It takes about 20 seconds.",
              "Run it again with `-Pargs=-XX:-DoEscapeAnalysis` at the end. Which rows change?",
              "Change `List.of(PASS)` to `List.of(PASS, PASS)`, and run it with no `-Pargs`. Undo the change."],
    "code": demo("ProxyCallBench"),
    "expect": "The column `B/op` gives 0 for `direct` and `generated`, 160 for `byteBuddy`, and 208 for `jdkProxy`. With no escape analysis, the numbers are 0, 160, 224 and 240: only `direct` stays the same. With two interceptors, the numbers were 0, 128, 192 and 240. JMH prints a warning about `sun.misc.Unsafe` on JDK 25, and it does no harm. The Kotlin twin counts bytes in a plain loop, with no JMH, and it gives 0, 48, 192 and 208."}},
  {"h": "A start loads a thousand more classes", "body": S1, "figure": FIG1,
   "try": {"title": "Count the classes of two starts", "minutes": 5,
    "steps": ["Read `row` in `StartupLadder`. One start has the log on, and nine starts give the times.",
              "Guess the number of classes from Byte Buddy for the generated registry.",
              "Run the command of the box. The last four rows are the subject of the last part.",
              "Run it again, and compare. Which columns stay the same?"],
    "code": demo("StartupLadder"),
    "expect": "On the test Mac with JDK 25, the first two rows have 2,264 and 1,021 classes, and the second row has 0 from Byte Buddy. The columns with counts stay the same, and the two columns with times change. Another JDK gives other counts. The Kotlin twin has only the first two rows."}},
  {"h": "Write the wiring in the build", "body": S2, "figure": FIG2,
   "refs": [{"title": "Ahead of Time Optimizations (Spring Framework reference)", "url": "https://docs.spring.io/spring-framework/reference/core/aot.html", "kind": "docs"}],
   "try": {"title": "Read the class that a program wrote", "minutes": 4,
    "steps": ["Run the command of the box. It prints the registry for the 14 components.",
              "Find `BoxOffice_Holder`. Which four holders does it read?",
              "Find `ShowCloser_Intercepted`. Why does the call of `close` to `verify` go through the chain?",
              "Read the last line. What does the generator do with a circle?"],
    "code": demo("GenerateDemo"),
    "expect": "`BoxOffice_Holder` reads the holders of `RemoteBookingClient`, `PriceList`, `TicketRules` and `SalesBook`. `ShowCloser_Intercepted` is a subclass, so `this.verify()` in `close` calls its override. The last lines are `156 lines, 13 holder classes, 2 generated interceptor classes` and `the build fails: Dependency cycle: Rota -> CastList -> Rota`."}},
  {"h": "What you give up", "body": S3, "figure": FIG3,
   "try": {"title": "Break a holder, then repair the cause", "minutes": 3,
    "steps": ["Read `BrokenHolderDemo`. The address comes between the two requests.",
              "Guess the four lines.",
              "Run the command of the box, and compare."],
    "code": demo("BrokenHolderDemo"),
    "expect": "The cell fails one time and then works. The holder fails two times, and with two different errors. The Kotlin twin gives the same lines with the name `KBookingLinkHolder`."}},
  {"h": "What the running container holds", "body": S4, "figure": FIG4,
   "refs": [{"title": "The jcmd command (JDK 25)", "url": "https://raw.githubusercontent.com/openjdk/jdk/jdk-25-ga/src/jdk.jcmd/share/man/jcmd.md", "kind": "docs"}],
   "try": {"title": "Count the parts from outside", "minutes": 5,
    "steps": ["Run the command of the box. Find the cells, the proxy and the loader of Byte Buddy.",
              "Run it again with `-Pargs=wait` at the end. It prints two `jcmd` commands, and it waits.",
              "Run the two commands in a second terminal.",
              "Press Enter in the first terminal. Run the histogram again, and look for `SingletonCell`."],
    "code": demo("RunningContainer"),
    "expect": "The first histogram has 13 cells, one `Container` and one `ByteArrayClassLoader`. After the release, these lines are gone, and 115 proxy objects stay. The number in `$Proxy6`, the end of the name `ShowCloser$ByteBuddy$...` and the process id can be different. On the test Mac, the heap dump had 8,159,171 bytes."}},
  {"h": "An archive for the rest", "body": S5, "figure": FIG5,
   "refs": [{"title": "JEP 483: Ahead-of-Time Class Loading & Linking", "url": "https://openjdk.org/jeps/483", "kind": "read"}]}
 ],
 "analogy": "Picture the manager of the theatre again. Each evening, before the doors open, she reads the card of each desk, finds the order, and asks the costume department for a costume. The costume department unpacks its full workshop for one costume. The queue waits outside.\n\nNow she does this work one time, in the afternoon before the first show. She writes the order on one sheet. In the evening, nobody reads a card. The people follow the sheet, and the doors open sooner.\n\nThe afternoon is the build, the sheet is the generated registry, and each evening is a start.\n\nThe picture breaks in one place. A manager with a sheet can still change her mind at the door. A registry cannot. If a thing is not on the sheet, it is not in the show.",
 "in_your_world": "Run one of your services with `-Xlog:class+load`, and count the lines. Then count the lines with `__dynamic_proxy__`. In a service with many annotations, each of these classes is made again at each start.\n\nQuarkus has the same line between two kinds of settings. Some are fixed in the build, and others you can change at the start. (Source: the Quarkus guide on extensions.) Before you move a decision into the build, ask who must change it, and when.",
 "mistake": "The usual mistake is to measure one clock. A team measures the time of a call, finds some nanoseconds, and says that proxies cost nothing. Another team measures a start, and says that reflection is always bad.\n\nMeasure both, and write down how many calls and how many starts you have. A service with one start in a week and a million calls in a day is different from a function that starts for each request. Then change only the part that costs you something.",
 "compare": {
  "title": "A registry: generated in Java, and by hand in Kotlin",
  "java": {"title": "AppRegistry.java (generated, with parts cut)", "src": """public final class AppRegistry implements Registry {
    private static final class SeatingPlan_Holder {
        static final SeatingPlan INSTANCE = new SeatingPlan();
    }

    private static final class PriceList_Holder {
        static final PriceList INSTANCE = new PriceList(SeatingPlan_Holder.INSTANCE);
    }

    private static Basket new_Basket() {                        // a prototype
        return new Basket(PriceList_Holder.INSTANCE);
    }

    @Override
    public <T> T get(Class<T> type) {
        if (type == SeatingPlan.class) return type.cast(SeatingPlan_Holder.INSTANCE);
        if (type == PriceList.class) return type.cast(PriceList_Holder.INSTANCE);
        if (type == Basket.class) return type.cast(new_Basket());
        throw new ContainerException("No component provides " + type.getSimpleName());
    }
}"""},
  "kotlin": {"title": "AppRegistry.kt (by hand)", "src": DRILL_K.replace("BoxOfficeRegistry", "AppRegistry").replace("IllegalArgumentException", "ContainerException").replace("   // one time, under the lock of the JVM", "")},
  "note": "The two registries work in the same way: one class for each singleton, and the JVM builds the instance at the first use. A Kotlin `object` is a holder class.\n\nThe difference is who writes it. Nobody edits the Java class, because the next build writes it again. The Kotlin class is good for three components. With 80, you want the generator.\n\nYou do not need `by lazy` here. The class initialization already does its work."
 },
 "worked": {
  "title": "Where does a setting go?",
  "steps": [
   {"say": "The test computer of the theatre must use `MockBookingClient` in place of the real one. The setting is `-Dbooking=mock`. In the container, this is easy. It finds its components at the start, so you change the list before that.", "code": W1[0], "lang": "java", "alt_lang": "kotlin", "alt_code": W1[1]},
   {"say": "A registry has no list at its start. So generate one registry for each list, and let `main` select one. The setting selects a class, and not a graph. Each registry stays plain code.", "code": W2[0], "lang": "java", "alt_lang": "kotlin", "alt_code": W2[1]},
   {"say": "Look at the price. The generated code is two times as large, and the mock is in the real program. If each computer always has the same setting, make two builds. Then each build has one registry.", "code": "", "lang": ""},
   {"say": "Write the decision in one sentence. Here it is: the build selects the classes, and a setting at the start can change only the address of the booking service. A colleague can check this sentence in a review.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "Write the generator",
  "minutes": 20,
  "files": [f"{SRC}/main/java/workbench/container/l03/RegistryGenerator.java"],
  "run": "./gradlew :container:test --tests 'workbench.container.l03.*' --offline",
  "steps": [
   "Run the tests from the `labs` folder. All seven fail with `UnsupportedOperationException`. Each test compiles your source with `javac` and loads it with a new class loader.",
   "In `generate`, make a `BeanGraph` and take its creation order. Start the source with `header(...)`.",
   "For each component, write a holder for a singleton, or a factory method for a prototype. The helpers `holder`, `factory`, `beanType` and `newExpression` give you the names and the code.",
   "Write `get`, with one line for each type in `boundTypes(graph, c)`. End with the line that throws, and with `footer(order)`.",
   "Run the tests. If your source does not compile, the test prints it with line numbers. All seven pass."
  ],
  "hints": [
   "Write each class name with `getCanonicalName()`. For a nested class, `getName()` gives a name with a dollar sign, and `javac` does not accept it here.",
   "`Container.scopeOf(c)` says if a component is a singleton. It is package-private, and your class is in the same package.",
   "A `NoClassDefFoundError` for a holder means that a constructor failed before. Look for the first error in the output."
  ],
  "done_when": "All seven tests in `BuildTimeTest` pass. One of them asks the registry from eight threads, and you wrote no lock."
 },
 "drill": {
  "title": "A registry by hand, from memory",
  "minutes": 5,
  "prompt": "Close this page. Write a registry for three components: `SeatingPlan()` and `PriceList(SeatingPlan)` are singletons, and `Basket(PriceList)` is a prototype. `get(Class<T>)` throws an exception for each other class. Then compare. Which line makes `PriceList` safe when eight threads ask at the same moment?",
  "answer": {"lang": "java", "src": DRILL_J, "alt": {"lang": "kotlin", "src": DRILL_K}}
 },
 "recap": [
  "A call through a JDK proxy allocated 208 bytes, and through a Byte Buddy subclass 160. This is little next to a remote call.",
  "A start with the container loaded 2,264 classes, and 1,021 with a registry. Byte Buddy itself was 820 of them.",
  "A generator does the work of the container in the build. The registry has one holder for each singleton and plain `new` calls.",
  "A registry has a fixed list of components, and a holder that failed stays broken until the next start.",
  "A histogram counts the live objects. After the release of the container, the loader of Byte Buddy went away too.",
  "An archive has the classes of your JARs, and not the classes that the program makes. So a registry gets more from it."
 ],
 "quiz": [
  {"q": "Your build server must fail when the booking proxy gets more expensive. Which number from `ProxyCallBench` do you check?",
   "options": ["The time of a call, with a limit of 10% more", "The bytes of a call, with a small limit", "The error of the time", "The number of classes that JMH loads"],
   "answer": 1,
   "why": "In nine runs on a Mac with much other work, the bytes were always 208, and the time went from 42 to 588 ns. Keep a small limit for the bytes too, because another JDK can give another number.",
   "from": "perf-03"},
  {"q": "The source of the generated class has `new Object[] {p0}` and `new Invocation(...)` in each call. JMH says 0 bytes. Why?",
   "options": ["JMH does not count small objects", "The objects are outside the heap", "The garbage collector removes them before JMH counts", "C2 sees that the objects stay in the method, and removes them"],
   "answer": 3,
   "why": "This is escape analysis. With `-XX:-DoEscapeAnalysis`, the same class allocated bytes again. JMH counts each allocated byte, so an object that the collector removes later is in the number too.",
   "from": "mem-02"},
  {"q": "You add an AOT cache to the container with reflection. Which classes does each start still make?",
   "options": ["The JDK proxies and the classes that Byte Buddy writes", "All classes of Byte Buddy", "All classes of the container", "None of them"],
   "answer": 0,
   "why": "The count was 30 proxies and 3 classes of Byte Buddy, with each kind of archive. They have no file, so the JVM cannot check them at the next start. Byte Buddy itself is in a JAR, and almost all of it came from the cache.",
   "from": "boot-02"},
  {"q": "A constructor in a holder fails, because a setting is missing. A person adds the setting. The program runs on, and the next request asks for the same component. What occurs?",
   "options": ["The holder tries again, and it works", "`get` returns `null`", "`NoClassDefFoundError`, until the program starts again", "The first exception again, with the same message"],
   "answer": 2,
   "why": "The JVM runs a static initializer one time. After a failure, the class stays broken. The cell of the container stores nothing after a failure, so it tries again. `BrokenHolderDemo` shows both.",
   "from": "cls-01"},
  {"q": "A program starts one time in a week. It loads plugins from a folder, and an operator selects them at the start. Which design fits?",
   "options": ["The container with reflection, because the list is known only at the start", "The registry, because it always starts faster", "The registry with an AOT cache", "One registry for each possible list of plugins"],
   "answer": 0,
   "why": "A registry has only the classes that the build saw. Here the list comes later. One slow start in a week costs little, so the faster start has no value here."}
 ],
 "flashcards": [
  {"front": "Why compare the bytes of a call and not its time?", "back": "The bytes were the same in each run. The time of the slowest run was more than ten times the best one, because other programs used the computer."},
  {"front": "Which part of the container loads most classes at a start?", "back": "Byte Buddy itself: 820 classes before it writes the first subclass."},
  {"front": "Why does a program that reads annotations make JDK proxy classes?", "back": "Each annotation that reflection gives you is an object of a proxy class."},
  {"front": "What does a generator of a registry do in the build?", "back": "It picks the constructors, finds the order, refuses a circle, and writes a class with plain `new` calls."},
  {"front": "What makes a holder safe with eight threads?", "back": "The JVM runs the static initializer of a class one time, under its own lock."},
  {"front": "What occurs after a constructor fails in a holder?", "back": "Each later use gets `NoClassDefFoundError`, until the program starts again."},
  {"front": "Which classes are not in an AppCDS archive or an AOT cache?", "back": "Proxies that the program makes, and classes from a class loader of your own."}
 ],
 "terms": [
  {"term": "Registry", "plain": "A class with the finished wiring: it creates each component with plain code, and gives it to you."},
  {"term": "Generator", "plain": "A program that writes source code in the build."},
  {"term": "Holder class", "plain": "A nested class with one static field. The JVM builds the value at the first use, one time."},
  {"term": "B/op", "plain": "The bytes that one call allocates, from the GC profiler of JMH."},
  {"term": "Class histogram", "plain": "A list with the number of live objects of each class, from `jcmd <pid> GC.class_histogram`."},
  {"term": "Heap dump", "plain": "A file with each live object and each reference between them."},
  {"term": "AppCDS", "plain": "An archive with the parsed classes of your JARs, for the next starts."},
  {"term": "AOT cache", "plain": "A newer archive, from JDK 24. It holds linked classes and lambdas too."}
 ],
 "explain_back": {
  "prompt": "A colleague says: \"Our services use reflection and proxies at the start, and it works. A generator makes the build harder. Why do we need it?\" Answer with the numbers of this lesson, and say when your colleague is right.",
  "answer": "Both designs find the same constructors, the same order and the same chains. The question is when. The container does it at each start. Here it loaded 2,264 classes in place of 1,021, and the full process took about three times as long. An archive helps, but the proxies and the classes of Byte Buddy are made again at each start. A registry moves the work into the build, and a circle then stops the build. The price is a generator, a fixed list of components, and a holder that stays broken after a failure. Your colleague is right for a program that starts rarely, or that selects its components at the start. For a program that starts many times, or that must answer soon, the generator is worth it."
 },
 "deeper": {
  "minutes": 4,
  "body": "The container of this capstone has about the smallest useful set of parts. A container for production adds more:\n\n- Methods that run after the wiring and before the end of the program. At the end, the order is the creation order backward.\n- Qualifiers, for two components with one interface.\n- More scopes, such as one object for each request. Then a proxy finds the correct object for each call.\n- A way to replace one component in a test.\n\nThe moment of the generator is also a choice. The generator of this lab reads compiled classes. An annotation processor runs inside the compiler, and sees your source before it is a class. Then the generated class is there in the same build step, and your editor can show it. For Kotlin, the tool for this is KSP, and Part 5 of this course uses it.\n\nSpring does it in another way. Its build starts the wiring of the program, and writes Java code for the beans that it finds. Its reference says what this costs: the class path is fixed in the build, and the beans cannot change at run time. (Not measured on the test Mac. Source: the Spring reference on ahead-of-time optimizations.)"
 },
 "sources": [
  {"title": "JMH: the Java Microbenchmark Harness", "url": "https://github.com/openjdk/jmh"},
  {"title": "JEP 483: Ahead-of-Time Class Loading & Linking", "url": "https://openjdk.org/jeps/483"},
  {"title": "Ahead of Time Optimizations (Spring Framework reference)", "url": "https://docs.spring.io/spring-framework/reference/core/aot.html"},
  {"title": "Quarkus: Contexts and Dependency Injection", "url": "https://quarkus.io/guides/cdi-reference"},
  {"title": "Quarkus: Writing your own extension", "url": "https://quarkus.io/guides/writing-extensions"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/cap403_stage.py)
from cap403_stage import STAGE
L["stage"] = STAGE
if __name__ == "__main__":
    save(L, 6)
