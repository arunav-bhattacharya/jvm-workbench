"""Lesson cap4-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cap4-01.py

Each output and each number in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max, 12 cores,
macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in brief/retrofit/cap4-01.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure, sequence

UNIT = "l01"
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

# ------------------------------------------------------------------ part 1 (the video belongs here: index 0)
S0 = """Let ten lines of reflection build your objects, and count what they build. They make two seating plans for one theatre.

The program of this capstone is the box office of a theatre. It sells tickets. It has a seating plan, a price list, a sales book, and a link to the booking service of the city. By hand, you build the parts near `main`:

""" + pair("""BookingConfig config = new BookingConfig();
SeatingPlan plan = new SeatingPlan();
BoxOffice office = new BoxOffice(
        new RemoteBookingClient(config),     // talks to the booking service of the city
        new PriceList(plan),
        new SalesBook());""", """val config = BookingConfig()
val plan = SeatingPlan()
val office = BoxOffice(
    RemoteBookingClient(config),             // talks to the booking service of the city
    PriceList(plan),
    SalesBook())""") + """

`BoxOffice` does not make its helpers. It gets them through its constructor. This is dependency injection, and a test can pass a false booking service in the same way.

The block has two jobs. It builds each part after the parts that it needs, and it shares one `plan`. With 6 classes, you do this in your head. With 80, each new parameter changes the block again.

A dependency injection container is a program that does this block for you. The classes that it builds are components. Over three lessons you write one. Its smallest form uses reflection, which asks a class about itself at run time:

""" + pair(jv("TinyContainerDemo", "static Object build", "return constructor.newInstance") + "\n}", kt("TinyContainerDemo", "fun build", "return constructor.newInstance") + "\n}") + """

To build a part, build each thing that its constructor needs, and then call the constructor. In the demo, the price list and the seat finder both need a seating plan. By hand, the demo printed `new SeatingPlan` one time. By reflection, it printed:

```text
  new SeatingPlan
  new PriceList
  new SeatingPlan
  new SeatFinder
  new BoxOffice
```

`newInstance` makes a new object in each call, as `new` does, and the ten lines remember nothing. Now one plan can say that seat C12 is sold, and the other one does not know it.

The ten lines have four faults. Each part below repairs one:

- They have no list of the components.
- They take the first constructor, also when there are two.
- They never end when two parts need each other.
- They build a shared part again for each user of it.

Next action: run the box below, and give `build` a memory."""
L0 = ("The box office in two versions. By hand: the box office has a price list and a seat finder, and both point to the same seating plan. "
      "By reflection: the price list points to plan 1, and the seat finder points to plan 2.")
def d0(two):
    def draw(s, x, y):
        s.card(x + 100, y, 120, 34, "BoxOffice", "sky")
        s.line(x + 130, y + 38, x + 84, y + 64, "ln", True), s.line(x + 190, y + 38, x + 236, y + 64, "ln", True)
        s.card(x + 10, y + 70, 136, 34, "PriceList", "sky"), s.card(x + 174, y + 70, 136, 34, "SeatFinder", "sky")
        if two:
            s.line(x + 78, y + 108, x + 78, y + 134, "ln", True), s.line(x + 242, y + 108, x + 242, y + 134, "ln", True)
            s.card(x + 10, y + 140, 136, 34, "SeatingPlan 1", "lilac"), s.card(x + 174, y + 140, 136, 34, "SeatingPlan 2", "acc")
        else:
            s.line(x + 84, y + 108, x + 130, y + 134, "ln", True), s.line(x + 236, y + 108, x + 190, y + 134, "ln", True)
            s.card(x + 92, y + 140, 136, 34, "SeatingPlan", "lilac")
    return draw
A0, B0 = ("By hand", d0(False)), ("Ten lines of reflection", d0(True))
FIG0 = figure("Ten lines with no memory make a second seating plan", "The objects of the box office. An arrow goes from a part to a part that it needs.",
              compare(L0, 178, A0, B0), compare(L0, 178, A0, B0, wide=False), "From `TinyContainerDemo` on the test Mac.")

# ------------------------------------------------------------------ part 2
S1 = """Load the classes of a scan with `Class.forName(name, false, loader)`. The `false` keeps your start-up code off.

How does a container know its components? The plain way is a list: `new Container(List.of(BoxOffice.class, ...))`. The other way is a label in the source, the annotation `@Component`, and a search for the label. This search is a class path scan:

1. The container asks a class loader for the folder of a package: `loader.getResources("workbench/container/l01/demo/app")`. It gets one address for each place on the class path.
2. It lists the `.class` files there.
3. It loads each class, and looks for the label:

""" + pair("""Class<?> c = Class.forName(name, false, loader);           // load, and do not run the static initializer
if (c.isAnnotationPresent(Component.class)) components.add(c);""", """val c = Class.forName(name, false, loader)                 // load, and do not run the static initializer
if (c.isAnnotationPresent(Component::class.java)) components += c""") + """

`Class.forName(name)` with one argument also initializes the class. In a scan, that runs the static initializer of each class in the package. `ScanDemo` has two such classes. With `true`, these lines came in the middle of the scan, and no code used an archive:

```text
  AttendanceLog.<clinit>: opening the attendance file
  TicketArchive.<clinit>: loading 40,000 old tickets
```

A scan has a price that a list does not have. The package has 11 classes, and 9 of them are components. On """ + MACHINE + """, the scan loaded 311 classes. These are the 11, and many classes of the JDK that read folders and annotations. Each start pays for this again.

A scan can also find nothing, with no error. There are two usual causes:

- The label is not visible. An annotation needs `@Retention(RUNTIME)`. With the default, `CLASS`, the label is in the class file, but reflection does not see it. I changed this one word in `Component`, and the scan gave `components: []`.
- The JAR has no entries for its folders. `ScanDemo` packs the package two times. With folder entries, `getResources` found 1 address. With files only, it found 0.

The container of the lab takes a list, and the class `ClassScanner` can make this list from a scan. You get `ClassScanner` complete.

Next action: run the box below, and then change `false` to `true`."""
L1 = ("The scan of one class in two versions. With false: the scan finds the class file, loads the class, and reads the label. The static initializer does not run. "
      "With true: the scan finds the class file, loads the class, runs the static initializer, and then reads the label.")
def d1(init):
    def draw(s, x, y):
        s.card(x + 40, y, 240, 34, "find TicketArchive.class", "stone")
        s.line(x + 160, y + 38, x + 160, y + 54, "ln", True)
        s.card(x + 40, y + 60, 240, 34, "load the class", "stone")
        if init:
            s.line(x + 160, y + 98, x + 160, y + 114, "ln", True)
            s.card(x + 40, y + 120, 240, 34, "run its static initializer", "acc")
            s.line(x + 160, y + 158, x + 160, y + 174, "ln", True)
        else:
            s.line(x + 160, y + 98, x + 160, y + 174, "ln", True)
        s.card(x + 40, y + 180, 240, 34, "look for @Component", "sky")
    return draw
A1, B1 = ("forName(name, false, loader)", d1(False)), ("forName(name, true, loader)", d1(True))
FIG1 = figure("With `true`, the scan runs the start-up code of a class that nobody asked for", "The steps of a scan for one class file, from the top to the bottom.",
              compare(L1, 218, A1, B1), compare(L1, 218, A1, B1, wide=False), "From `ScanDemo` on the test Mac, with `INITIALIZE` as `false` and as `true`.")

# ------------------------------------------------------------------ part 3
S2 = """Take the constructor with `@Inject`, or the only public one. In each other case, refuse the class and say why.

The constructor of a component says what the component needs. But a class can have two constructors, and the documentation of `getConstructors()` promises no order. So "the first one" is a guess. The container of the lab has three rules:

1. If one public constructor has `@Inject`, take it.
2. If there is only one public constructor, take it.
3. If not, stop with a message: `PriceList has 2 public constructors; mark the one to use with @Inject`.

Kotlin makes rule 2 harder than it looks. Here is a class with a default value, in Java and in Kotlin:

""" + pair(jv("ConstructorsDemo", "public static class PriceList", "int feePercent") + "\n}", kt("ConstructorsDemo", "class CPriceList", "class CPriceList").replace("     //", " //")) + """

You wrote one constructor in Kotlin. The JVM has two, and `ConstructorsDemo` prints them:

```text
CPriceList:
  [CSeatingPlan arg0, int arg1]
  [CSeatingPlan arg0, int arg1, int arg2, DefaultConstructorMarker arg3]  synthetic
  picked [CSeatingPlan arg0, int arg1]
  refused: CPriceList needs int: No component provides int
```

The second one is synthetic: the compiler made it, and you did not write it. Kotlin callers use it when they leave `feePercent` out. The container ignores it with `isSynthetic()`.

Then the container takes your constructor, and it needs an `int`. No component is an `int`, so the container stops. It does not know your default value.

It is worse when each parameter has a default. Then the compiler also makes a constructor with no parameters, and copies `@Inject` to it. Now two constructors have the mark: `CPriceRules has 2 @Inject constructors; keep one`. So give no default value to a parameter that the container fills.

Look at the names in the output: `arg0`, `arg1`. A class file has the names of parameters only with the compiler option `-parameters` (`-java-parameters` in Kotlin). The types are always there. So the container looks for the type, and never for the name.

A parameter can also be an interface, such as `BookingClient`. Then the container takes the one component that implements it. If there is none, or if there are two, it stops with a message.

Next action: run the box below, and find the constructor that nobody wrote."""
L2 = ("One line of Kotlin, the class PriceList with a seating plan and a default fee of 3, gives two public constructors. The first takes a SeatingPlan and an int, and it is the one that you wrote. "
      "The second takes a SeatingPlan, an int, an int and a marker. It is synthetic, and the container ignores it.")
def two(wide):
    s = Svg(700, 156, L2) if wide else Svg(340, 236, L2)
    if wide:
        s.card(130, 8, 440, 44, "class PriceList(plan: SeatingPlan, fee: Int = 3)", "sky")
        s.line(270, 56, 200, 90, "ln-b"), s.line(430, 56, 500, 90, "ln-b")
        s.card(20, 96, 320, 52, "(SeatingPlan, int)", "mint", sub="you wrote it: the container takes it")
        s.card(360, 96, 320, 52, "(SeatingPlan, int, int, Marker)", "acc", sub="synthetic: the container ignores it")
        return s.svg()
    s.card(10, 8, 320, 54, "class PriceList(", "sky", sub="plan: SeatingPlan, fee: Int = 3)")
    s.line(170, 66, 170, 90, "ln-b")
    s.card(10, 96, 320, 52, "(SeatingPlan, int)", "mint", sub="you wrote it: take it")
    s.line(170, 152, 170, 170, "ln-b")
    s.card(10, 176, 320, 52, "(SeatingPlan, int, int, Marker)", "acc", sub="synthetic: ignore it")
    return s.svg()
FIG2 = figure("One line of Kotlin gives the container two public constructors", "The class in the source, and below it the constructors that reflection finds.",
              two(True), two(False), "From `ConstructorsDemo.kt` on the test Mac, Kotlin 2.4.21. `Marker` is `DefaultConstructorMarker`.")

# ------------------------------------------------------------------ part 4
S3 = """Put each component after the components that it needs. One walk through the constructors gives you this order, and it also finds each circle.

The walk is a short recursive method of `BeanGraph`, the class that knows which component needs which:

""" + pair(cut(f"{SOL}/BeanGraph.java", "private void visit", "order.add(c)") + "\n}", """private fun visit(c: Class<*>, done: MutableSet<Class<*>>, path: MutableSet<Class<*>>, order: MutableList<Class<*>>) {
    if (c in done) return                           // 1. already placed: shared dependencies appear once
    if (c in path) throw cycle(path, c)             // 2. we are back at a class we are still building
    path += c
    for (d in dependenciesOf(c)) visit(d, done, path, order)
    path -= c
    done += c
    order += c                                      // 3. post-order: after all of its dependencies
}""") + """

It goes down from a component to each thing that the component needs. It adds the component to the list only on the way back up. The name of this is a depth-first walk in post-order. The figure has the numbers for the box office: `BookingConfig` is the deepest part on the first path, so it comes first.

`done` has the components that are ready. With it, a shared part comes into the list one time.

`path` has the components that the walk is in now. When the walk reaches one of them again, the parts need each other in a circle. Think of three sheets of paper in the theatre. The rota needs the cast list, the cast list needs the rehearsal plan, and the rehearsal plan needs the rota. Nobody can write the first one. `GraphDemo` printed:

```text
cycle: Dependency cycle: Rota -> CastList -> RehearsalPlan -> Rota
```

When does the container do this walk? In its own constructor, before it builds one component. A circle, a missing component or a second `@Inject` then stops the program at its start, with a message. If the container checks later, the message comes with the first ticket of the evening.

The walk reads only constructors, and it runs none of them. The components themselves come later, when somebody asks for them. In the demo, nobody asked for the closing job. So the ticket archive did not print its line about 40,000 old tickets.

A circle is a fault in your design, and not in the container. The worked example below shows how to open one.

Next action: write the order of all nine components of the demo, and then run the box."""
L3 = ("The box office and the parts that it needs, with the number of each part in the creation order. BookingConfig is 1. RemoteBookingClient needs it and is 2. SeatingPlan is 3. PriceList needs it and is 4. "
      "SalesBook is 5. BoxOffice needs the parts 2, 4 and 5, and is 6.")
def graph(wide):
    s = Svg(700, 216, L3) if wide else Svg(340, 226, L3)
    if wide:
        s.card(250, 8, 200, 40, "6. BoxOffice", "sky")
        X, w, cls = (14, 245, 476), 210, "lbl"
        names = ("2. RemoteBookingClient", "4. PriceList", "5. SalesBook")
        deep = ("1. BookingConfig", "3. SeatingPlan")
        y1, y2 = 88, 168
        s.line(290, 52, 140, 82, "ln", True), s.line(350, 52, 350, 82, "ln", True), s.line(410, 52, 560, 82, "ln", True)
    else:
        s.card(95, 8, 150, 40, "6. BoxOffice", "sky")
        X, w, cls = (8, 121, 234), 98, "lbl sm"
        names = ("2. Booking", "4. Prices", "5. Sales")
        deep = ("1. Config", "3. Plan")
        y1, y2 = 92, 176
        s.line(125, 52, 64, 86, "ln", True), s.line(170, 52, 170, 86, "ln", True), s.line(215, 52, 276, 86, "ln", True)
    for x, n in zip(X, names):
        s.card(x, y1, w, 40, n, "sky", cls)
    for x, n, hue in zip(X, deep, ("acc", "sky")):
        s.line(x + w / 2, y1 + 44, x + w / 2, y2 - 6, "ln", True)
        s.card(x, y2, w, 40, n, hue, cls)
    return s.svg()
FIG3 = figure("The walk goes down from the box office, so the deepest part comes first", "An arrow goes from a part to a part that it needs. The number is the place in the creation order.",
              graph(True), graph(False), "From `GraphDemo` on the test Mac, without the three components that the box office does not need.")

# ------------------------------------------------------------------ part 5
S4 = """Do not keep the components of a container in a plain map. With eight threads you get eight seating plans. With the atomic method of the map, you can get an exception.

A component with one object for the full container is a singleton. Each user of it gets the same object, as with the seating plan. The opposite is a prototype: a new object for each request, such as the basket of one customer. Singletons have the hard problem, because the first request can come from many threads at the same moment.

The first idea is a `ConcurrentHashMap`: look for the object, and build it if it is not there. In `SingletonRaceDemo`, eight threads ask for one `SeatingPlan`, which takes 20 ms to build. On the test Mac, three runs of three printed:

```text
check-then-act on a map  constructor ran 8 times, threads saw 8 instance(s)
```

All eight threads looked before the first one had a result. This is check-then-act, the fault from the lesson on race conditions.

The second idea is `computeIfAbsent`. It builds a missing value in one step, and no second thread can come between:

""" + pair(jv("MapGraphDemo", "static Object build", "Object[] args").replace("   // changes MADE again", "") + "   // asks MADE again\n        return c.newInstance(args);\n    });\n}",
           kt("MapGraphDemo", "private fun build", "c.newInstance").replace("                 // changes the map again", "   // asks the map again") + "\n}") + """

But the function that builds the box office asks the same map for the price list. The documentation does not permit this: the function must not change the map. What occurs? `MapGraphDemo` wires five classes in 1,000 fresh copies. On the test Mac, 713 copies worked, and 287 stopped with `IllegalStateException: Recursive update`.

The map has 16 bins, and the hash code of a key gives its bin. During the build, the map locks the bin of the box office. If a key below it has the same bin, the map stops. The figure shows the two cases.

The hash code of a class comes from the JVM, and not from its name. The Kotlin twin makes this clear. With `-Xshare:auto`, it failed in each start. With `-Xshare:off`, it worked in each start. The code was the same. So a test with one set of flags can pass, and the same program can fail with another set.

Next action: run the box below two times, and then run `MapGraphDemo`."""
L4 = ("The 16 bins of a ConcurrentHashMap in two cases. Left: boxOffice is in bin 11, which is locked, and priceList goes into bin 15, so it works. "
      "Right: boxOffice is in bin 11, which is locked, and salesBook must also go into bin 11, so the map throws Recursive update.")
def d4(same):
    def draw(s, x, y):
        s.text(x + 160, y + 12, "the 16 bins of the map", "cap sm mute")
        for i in range(16):
            s.rect(x + 8 + i * 19, y + 22, 17, 34, "card " + ("butter" if i == 11 else "lilac" if i == 15 and not same else "stone"), rx=2)
        c11, c15 = x + 8 + 11 * 19 + 8.5, x + 8 + 15 * 19 + 8.5
        if same:
            s.line(c11 - 5, y + 86, c11 - 5, y + 62, "ln", True)
            s.card(x + 48, y + 90, 168, 34, "boxOffice: bin 11", "butter"), s.card(x + 48, y + 132, 168, 34, "salesBook: bin 11", "acc")
            s.line(x + 216, y + 149, c11 + 5, y + 149, "ln"), s.line(c11 + 5, y + 149, c11 + 5, y + 62, "ln", True)
            s.text(x + 160, y + 190, "Recursive update", "lbl")
        else:
            s.line(c11, y + 84, c11, y + 62, "ln", True), s.line(c15, y + 149, c15, y + 62, "ln", True)
            s.card(x + 48, y + 90, 168, 34, "boxOffice: bin 11", "butter"), s.card(x + 48, y + 132, 168, 34, "priceList: bin 15", "lilac")
            s.line(x + 216, y + 149, c15, y + 149, "ln")
            s.text(x + 160, y + 190, "it works", "lbl")
    return draw
A4, B4 = ("Two bins", d4(False)), ("One bin", d4(True))
FIG4 = figure("The build stops when the inner key has the bin of the outer key", "The map locks the bin of `boxOffice` (butter) until its value is ready. An arrow goes from a key to its bin.",
              compare(L4, 196, A4, B4), compare(L4, 196, A4, B4, wide=False), "From `SingletonRaceDemo` on the test Mac. The keys there are texts, so their bins are the same in each run.")

# ------------------------------------------------------------------ part 6
S5 = """Give each singleton a small object with its own lock: a cell. The cell looks, takes the lock, and looks again.

""" + pair(cut(f"{SOL}/SingletonCell.java", "public T get()", "return value;").replace("; if the factory threw, nothing is stored and the next call retries", "") + "\n}", """fun get(): T {
    instance?.let { return it }                      // 1. the fast path: one volatile read, no lock
    return synchronized(this) {
        instance ?: factory().also { instance = it }   // 2. check again, 3. publish
    }
}""") + """

In the same test with eight threads, the cell gave `constructor ran 1 times, threads saw 1 instance(s)`, in three runs of three.

This is double-checked locking, from the lesson on lazy initialization. Two details make it correct:

- The second look. A thread that waited for the lock finds the object of the thread before it.
- The field is `volatile`. A thread that sees the object without the lock then also sees all that the constructor wrote.

The container makes one cell for each singleton in its constructor, and puts the cells in a `Map.copyOf`. Nobody changes this map later. So the map needs no lock, and the `Recursive update` of the last part cannot occur.

The cell for `BoxOffice` keeps its lock while the container builds `PriceList`, and `PriceList` has a cell with a lock too. Can two threads wait for each other here? That needs a circle of locks. Each thread takes its locks along the arrows of the graph, and the container refused each circle at the start. So the check of the last walk also protects you from a deadlock.

And if a constructor fails? The cell stores nothing, and the next `get` tries again. One test of the lab does this two times, and it gets the original exception in each try.

A holder class from the same lesson is shorter, and the JVM does the lock. But you must write one holder for each component before you compile. This container learns its components only when it starts. In the last part of this capstone, a program writes the holders for you.

Next action: do the lab. You write four methods, and this cell is one of them."""
L5 = ("Two threads ask the cell for the seating plan. Thread 1 looks, finds nothing, and takes the lock. Thread 2 looks, finds nothing, and waits for the lock. Thread 1 builds the plan, stores it and gives the lock back. "
      "Thread 2 takes the lock, looks again, and finds the plan of thread 1.")
PA5 = [("Thread 1", "mint"), (("Cell of SeatingPlan", "Cell"), "butter"), ("Thread 2", "mint")]
R5 = [("call", 0, 1, ("looks: empty", "empty")), ("call", 2, 1, ("looks: empty", "empty")), ("call", 0, 1, ("takes the lock", "lock")),
      ("note", 2, ("waits for the lock", "waits"), "stone"), ("note", 0, ("builds the plan", "builds"), "mint"), ("call", 0, 1, ("stores it, gives the lock back", "stores")),
      ("call*", 2, 1, ("looks again: the plan is there", "looks again")), ("reply", 1, 2, ("the plan of thread 1", "plan"))]
FIG5 = figure("The second look finds the plan that the other thread built", "Two threads ask at the same moment. Time goes from the top to the bottom.",
              sequence(L5, PA5, R5), sequence(L5, PA5, R5, wide=False), "One order of the steps that the code permits. In `SingletonRaceDemo`, eight threads did this, and the constructor ran one time.")

# ------------------------------------------------------------------ worked example and drill: compiled and run by scratch/w/cap4-01
W1J = """@Component
public class BoxOffice {
    private final SoldSeats sold = new SoldSeats();        // nobody else can see it
    private final SeatFinder finder;
    public BoxOffice(SeatFinder finder) { this.finder = finder; }
    public String sellBestSeat() { String seat = finder.bestFreeSeat(); sold.add(seat); return seat; }
    public boolean isSold(String seat) { return sold.contains(seat); }
}

@Component
public class SeatFinder {
    private final BoxOffice office;
    public SeatFinder(BoxOffice office) { this.office = office; }
    public String bestFreeSeat() {
        return SEATS.stream().filter(s -> !office.isSold(s)).findFirst().orElseThrow();
    }
}"""
W1K = """@Component
class BoxOffice(private val finder: SeatFinder) {
    private val sold = SoldSeats()                         // nobody else can see it
    fun sellBestSeat(): String = finder.bestFreeSeat().also { sold.add(it) }
    fun isSold(seat: String): Boolean = sold.contains(seat)
}

@Component
class SeatFinder(private val office: BoxOffice) {
    fun bestFreeSeat(): String = SEATS.first { !office.isSold(it) }
}"""
W2J = """@Component
public class SoldSeats {
    private final Set<String> seats = ConcurrentHashMap.newKeySet();
    public void add(String seat) { seats.add(seat); }
    public boolean contains(String seat) { return seats.contains(seat); }
}

@Component
public class SeatFinder {
    private final SoldSeats sold;
    public SeatFinder(SoldSeats sold) { this.sold = sold; }
    public String bestFreeSeat() { return SEATS.stream().filter(s -> !sold.contains(s)).findFirst().orElseThrow(); }
}

@Component
public class BoxOffice {
    private final SoldSeats sold;
    private final SeatFinder finder;
    public BoxOffice(SoldSeats sold, SeatFinder finder) { this.sold = sold; this.finder = finder; }
    public String sellBestSeat() { String seat = finder.bestFreeSeat(); sold.add(seat); return seat; }
}"""
W2K = """@Component
class SoldSeats {
    private val seats = ConcurrentHashMap.newKeySet<String>()
    fun add(seat: String) { seats += seat }
    fun contains(seat: String): Boolean = seat in seats
}

@Component
class SeatFinder(private val sold: SoldSeats) {
    fun bestFreeSeat(): String = SEATS.first { !sold.contains(it) }
}

@Component
class BoxOffice(private val sold: SoldSeats, private val finder: SeatFinder) {
    fun sellBestSeat(): String = finder.bestFreeSeat().also { sold.add(it) }
}"""
DRILL_J = """static List<String> creationOrder(Map<String, List<String>> needs) {
    List<String> order = new ArrayList<>();
    Set<String> done = new HashSet<>();
    for (String name : needs.keySet()) visit(name, needs, done, new LinkedHashSet<>(), order);
    return order;
}

static void visit(String name, Map<String, List<String>> needs, Set<String> done,
                  LinkedHashSet<String> path, List<String> order) {
    if (done.contains(name)) return;                       // ready: this is not a circle
    if (path.contains(name)) {                             // back at a name that the walk is still in
        List<String> loop = new ArrayList<>(path);
        loop = loop.subList(loop.indexOf(name), loop.size());
        throw new IllegalStateException("cycle: " + String.join(" -> ", loop) + " -> " + name);
    }
    path.add(name);
    for (String dep : needs.getOrDefault(name, List.of())) visit(dep, needs, done, path, order);
    path.remove(name);
    done.add(name);
    order.add(name);                                       // after each thing that it needs
}"""
DRILL_K = """fun creationOrder(needs: Map<String, List<String>>): List<String> {
    val order = mutableListOf<String>()
    val done = mutableSetOf<String>()
    val path = linkedSetOf<String>()

    fun visit(name: String) {
        if (name in done) return                           // ready: this is not a circle
        if (name in path) {                                // back at a name that the walk is still in
            val loop = path.dropWhile { it != name } + name
            throw IllegalStateException("cycle: " + loop.joinToString(" -> "))
        }
        path += name
        needs[name].orEmpty().forEach(::visit)
        path -= name
        done += name
        order += name                                      // after each thing that it needs
    }

    needs.keys.forEach(::visit)
    return order
}"""

# ------------------------------------------------------------------ the record
L = {
 "id": "cap4-01", "format": 2,
 "title": "Wire classes by reflection",
 "minutes": 67,
 "goal": "By the end, you can write a small dependency injection container. It finds its components, takes one constructor of each, puts them in an order that works, and names each circle. It builds each shared part one time, also when many threads ask at once.",
 "before": [{"id": "cls-01", "idea": "Loading a class and running its static initializer are two steps. `Class.forName(name)` does both."},
            {"id": "jmm-05", "idea": "Double-checked locking needs a `volatile` field and a second check under the lock."},
            {"id": "conc-06", "idea": "A deadlock needs a circle of threads, where each one waits for a lock of the next one."}],
 "warmup": {
  "q": "`PriceList` and `SeatFinder` each take a `SeatingPlan` in their constructor, and `BoxOffice` takes both. A container of ten lines builds `BoxOffice`. For each constructor, it first builds the parameters in the same way. How many `SeatingPlan` objects does it make?",
  "options": ["One: the JVM uses the same object for the same class", "Two: one for each constructor that needs it", "Three: one for each other class", "None, until somebody calls a method of `SeatingPlan`"],
  "answer": 1,
  "why": "On the test Mac, `TinyContainerDemo` printed `new SeatingPlan` two times. Each call of a constructor makes a new object. To share one plan, the container must remember what it made."
 },
 "sections": [
  {"h": "Two seating plans for one theatre", "body": S0, "figure": FIG0,
   "try": {"title": "Give the ten lines a memory", "minutes": 4,
    "steps": ["Run the command of the box from the `labs` folder. Count the lines with `new SeatingPlan` in each half.",
              "Add `static final java.util.Map<Class<?>, Object> MADE = new java.util.HashMap<>();` above `build`.",
              "In `build`, return the object from `MADE` if it is there. If not, put the new object into it.",
              "Run it again, and compare. Then undo the change."],
    "code": demo("TinyContainerDemo"),
    "expect": "By hand, `new SeatingPlan` comes one time. By reflection, it comes two times. With the map, it comes one time in each half. This map works for one thread only. The fifth part shows what occurs with eight."}},
  {"h": "A scan loads each class to read its label", "body": S1, "figure": FIG1,
   "refs": [{"title": "Class.forName with three arguments (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Class.html", "kind": "docs"},
            {"title": "ClassLoader.getResources (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/ClassLoader.html", "kind": "docs"}],
   "try": {"title": "Run start-up code by accident", "minutes": 4,
    "steps": ["Run the command of the box. Do you see a line of `TicketArchive` or of `AttendanceLog`?",
              "Change `INITIALIZE = false` to `true`, and run it again.",
              "Undo the change. Then read the last two lines of the output, and say which JAR a scan cannot read."],
    "code": demo("ScanDemo"),
    "expect": "With `false`, no static initializer runs. The scan finds nine components, and `PriceFormat` and the interface `BookingClient` are not in the list. It loads 311 classes, and the Kotlin twin loads 228, because that program loaded more classes before the scan. With `true`, the two lines with `<clinit>` come before the list. `app-files-only.jar` gives 0 addresses."}},
  {"h": "One constructor, and no guess", "body": S2, "figure": FIG2,
   "refs": [{"title": "Classes and constructors (Kotlin documentation)", "url": "https://kotlinlang.org/docs/classes.html", "kind": "docs"}],
   "try": {"title": "Find the constructor that nobody wrote", "minutes": 4,
    "steps": ["Run the command of the box. For each class, count the constructors that you wrote and the ones that it prints.",
              "Run the Java twin. Which class does the container refuse there?",
              "In `CPriceRules`, remove `= 3`, and run the Kotlin demo again. Which line of that class is different? Undo the change."],
    "code": demo("ConstructorsDemo", "kotlin"),
    "expect": "`CPriceList` has two constructors, and one is synthetic. `CPriceRules` has three, and two of them have `@Inject`. The Java twin refuses `PriceList`, because it has two constructors with no mark. With no default value, `CPriceRules` has one constructor, and the message is `CPriceRules needs int: No component provides int`."}},
  {"h": "Each part after the parts that it needs", "body": S3, "figure": FIG3,
   "try": {"title": "Guess the order, then make a circle", "minutes": 5,
    "steps": ["Read `GraphDemo`. The scan gives the components in the order of their names. Write the creation order of all nine.",
              "Run the command of the box, and compare. Then run the Kotlin twin, which also shows two refusals.",
              "In `app/SalesBook.java`, change the constructor to `public SalesBook(BoxOffice office) {}`. Guess the message, and run the demo.",
              "Undo the change."],
    "code": demo("GraphDemo"),
    "expect": "The order is `[AttendanceLog, BookingConfig, RemoteBookingClient, SeatingPlan, PriceList, SalesBook, BoxOffice, TicketArchive, ClosingJob]`. The walk starts with `AttendanceLog`, the first name, and it needs nothing. With your change, the program stops with `Dependency cycle: BoxOffice -> SalesBook -> BoxOffice`."}},
  {"h": "A map gives eight plans, or an exception", "body": S4, "figure": FIG4,
   "refs": [{"title": "ConcurrentHashMap.computeIfAbsent (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/ConcurrentHashMap.html", "kind": "docs"}],
   "try": {"title": "Race for the first seating plan", "minutes": 4,
    "steps": ["Read `SingletonRaceDemo`. For each of the first two lines, guess how many times the constructor runs.",
              "Run the command of the box two times, and compare the runs.",
              "Run `" + run("MapGraphDemo") + "`. It starts six more JVMs. How many of the 1,000 copies fail?",
              "Run `MapGraphDemoKt` in the same way. Compare its lines for `-Xshare:auto` and `-Xshare:off`."],
    "code": demo("SingletonRaceDemo"),
    "expect": "The map gives 8 constructor calls and 8 objects, and the cell gives 1 and 1. `salesBook` has bin 11, the bin of `boxOffice`, so that line ends with `Recursive update`. On the test Mac, `MapGraphDemo` failed in 287 of 1,000 copies, and the Kotlin twin in 269. The numbers were the same in each run. Your JDK can give different ones."}},
  {"h": "One cell for each shared part", "body": S5, "figure": FIG5}
 ],
 "analogy": "Picture the theatre one hour before the doors open. Each desk in the hall has a card that says what it needs. The card of the box office says: the booking link, the price list, the sales book. The card of the price list says: the seating plan. The manager reads all the cards first. Then she puts out each desk after the things that it needs, and she hangs up one seating plan for all.\n\nThe container is the manager, each desk is a component, and each card is a constructor. The seating plan on the wall is a singleton.\n\nThe picture breaks in one place. If two cards need each other, a manager thinks of something. A container must not do that. It cannot know what you want, so it says no, and it names the two cards.",
 "in_your_world": "Spring scans your packages at each start and reads the labels by reflection, as this container does. Quarkus finds its beans in the build, and a start reads the result. (Source: the Quarkus CDI guide.)\n\nYou also know the messages. \"The dependencies of some of the beans in the application context form a cycle\" is the walk of the fourth part. \"No qualifying bean of type\" is the missing component of the third part.\n\nSearch your code for `getInstance()`, and for a constructor with `new` in it. Each one is a class that makes its own seating plan.",
 "mistake": "The usual mistake is a constructor that works: it opens a connection, reads a file or starts a thread. Then the container can fail in the middle of the wiring, at the first request, and far from the cause.\n\nLet a constructor only store its parameters. Do the work in a method that the program calls after the wiring. Then the wiring does no work that can fail, and a test can wire the same parts.",
 "compare": {
  "title": "One class with an optional fee, in Java and in Kotlin",
  "java": {"title": "PriceList.java", "src": """@Component
public class PriceList {
    private final SeatingPlan plan;
    private final int feePercent;

    @Inject                                    // two public constructors: say which one
    public PriceList(SeatingPlan plan) {
        this(plan, 3);
    }

    public PriceList(SeatingPlan plan, int feePercent) {
        this.plan = plan;
        this.feePercent = feePercent;
    }
}"""},
  "kotlin": {"title": "PriceList.kt", "src": """@Component
class PriceList(private val plan: SeatingPlan, private val feePercent: Int) {

    @Inject                                    // a second constructor, and no default value
    constructor(plan: SeatingPlan) : this(plan, 3)
}"""},
  "note": "The two classes have the same two constructors, and the container takes the one with the mark. A test can use the other one.\n\nThe short Kotlin form is `feePercent: Int = 3`. It is good for callers in Kotlin, and bad for a container: it makes a synthetic constructor, and the real one needs an `int`.\n\nThe Kotlin class is also `final`. Here this changes nothing. In the lesson on interceptors of this capstone it is the main problem."
 },
 "worked": {
  "title": "Open a circle that the container found",
  "steps": [
   {"say": "The container stops with `Dependency cycle: BoxOffice -> SeatFinder -> BoxOffice`. Read the two classes. What does each one need from the other?",
    "code": W1J, "lang": "java", "alt_lang": "kotlin", "alt_code": W1K},
   {"say": "`SeatFinder` does not need a box office. It needs to know which seats are sold. That list is in `SoldSeats`, and `BoxOffice` hides it. The circle is there only because the list has no place of its own.", "code": "", "lang": ""},
   {"say": "Make the list a component. Both classes now need the list, and no arrow goes back. The container accepts them, in the order `SoldSeats`, `SeatFinder`, `BoxOffice`.",
    "code": W2J, "lang": "java", "alt_lang": "kotlin", "alt_code": W2K},
   {"say": "Sometimes two parts must call each other. Then a framework can give you a lookup in place of the object, such as `Provider<BoxOffice>` of Jakarta. You call `get()` on it later, in a method. First try to split the class, as here.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "Write the four methods of the container",
  "minutes": 20,
  "files": [f"{SRC}/main/java/workbench/container/l01/{f}.java" for f in ("Constructors", "BeanGraph", "SingletonCell", "Container")],
  "run": "./gradlew :container:test --tests 'workbench.container.l01.*' --offline",
  "steps": [
   "Run the tests from the `labs` folder. Eleven of twelve fail. The one that passes tests `ClassScanner`, which you get complete.",
   "Write `Constructors.pick`. Remove the synthetic constructors first, and then use the three rules. Now five tests pass.",
   "Write `BeanGraph.creationOrder` with a set of ready classes and a path. Now eight tests pass.",
   "Write `SingletonCell.get` with the two looks. No new test passes yet, because nothing calls it.",
   "In `Container`, write `create` and `instanceOf`. Run the tests three times: all twelve pass."
  ],
  "hints": [
   "In `creationOrder`, look in the ready set before you look in the path. A class that two components need is not a circle.",
   "`newInstance` puts the exception of a constructor into an `InvocationTargetException`. The test wants the original one, so use `e.getCause()`.",
   "In `create`, change each class of `graph.dependenciesOf(component)` into an object with `instanceOf`. Then pass the array to `newInstance`."
  ],
  "done_when": "All twelve tests in `WiringTest` pass in three runs, one after the other."
 },
 "drill": {
  "title": "The creation order, from memory",
  "minutes": 5,
  "prompt": "Close this page. `needs` is a map from the name of a component to the names that it needs. Write `creationOrder(needs)`. It returns each name after the names that it needs, and throws `IllegalStateException(\"cycle: a -> b -> a\")` for a circle. Then compare. What goes wrong if you look in the path before you look in the ready set?",
  "answer": {"lang": "java", "src": DRILL_J, "alt": {"lang": "kotlin", "src": DRILL_K}}
 },
 "recap": [
  "A container reads the constructors and builds your objects. It must remember what it built, or two parts get two seating plans.",
  "A scan loads each class of a package. Use `Class.forName(name, false, loader)`, and give the label `@Retention(RUNTIME)`.",
  "Take the constructor with `@Inject` or the only public one. Ignore the synthetic ones of Kotlin, and give no default value to an injected parameter.",
  "Add a component to the order after the components that it needs. A class that is on the path again is a circle.",
  "A map with check-then-act made eight objects. A recursive `computeIfAbsent` failed in 287 of 1,000 copies.",
  "A cell with two looks and a `volatile` field builds one object. With no circle in the graph, its locks cannot make a deadlock."
 ],
 "quiz": [
  {"q": "Your scan calls `Class.forName(name)`, with one argument, for each class of a package. `TicketArchive` has `static final List<Ticket> OLD = loadFromDisk();`, and no code uses it. When does `loadFromDisk()` run?",
   "options": ["Never, because no code uses the class", "In the scan, because this call also initializes the class", "When the JIT compiler compiles the class", "In the scan, but only if the class has `@Component`"],
   "answer": 1,
   "why": "The call with one argument loads the class and runs its static initializer. The scan looks for the label only after that, so the label changes nothing. `Class.forName(name, false, loader)` does not run it.",
   "from": "cls-01"},
  {"q": "A container matches each constructor parameter by its name, from `Parameter.getName()`. You compile `BoxOffice(BookingClient booking, SalesBook book)` with the default options. Which names does it see?",
   "options": ["`arg0` and `arg1`", "`booking` and `book`", "`bookingClient` and `salesBook`", "None: the call throws an exception"],
   "answer": 0,
   "why": "The class file has the types of the parameters. It has the names only with the option `-parameters`. Without it, reflection makes the names `arg0` and `arg1`. So the container of the lab looks for the type."},
  {"q": "Which of these Kotlin classes can the container of the lab build, if `SeatingPlan` is a component?",
   "options": ["`class Prices(val plan: SeatingPlan, val fee: Int = 3)`", "`class Prices @Inject constructor(val fee: Int = 3)`", "`class Prices(val plan: SeatingPlan, val fee: Int)`", "`class Prices(val plan: SeatingPlan)`"],
   "answer": 3,
   "why": "The first and the third class need an `int`, and no component provides one. A default value does not help, because the container does not know it. The second class has two constructors with `@Inject`."},
  {"q": "`SalesBook` needs `AttendanceLog`, `AttendanceLog` needs `BoxOffice`, and `BoxOffice` needs `SalesBook`. The list is `[SalesBook, BoxOffice, AttendanceLog]`. Which message do you get?",
   "options": ["`Dependency cycle: SalesBook -> AttendanceLog -> BoxOffice -> SalesBook`", "`Dependency cycle: BoxOffice -> SalesBook -> AttendanceLog -> BoxOffice`", "`Dependency cycle: SalesBook -> BoxOffice -> AttendanceLog -> SalesBook`", "None: the program ends with a `StackOverflowError`"],
   "answer": 0,
   "why": "The walk starts with the first class of the list and follows the constructors: `SalesBook`, `AttendanceLog`, `BoxOffice`. Then it comes back to `SalesBook`, which is on the path. With no path, the walk never ends, and the stack overflows."},
  {"q": "A colleague writes the cell with two looks, but the field `instance` is not `volatile`. What can go wrong?",
   "options": ["Two threads can each build an object", "The locks of two cells can make a deadlock", "A thread can see the object before it sees its fields", "Nothing, because the second look has the lock"],
   "answer": 2,
   "why": "The lock makes sure that only one thread builds. But the first look has no lock. Without `volatile`, it has no link to the writes of the constructor, so it can give out a half-built object.",
   "from": "jmm-05"}
 ],
 "flashcards": [
  {"front": "Why must a container remember the objects that it built?", "back": "Each call of a constructor makes a new object. Without a memory, two components that need the same part get two of them."},
  {"front": "What does the `false` in `Class.forName(name, false, loader)` do?", "back": "The class is loaded, and its static initializer does not run."},
  {"front": "Why does a scan not find your annotation, with no error?", "back": "It has no `@Retention(RUNTIME)`. With the default `CLASS`, reflection does not see it."},
  {"front": "`class Prices(val plan: SeatingPlan, val fee: Int = 3)`: how many public constructors does reflection find?", "back": "Two: `(SeatingPlan, int)`, and a synthetic one for the default value."},
  {"front": "How does a depth-first walk find a circle?", "back": "It keeps the path of the classes that it is in. A class that is on the path again closes a circle."},
  {"front": "Why can a recursive `computeIfAbsent` fail with `Recursive update`?", "back": "The map locks the bin of the outer key. An inner key with the same bin needs that bin too."},
  {"front": "Why can the nested locks of the cells not make a deadlock?", "back": "Each thread takes its locks along the arrows of the graph, and the container refused each circle."}
 ],
 "terms": [
  {"term": "Dependency injection", "plain": "A class gets the objects that it needs from outside, usually through its constructor."},
  {"term": "Container", "plain": "A program that builds your objects and gives each one the objects that it needs."},
  {"term": "Component", "plain": "A class that the container builds. Frameworks call the object a bean."},
  {"term": "Reflection", "plain": "Code that asks a class about its constructors and methods, and calls them, as the program runs."},
  {"term": "Class path scan", "plain": "A search for classes with a label: list the class files of a package, and load each one."},
  {"term": "Creation order", "plain": "A list of the components, where each one comes after the components that it needs."},
  {"term": "Singleton and prototype", "plain": "One object for the full container, or a new object for each request."},
  {"term": "Synthetic", "plain": "Made by the compiler, and not written by you."}
 ],
 "explain_back": {
  "prompt": "A colleague asks: \"Why does the container look at the full graph at the start? It can build each object at the first `get`.\" Say in your own words what the walk gives you, and what the container still does later.",
  "answer": "The walk reads only the constructors, so it takes little time and runs none of your code. It shows three faults: a component that nobody provides, a constructor that the container cannot choose, and a circle. With the check at the start, the program stops with a message before the first customer. Without it, the first request that touches the bad part fails. The container still builds each singleton at its first use. So a constructor that throws can surprise you later, and that is why a constructor only stores its parameters."
 },
 "deeper": {
  "minutes": 5,
  "body": "A container for production adds three things to this graph.\n\n- Qualifiers. Two components implement one interface, and the parameter says which one it wants, for example with `@Named`.\n- Generic types. `Repository<Show>` and `Repository<Seat>` are two different needs. The container of the lab sees only `Repository`.\n- Lookups. A `Provider<T>` in a constructor gives you the object later, when you call `get()`.\n\nEach of them makes the walk harder.\n\nSpring can also open some circles that this container refuses. It makes the object first, and fills its fields later, so a second object can get the first one before it is ready. This needs injection into a field or a setter.\n\nWith constructors it is not possible, because the object is not there before its constructor gets the parameters. Since Spring Boot 2.6, the default is to refuse each circle. The setting `spring.main.allow-circular-references=true` permits them again. (Not measured on the test Mac. Source: the release notes of Spring Boot 2.6.)"
 },
 "sources": [
  {"title": "Class (Java SE 25 API): forName and getConstructors", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Class.html"},
  {"title": "ConcurrentHashMap (Java SE 25 API): computeIfAbsent", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/ConcurrentHashMap.html"},
  {"title": "Classes and constructors (Kotlin documentation)", "url": "https://kotlinlang.org/docs/classes.html"},
  {"title": "Quarkus: Contexts and Dependency Injection", "url": "https://quarkus.io/guides/cdi-reference"},
  {"title": "Spring Boot 2.6 release notes: circular references", "url": "https://github.com/spring-projects/spring-boot/wiki/Spring-Boot-2.6-Release-Notes"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/cap401_stage.py)
from cap401_stage import STAGE
L["stage"] = STAGE
if __name__ == "__main__":
    save(L, 6)
