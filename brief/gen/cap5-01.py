"""Lesson cap5-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cap5-01.py

Each output in this lesson comes from a run of a lab demo, a lab test or a build of :injector:app on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, KSP 2.3.14, KotlinPoet 2.4.0, Gradle with
--offline). The runs are listed in brief/retrofit/cap5-01.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure

UNIT = "l01"
SRC, APP = "labs/injector/src", "labs/injector/app/src"
J, K = f"{SRC}/demo/java/workbench/injector/{UNIT}/demo", f"{SRC}/demo/kotlin/workbench/injector/{UNIT}/demo"
SOL = f"{SRC}/solution/kotlin/workbench/injector/{UNIT}"
AJ, AK = f"{APP}/{UNIT}/java/workbench/injector/app/{UNIT}", f"{APP}/{UNIT}/kotlin/workbench/injector/app/{UNIT}"
MACHINE = "the test Mac (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, KSP 2.3.14)"
read = lambda p: (ROOT / p).read_text()
def demo(name, app=False):
    """A Kotlin demo and its Java twin, read from the lab files. The Java twin has the name <name>Java."""
    j, k = (AJ, AK) if app else (J, K)
    task, pkg = (":injector:app:demo", f"workbench.injector.app.{UNIT}") if app else (":injector:demo", f"workbench.injector.{UNIT}.demo")
    run = lambda cls: f"./gradlew -q {task} -Pmain={pkg}.{cls} --offline"
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{k}/{name}.kt"), "run": run(name + "Kt"), "file": f"{k}/{name}.kt",
            "alt": {"lang": "java", "title": f"{name}Java.java", "src": read(f"{j}/{name}Java.java"), "run": run(name + "Java"), "file": f"{j}/{name}Java.java"}}
def cut(path, first, last, skip=0):
    """The lines of a file from the line that contains `first` to the next line that contains `last`, with no indent."""
    rows = read(path).splitlines()
    a = [i for i, r in enumerate(rows) if first in r][skip]
    b = next(i for i, r in enumerate(rows) if i >= a and last in r)
    return textwrap.dedent("\n".join(rows[a:b + 1]))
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
S0 = """Let each class say in its constructor what it needs. Then a program can read the constructors and write the code that connects the classes.

The example is MoveMate, a small app for the day when a family moves to a new house. The truck needs a driver, and the driver needs the route. Each packer needs a roll of tape. By hand, the code is this:

""" + pair("""Route route = new Route();
Driver driver = new Driver(route);
Truck truck = new Truck(driver);
Crew crew = new Crew(truck, new Packer(new TapeRoll()), new Packer(new TapeRoll()));
MovingDay day = new MovingDay(crew, route);""", """val route = Route()
val driver = Driver(route)
val truck = Truck(driver)
val crew = Crew(truck, Packer(TapeRoll()), Packer(TapeRoll()))
val day = MovingDay(crew, route)""") + """

An object that another object needs is a dependency. This code gives the dependencies from outside, through the constructor. That is dependency injection, the same idea as in the container of Part 4.

Five lines are easy. With 80 classes, somebody adds a parameter to `Truck`, and the code breaks. Or it compiles, and it has two trucks.

Three annotations give a program the facts that it needs:

""" + pair("""@Singleton
public class Truck {
    private final Driver driver;

    @Inject                                   // build me with this constructor
    public Truck(Driver driver) { this.driver = driver; }
}

@Component                                    // what the app asks for
public interface MovingDayComponent {
    MovingDay movingDay();
    Truck truck();
}""", """@Singleton
class Truck @Inject constructor(val driver: Driver)    // build me with this constructor

@Component                                              // what the app asks for
interface MovingDayComponent {
    fun movingDay(): MovingDay
    fun truck(): Truck
}""") + """

An `@Inject` constructor is a binding: it says how to get an object of one type. `@Singleton` says that all share one object. With no `@Singleton`, each request gets a new object. The figure shows the two cases.

The word "component" has another meaning here than in Part 4. There, each class was a component. Here, the component is the one interface that lists what the app asks for, and the class that implements it.

In Part 4, the container read the annotations at each start. In this capstone, a KSP processor reads them in the build, and writes Kotlin code.

Next action: look at the figure, and say which of the two cases is the truck."""
L0 = ("Two classes that need the same type. With Singleton, the driver and the moving day get the same route. "
      "With no Singleton, the kitchen packer and the bedroom packer each get a tape roll of their own.")
def d0(shared):
    def draw(s, x, y):
        a, b = ("Driver", "MovingDay") if shared else ("Packer 1", "Packer 2")
        s.card(x + 14, y, 134, 38, a, "sky"), s.card(x + 172, y, 134, 38, b, "sky")
        if shared:
            s.card(x + 93, y + 96, 134, 38, "Route", "acc")
            s.line(x + 81, y + 42, x + 130, y + 90, "ln", True), s.line(x + 239, y + 42, x + 190, y + 90, "ln", True)
        else:
            s.card(x + 14, y + 96, 134, 38, "TapeRoll #1", "butter"), s.card(x + 172, y + 96, 134, 38, "TapeRoll #2", "butter")
            s.line(x + 81, y + 42, x + 81, y + 90, "ln", True), s.line(x + 239, y + 42, x + 239, y + 90, "ln", True)
    return draw
A0, B0 = ("@Singleton: one object for all", d0(True)), ("No @Singleton: a new one each time", d0(False))
FIG0 = figure("A singleton is shared, and each packer gets a tape roll of its own", "An arrow goes from a class to the object that it gets.",
              compare(L0, 140, A0, B0), compare(L0, 140, A0, B0, wide=False), "The classes of `labs/injector/app/src/l01`. The numbers of the rolls are from `MovingDayApp`.")

# ------------------------------------------------------------------ part 2
S1 = """Write one small piece of code for each `@Inject` class: a factory. A factory has one function, and this function calls the constructor.

A processor writes it. The processor asks KSP for each symbol with `@Inject`, checks it, reads the parameters, and writes a file. KSP runs before the Kotlin compiler, and then the compiler compiles the new file with your own code. Java has had the same tool since Java 6: an annotation processor that javac runs.

This is the loop of the processor, with the Java one next to it:

""" + pair("""for (Element element : round.getElementsAnnotatedWith(Inject.class)) {          // 1. find
    if (element.getKind() != ElementKind.CONSTRUCTOR) { /* error */ continue; }  // 2. check
    ExecutableElement constructor = (ExecutableElement) element;
    for (VariableElement p : constructor.getParameters()) { /* ... */ }          // 3. read
    Writer out = processingEnv.getFiler()                                         // 4. write
            .createSourceFile(pkg + "." + name + "Factory", type).openWriter();
}""", """val (ready, later) = resolver.getSymbolsWithAnnotation(INJECT).toList()       // 1. find
    .partition { it.validate(apiFeatures = apiFeatures) }
for (symbol in ready) {
    val binding = checked(symbol) ?: continue                                    // 2. check
    factoryFile(binding)                                                         // 3. read
        .writeTo(codeGenerator, Dependencies(aggregating = false, binding.declaration.containingFile!!))   // 4. write
}
return later                                                                     // for the next round""") + """

`@Inject` can be in two places. On a constructor, KSP gives you a function. On the class, KSP gives you a class, and the processor takes its primary constructor. The function `checked` makes one `Binding` from each of them: the class and its constructor.

`FactoryDemo` runs the processor on three classes and prints the files. This is the one for `Driver`:

```text
--- movemate/DriverFactory.kt
// Generated by FactoryProcessor from Driver. Do not edit.
package movemate

public object DriverFactory {
  public fun create(route: Route): Driver = Driver(route)
}
```

`create` takes what the constructor takes, and nothing more. KotlinPoet writes the text, and you give it the names and the types.

Some classes cannot have a factory: an interface, an abstract class, a class with a private constructor. Then the processor calls `logger.error` with the symbol, and the build stops with the file and the line.

The app has seven classes, so it gets seven factories. But no factory says when to call it. The driver needs a route first.

Next action: run the box below, and compare the Kotlin factory with the Java one."""
L1 = ("The Driver class in the source, and the generated DriverFactory below it. The class name Driver gives the name DriverFactory. "
      "The constructor parameter route gives the parameter of create, and the call Driver(route) is the body.")
def anatomy(wide):
    if wide:
        s = Svg(700, 196, L1)
        s.text(350, 18, "you write", "cap")
        s.card(116, 28, 190, 40, "class Driver", "sky"), s.card(394, 28, 190, 40, "(val route: Route)", "sky")
        s.card(14, 112, 208, 40, "object DriverFactory", "mint"), s.card(246, 112, 208, 40, "create(route: Route)", "acc"), s.card(478, 112, 208, 40, "= Driver(route)", "mint")
        s.line(180, 72, 134, 106, "ln", True), s.line(455, 72, 382, 106, "ln", True), s.line(530, 72, 572, 106, "ln", True)
        s.text(350, 180, "the processor writes", "cap")
        return s.svg()
    s = Svg(340, 262, L1)
    s.text(170, 18, "you write", "cap")
    s.card(8, 28, 156, 40, "class Driver", "sky"), s.card(176, 28, 156, 40, "(val route: Route)", "sky", "lbl sm")
    s.card(8, 112, 156, 56, "DriverFactory", "mint"), s.card(176, 112, 156, 56, "create(", "acc", "lbl sm", sub="route: Route)")
    s.card(92, 196, 156, 36, "= Driver(route)", "mint")
    s.line(86, 72, 86, 106, "ln", True), s.line(254, 72, 254, 106, "ln", True)
    s.line(220, 172, 200, 190, "ln", True)
    s.text(170, 254, "the processor writes", "cap")
    return s.svg()
FIG1 = figure("The constructor gives each part of the factory", "Above is the class `Driver`, and below it are the parts of `DriverFactory.kt`.",
              anatomy(True), anatomy(False), "From `FactoryDemo` on the test Mac.")

# ------------------------------------------------------------------ part 3 (the video belongs here: index 2)
S2 = """Write a class into the plan when the walk leaves it. Then each class comes after all the classes that it needs.

The second processor writes the component. It starts at the functions of your `@Component` interface, and it follows the constructors down. `MovingDay` needs `Crew`, `Crew` needs `Truck`, `Truck` needs `Driver`, and `Driver` needs `Route`. `Route` needs nothing, so it is the first class in the plan.

This is the walk that the container of Part 4 does too: depth first, in post-order. Here it runs in the build, and it reads the constructors from KSP:

""" + pair("""// the same walk over a map: each class, and what its constructor needs
void visit(String name, Map<String, List<String>> needs, LinkedHashSet<String> order) {
    if (order.contains(name)) return;                       // already in the plan: shared
    for (String n : needs.get(name)) visit(n, needs, order);
    order.add(name);                                        // after all that it needs
}""", cut(f"{SOL}/Bindings.kt", "fun visit(binding", "order[binding.key]") + "\n}") + """

`need` finds the binding for the type of a parameter. If there is none, it reports an error. The last part shows this error.

For the app, the order is `Route`, `Driver`, `Truck`, `TapeRoll`, `Packer`, `Crew`, `MovingDay`. The walk meets `Route` two times, because the driver and the moving day need it. The second time, `Route` is already in the plan, and the walk goes back.

From this list, the processor writes the component. This is the file from the real build, with the blank lines removed:

```kotlin solo
// Generated by ComponentProcessor from MovingDayComponent. Do not edit.
public class GeneratedMovingDayComponent : MovingDayComponent {
  private val route: Route = RouteFactory.create()
  private val driver: Driver = DriverFactory.create(route)
  private val truck: Truck = TruckFactory.create(driver)
  private val crew: Crew = CrewFactory.create(truck, newPacker(), newPacker())
  private val movingDay: MovingDay = MovingDayFactory.create(crew, route)
  private fun newTapeRoll(): TapeRoll = TapeRollFactory.create()
  private fun newPacker(): Packer = PackerFactory.create(newTapeRoll())
  override fun movingDay(): MovingDay = movingDay
  override fun truck(): Truck = truck
}
```

A singleton is a `val`, and the component builds it one time. Each other binding is a function, so each call builds a new object. The line of the crew calls `newPacker()` two times, and the app prints `tape rolls made: 2`.

A singleton is one object for each component, and not for the program. Two components have two trucks.

The walk knows which classes are ready. It does not know which classes it is in now. If the driver also needs the truck, it goes in a circle until the stack is full. The lesson on wiring mistakes repairs this.

Next action: run the box below, and find the line of the truck in the file."""
L2 = ("The walk goes down from MovingDay to Crew, Truck, Driver and Route. On the way back, it writes them. "
      "Route is number 1 in the plan, Driver is 2, Truck is 3, Crew is 6 and MovingDay is 7.")
WALK = [("MovingDay", "line 7", "sky"), ("Crew", "line 6", "sky"), ("Truck", "line 3", "sky"), ("Driver", "line 2", "sky"), ("Route", "line 1", "acc")]
def walk(wide):
    if wide:
        s = Svg(700, 116, L2)
        for i, (t, sub, hue) in enumerate(WALK):
            x = 10 + i * 143
            s.card(x, 30, 108, 56, t, hue, sub=sub)
            if i:
                s.line(x - 31, 46, x - 5, 46, "ln", True), s.line(x - 5, 70, x - 31, 70, "ln-r", True)
        s.text(350, 17, "down: what do you need?", "cap"), s.text(350, 107, "back: write the class into the plan", "cap")
        return s.svg()
    s = Svg(340, 380, L2)
    for i, (t, sub, hue) in enumerate(WALK):
        y = 34 + i * 72
        s.card(85, y, 170, 46, t, hue, sub=sub)
        if i:
            s.line(140, y - 22, 140, y - 5, "ln", True), s.line(200, y - 5, 200, y - 22, "ln-r", True)
    s.text(84, 20, "down: needs", "cap"), s.text(256, 20, "back: write", "cap")
    return s.svg()
FIG2 = figure("The walk asks from the top, and writes from the bottom", "The first path of the walk. \"Line\" is the place of the class in the plan.",
              walk(True), walk(False), "From the real build of `:injector:app`. Lines 4 and 5 are `TapeRoll` and `Packer`: the walk comes to them from `Crew`.")

# ------------------------------------------------------------------ part 4
S3 = """Keep the order of the walk in the file. Kotlin and Java run the initializers of a class from the top to the bottom.

What occurs when the line of the driver is above the line of the route? `OrderDemo` compiles three small plans and runs them:

""" + pair("""private final Driver driver = new Driver(route);      // reads a field below it
private final Route route = new Route();""", """private val driver: Driver = Driver(route)           // reads a property below it
private val route: Route = Route()""") + """

The compiler refuses this plan. Kotlin says `Variable 'route' must be initialized.`, and javac says `illegal forward reference`. So a processor with a wrong order does not give you a wrong program. It gives you a build that fails.

But the compiler sees only a direct read. In the third plan, a function reads the route:

```text
--- the driver first, and a function reads the route
compiler: OK
  java.lang.NullPointerException: Parameter specified as non-null is null: method Driver.<init>, parameter route
```

This plan compiles, and it fails when it runs. The field still has its first value, `null`. Kotlin checks the parameter of the constructor and throws an exception. Java has no such check: in the Java demo, the driver has no route, and there is no error at all.

Now look at the generated component again. It has functions, `newPacker()` and `newTapeRoll()`, and the `val` of the crew calls them. Is this safe? Yes, because the walk also goes through these classes. If `Packer` needs the truck, the walk writes `Truck` before `Packer`, and `Packer` before `Crew`. So each `val` that the function reads is above the line of the crew.

The compiler is your second check. The first one is the walk.

Next action: run the box below, and read the third result in the two languages."""
L3 = ("Two plans with the same two lines. In the first plan, the route is above the driver, and the driver line reads a line above it. It compiles. "
      "In the second plan, the driver is above the route, and the driver line reads a line below it. The compiler refuses it.")
def d3(wrong):
    def draw(s, x, y):
        top, low = ("driver = Driver(route)", "route = Route()") if wrong else ("route = Route()", "driver = Driver(route)")
        s.card(x + 40, y, 240, 38, top, "acc" if wrong else "lilac"), s.card(x + 40, y + 82, 240, 38, low, "lilac" if wrong else "sky")
        if wrong:
            s.line(x + 160, y + 42, x + 160, y + 76, "ln", True)
        else:
            s.line(x + 160, y + 78, x + 160, y + 44, "ln", True)
        s.text(x + 160, y + 144, "refused: 'route' must be initialized" if wrong else "compiles", "cap sm")
    return draw
A3, B3 = ("The order of the walk", d3(False)), ("The other order", d3(True))
FIG3 = figure("A line can read only what is above it", "The arrow goes from the line of the driver to the line that it reads.",
              compare(L3, 152, A3, B3), compare(L3, 152, A3, B3, wide=False), "From `OrderDemo` on the test Mac, Kotlin 2.4.21. javac gives `illegal forward reference`.")

# ------------------------------------------------------------------ part 5
S4 = """Tell KSP which source files each output comes from. KSP uses this to know what it must write again after a change.

The two processors give two different answers:

```kotlin solo
Dependencies(aggregating = false, driverFile)      // DriverFactory.kt
Dependencies(aggregating = true, componentFile)    // GeneratedMovingDayComponent.kt
```

A factory comes from one class, so it has one source file. This is an isolating output: a new file in your project cannot change it. The component comes from many classes, and a new file can add one more. This is an aggregating output: KSP writes it again after each change.

I added one comment to `Driver.kt` and built the app again, with the log of KSP on. The app has ten source files. KSP read five of them again: `Driver.kt` itself, `Truck.kt`, `Crew.kt`, `MovingDay.kt` and `MovingDayComponent.kt`. It wrote four factories and the component again. `RouteFactory`, `TapeRollFactory` and `PackerFactory` stayed.

Why did KSP read `Truck.kt` again? The processor looked up the type `Driver` for the constructor of the truck. KSP remembers each such lookup. So `Dependencies` is not the only thing that decides. It is your part of the answer, and KSP adds its own.

What if you give the wrong value? With `aggregating = true` on a factory, the build is correct, and KSP does more work. With `aggregating = false` on the component, KSP can miss a new file. The lesson on incremental builds shows such a list that loses its lines.

So use one rule: name the files that you read, and use `aggregating = true` if a new file can change the output.

Next action: run the box below, and find the line `Dirty / All` in the log."""
L4 = ("Three source files in the middle: Route.kt, Driver.kt and Truck.kt. Above them, each file has one factory. "
      "Below them, all three go into the one generated component.")
def sources(wide):
    if wide:
        s, w, X = Svg(700, 236, L4), 190, (14, 255, 496)
        fac = ("RouteFactory.kt", "DriverFactory.kt", "TruckFactory.kt")
        cx, cw, comp, cls = 205, 290, "GeneratedMovingDayComponent", "lbl"
    else:
        s, w, X = Svg(340, 236, L4), 106, (4, 117, 230)
        fac = ("Route", "Driver", "Truck")
        cx, cw, comp, cls = 60, 220, "the component", "lbl"
    for i, (x, src) in enumerate(zip(X, ("Route.kt", "Driver.kt", "Truck.kt"))):
        m = x + w / 2
        s.card(x, 8, w, 40, fac[i], "mint") if wide else s.card(x, 4, w, 46, fac[i], "mint", sub="Factory.kt")
        s.card(x, 96, w, 40, src, "sky", "lbl" if wide else "lbl sm")
        s.line(m, 92, m, 54 if wide else 56, "ln", True)
        s.line(m, 140, 350 + (i - 1) * 70 if wide else 170 + (i - 1) * 50, 182, "ln", True)
    s.card(cx, 188, cw, 40, comp, "acc", cls)
    return s.svg()
FIG4 = figure("A factory has one source file, and the component has them all", "An arrow goes from a source file to a file that KSP writes from it. Three of the seven classes are here.",
              sources(True), sources(False), "From the logs of KSP for the app. For the component, the log names `MovingDayComponent.kt` and a mark for any change.")

# ------------------------------------------------------------------ part 6
S5 = """Let the build find a missing class. Remove `@Inject` from `Driver`, and the build stops before the program exists:

```text
e: [ksp] .../app/src/l01/kotlin/workbench/injector/app/l01/Truck.kt:8: Truck needs Driver, but nobody provides Driver. Add @Inject to its constructor.
> Task :injector:app:kspL01Kotlin FAILED
```

Line 8 of `Truck.kt` is the constructor that asks for the driver. The processor gives this parameter to `logger.error`, and KSP adds the file and the line. The component is not written.

The container of Part 4 finds the same mistake in its constructor. So it stops the program at the start. A container with no check finds it later, at the first request. The table compares the two designs of this course:

| | Container of Part 4 | Generated component |
|---|---|---|
| Finds a missing class | When the program starts | In the build |
| Work at each start | Reads annotations and constructors, then builds | Builds |
| You can read the plan | No, it is in memory | Yes, it is a Kotlin file |
| Can choose a class at the start | Yes | No |

The last line is the price. The build fixes the plan. The component cannot find a class in a folder, and it cannot read a setting and take another class. If you need this, a container is the better tool.

The generated component is a normal class, so Kotlin and Java call it in the same way:

""" + pair("""MovingDayComponent plan = new GeneratedMovingDayComponent();
MovingDay day = plan.movingDay();
System.out.println(plan.truck() == day.getCrew().getTruck());    // true: one truck""", """val plan: MovingDayComponent = GeneratedMovingDayComponent()
val day = plan.movingDay()
println(plan.truck() === day.crew.truck)                          // true: one truck""") + """

Our processor has three gaps. Its message names only the last step, "Truck needs Driver", and not the way to it. It cannot find a circle. And it has no binding for a class that you cannot change, such as a class from a library. The lesson on wiring mistakes closes the three gaps.

Next action: do the box below, and then start the lab."""

# ------------------------------------------------------------------ worked example and drill: built and run in the app, then removed
DRILL_K = """fun creationOrder(needs: Map<String, List<String>>, wanted: List<String>): List<String> {
    val order = LinkedHashSet<String>()
    fun visit(name: String) {
        if (name in order) return                      // already in the plan
        needs[name].orEmpty().forEach(::visit)         // first, all that it needs
        order += name                                  // then the name: post-order
    }
    wanted.forEach(::visit)
    return order.toList()
}
// [Route, Driver, Truck, TapeRoll, Packer, Crew, MovingDay]"""
DRILL_J = """static List<String> creationOrder(Map<String, List<String>> needs, List<String> wanted) {
    LinkedHashSet<String> order = new LinkedHashSet<>();
    for (String name : wanted) visit(name, needs, order);
    return new ArrayList<>(order);
}

static void visit(String name, Map<String, List<String>> needs, LinkedHashSet<String> order) {
    if (order.contains(name)) return;                                  // already in the plan
    for (String n : needs.getOrDefault(name, List.of())) visit(n, needs, order);
    order.add(name);                                                   // post-order
}"""

# ------------------------------------------------------------------ the record
L = {
 "id": "cap5-01", "format": 2,
 "title": "Factories and a component, generated at build time",
 "minutes": 60,
 "goal": "By the end, you can write two KSP processors. One makes a factory for each `@Inject` class, and one makes a component that builds all objects in the correct order. You can also say what this design does better than a container with reflection, and what it cannot do.",
 "before": [{"id": "cap4-01", "idea": "A container walks through the constructors, and puts each class after the classes that it needs."},
            {"id": "ksp-04", "idea": "KotlinPoet writes Kotlin source from names, types and code blocks."},
            {"id": "ksp-06", "idea": "A processor returns a symbol that it cannot read yet, and KSP gives it back in the next round."}],
 "warmup": {
  "q": "A generated class has one `private val` for each object. The generator writes the line `driver = Driver(route)` above the line `route = Route()`. What occurs?",
  "options": ["Nothing: Kotlin finds the correct order", "It compiles, and the driver has no route", "The compiler refuses it", "KSP changes the order before the compiler runs"],
  "answer": 2,
  "why": "`OrderDemo` got this message on the test Mac: `Variable 'route' must be initialized.` javac says `illegal forward reference`. If a function reads the route, the same wrong order compiles, and it fails when it runs."
 },
 "sections": [
  {"h": "Each class says what it needs", "body": S0, "figure": FIG0},
  {"h": "One factory for each class", "body": S1, "figure": FIG1,
   "refs": [{"title": "KSP overview (Kotlin docs)", "url": "https://kotlinlang.org/docs/ksp-overview.html", "kind": "docs"}],
   "try": {"title": "Read the factories that two processors write", "minutes": 4,
    "steps": ["Run the command of the box from the `labs` folder. It compiles three classes in memory, and it prints each new file.",
              "Run the Java demo, and compare the two files for `Driver`.",
              "In `FactoryDemo.kt`, add `, val route: Route` to the constructor of `Truck`. Guess the new factory, and run the demo again. Undo the change."],
    "code": demo("FactoryDemo"),
    "expect": "The Kotlin demo prints `exit code: OK` and three files. The Java demo prints `javac succeeded: true`, and its factory has `public static Driver create(movemate.Route route)`, with the full name of the type. After the change, only `TruckFactory` is different: `create(driver: Driver, route: Route): Truck = Truck(driver, route)`. On JDK 25, the Kotlin demo first prints a warning about `sun.misc.Unsafe`. It comes from KSP, and it does no harm."}},
  {"h": "The walk writes a class on the way back", "body": S2, "figure": FIG2,
   "try": {"title": "Build the plan in a real build", "minutes": 5,
    "steps": ["Run `./gradlew -q :injector:app:kspL01Kotlin --offline`. Then open `injector/app/build/generated/ksp/l01/kotlin/workbench/injector/app/l01/GeneratedMovingDayComponent.kt`.",
              "Run the app with the command of the box.",
              "Remove `@Singleton` from `Truck.kt` in `injector/app/src/l01`. Guess the last line but one of the output.",
              "Run the app again, and look at the file. Then put `@Singleton` back."],
    "code": demo("MovingDayApp", app=True),
    "expect": "The app prints `one truck for the whole day: true` and `tape rolls made: 2`, in Kotlin and in Java. With no `@Singleton`, the truck is `private fun newTruck()`, and the line says `false`. The crew got one truck when the component was built, and `truck()` builds another one."}},
  {"h": "The order makes the plan compile", "body": S3, "figure": FIG3,
   "try": {"title": "Compile three plans", "minutes": 3,
    "steps": ["Read the three plans in `OrderDemo`. Guess which ones compile.",
              "Run the command of the box.",
              "Run the Java demo. Which result is different?"],
    "code": demo("OrderDemo"),
    "expect": "The first plan compiles and works. The second one does not compile: `Plan.kt:5:41 Variable 'route' must be initialized.` in Kotlin, and `Plan.java:4: illegal forward reference` in Java. The third one compiles in the two languages. Kotlin then throws a `NullPointerException`, and Java prints `the driver has a route: false`."}},
  {"h": "Tell KSP what each file comes from", "body": S4, "figure": FIG4,
   "refs": [{"title": "Incremental processing (Kotlin docs)", "url": "https://kotlinlang.org/docs/ksp-incremental.html", "kind": "docs"}],
   "try": {"title": "Read the log after one small change", "minutes": 4,
    "steps": ["Run `./gradlew -q :injector:app:kspL01Kotlin -Pksp.incremental.log=true --offline --rerun`.",
              "Add a comment at the end of `injector/app/src/l01/kotlin/workbench/injector/app/l01/Driver.kt`. Run the command again with no `--rerun`.",
              "Open `injector/app/build/kspCaches/l01/logs/kspDirtySet.log`, and read the end.",
              "Open `kspSourceToOutputs.log` in the same folder, and find the two sources of the component. Then remove the comment."],
    "expect": "The first log ends with five files and `Dirty / All: 50.00%`. In the second log, the component is below `MovingDayComponent.kt`, and again below `<AnyChanges is a virtual file; DO NOT USE.>`. That name is the mark of KSP for an aggregating output."}},
  {"h": "The build finds the mistake", "body": S5,
   "no_figure": "The part compares two designs by four properties, which is a table. One error message has no relations to draw.",
   "try": {"title": "Forget an annotation", "minutes": 4,
    "steps": ["In `injector/app/src/l01/kotlin/workbench/injector/app/l01/Driver.kt`, remove `@Inject constructor`, and keep the parameter. Guess which file the error names.",
              "Run `./gradlew -q :injector:app:kspL01Kotlin --offline`.",
              "Now write `@Inject` above `class Driver`, and run the task again.",
              "Undo the two changes."],
    "expect": "The first build fails with `Truck.kt:8: Truck needs Driver, but nobody provides Driver. Add @Inject to its constructor.` and `KSP failed with exit code: PROCESSING_ERROR`. With `@Inject` on the class, the build works, and `DriverFactory.kt` is the same as before."}}
 ],
 "analogy": "Picture the evening before a family moves. Somebody sits at the table and writes the plan for the next day on one sheet. The truck needs a driver, so the driver is above the truck. The driver needs the route, so the route is above the driver. There is one truck for the day, and a new roll of tape for each packer.\n\nThe sheet is the component. Each line of it is a binding, and the person at the table is the processor. The evening is the build.\n\nA container with reflection does this work in the street in the morning, and the crew waits.\n\nThe picture breaks in one place. A person with a sheet can change the plan when a neighbour comes with a ladder. The generated component cannot. All that it can build was in the build.",
 "in_your_world": "Look for the code near `main` that calls one constructor after the other. That code is a plan that somebody wrote by hand. Each new parameter changes it, and the compiler checks its order.\n\nDagger and Hilt write such code for you with KSP, and the lesson on the real tools compares them with this lab. If your team uses one of them, open its generated folder one time. You will find factories and a component there.",
 "mistake": "The usual mistake is to write the component in the order of the interface, or in the order in which KSP finds the classes. It works with three classes, because the order is correct by accident. Then somebody adds a parameter, and the generated file does not compile.\n\nThe error is in a file that nobody wrote, so people look in the wrong place. Go to the walk. A class comes into the list after the loop over its parameters, and not before it.",
 "compare": {
  "title": "One factory, from a javac processor and from KSP",
  "java": {"title": "DriverFactory.java (from FactoryDemoJava)", "src": """// Generated by FactoryAnnotationProcessor from Driver. Do not edit.
package movemate;

public final class DriverFactory {
    private DriverFactory() {}

    public static Driver create(movemate.Route route) {
        return new Driver(route);
    }
}

// a caller
Driver driver = DriverFactory.create(new Route());"""},
  "kotlin": {"title": "DriverFactory.kt (from FactoryDemo)", "src": """// Generated by FactoryProcessor from Driver. Do not edit.
package movemate

public object DriverFactory {
  public fun create(route: Route): Driver = Driver(route)
}

// a caller in Kotlin, and then in Java
val driver = DriverFactory.create(Route())
// Driver driver = DriverFactory.INSTANCE.create(new Route());"""},
  "note": "The two factories do the same thing: they take what the constructor takes, and they call it. Java has a static method. Kotlin has an `object`, and Java gets to it through `INSTANCE`.\n\nThe Java processor writes its text with a template, so it gives the full name `movemate.Route`. KotlinPoet knows that the two classes are in one package, and it writes the short name.\n\nNo factory uses reflection. The compiler checks the two files like your own code."
 },
 "worked": {
  "title": "Add a blanket for the piano",
  "steps": [
   {"say": "Each packer now needs a blanket. Start with the class, and give it an `@Inject` constructor.", "code": "class Blanket @Inject constructor()", "lang": "kotlin", "alt_lang": "java", "alt_code": "public class Blanket {\n    @Inject\n    public Blanket() {}\n}"},
   {"say": "Ask for it in the constructor of the packer. This is the last change that you make by hand.", "code": "@Inject\nclass Packer(val tape: TapeRoll, val blanket: Blanket)", "lang": "kotlin", "alt_lang": "java", "alt_code": "public class Packer {\n    @Inject\n    public Packer(TapeRoll tape, Blanket blanket) { /* ... */ }\n}"},
   {"say": "Build. KSP writes `BlanketFactory`, and two lines in the component are new or different. The line of the crew is the same as before.", "code": "private fun newBlanket(): Blanket = BlanketFactory.create()\n\nprivate fun newPacker(): Packer = PackerFactory.create(newTapeRoll(), newBlanket())", "lang": "kotlin", "alt_lang": "java", "alt_code": "private Blanket newBlanket() { return BlanketFactory.create(); }\n\nprivate Packer newPacker() { return PackerFactory.create(newTapeRoll(), newBlanket()); }"},
   {"say": "Decide if the packers share it. With no `@Singleton`, each packer has a blanket. With `@Singleton`, there is one blanket for all. The compiler accepts each choice, so you must make it.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "Write the two processors",
  "minutes": 15,
  "files": [f"{SRC}/main/kotlin/workbench/injector/l01/{n}.kt" for n in ("FactoryProcessor", "Bindings", "ComponentProcessor")],
  "run": "./gradlew :injector:test --tests 'workbench.injector.l01.*' --offline",
  "steps": [
   "Run the tests from the `labs` folder. Five of seven fail. The messages say `l01 not done yet`, with the part that is missing.",
   "In `FactoryProcessor.kt`, write `factoryFile`. Make one `ParameterSpec` for each parameter, and a function `create` that returns the new object. Now four tests pass.",
   "In `Bindings.kt`, write `creationOrder`. If nobody provides a type, report it on the parameter, and continue. Now five tests pass.",
   "In `ComponentProcessor.kt`, write `componentFile`: a property for each singleton, a private function for each other binding, and one override for each function of the interface. All seven tests pass.",
   "Run the app with your processors: `./gradlew -q :injector:app:demo -Pmain=workbench.injector.app.l01.MovingDayAppKt -Pmine=l01 --offline`."
  ],
  "hints": [
   "`parameters.map { CodeBlock.of(\"%N\", it) }.joinToCode(\", \")` gives the arguments of the constructor call.",
   "If a test prints `Variable 'route' must be initialized.`, your walk adds a class before the loop over its parameters.",
   "KotlinPoet writes the properties of a class before its functions. So you can add the two kinds in one loop."
  ],
  "done_when": "All seven tests pass, and the app prints `one truck for the whole day: true` with `-Pmine=l01`."
 },
 "drill": {
  "title": "The creation order, from memory",
  "minutes": 4,
  "prompt": "Close this page. Write `creationOrder(needs, wanted)`. The map `needs` has the names that each class needs. The result has each necessary name one time, after the names that it needs. Test it with the seven classes of MoveMate and `[MovingDay]`. Then write it in the other language.",
  "answer": {"lang": "kotlin", "src": DRILL_K, "alt": {"lang": "java", "title": "CreationOrder.java", "src": DRILL_J}}
 },
 "recap": [
  "Each class says in its constructor what it needs. A singleton is shared, and each other binding gives a new object for each request.",
  "The first processor writes one factory for each `@Inject` class. The factory takes what the constructor takes.",
  "The second processor walks from the component interface down, and writes each class on the way back.",
  "The order makes the file compile. A wrong order behind a function compiles too, and then it fails when it runs.",
  "A factory is an isolating output, with one source file. The component is an aggregating output, because a new file can change it.",
  "A missing class stops the build, with the file and the line that asks for it. The price is a plan that cannot change at the start."
 ],
 "quiz": [
  {"q": "The first processor writes `DriverFactory.kt` from `Driver.kt`. Which value does it give to KSP?",
   "options": ["`Dependencies(aggregating = false, driverFile)`", "`Dependencies(aggregating = true, driverFile)`", "`Dependencies.ALL_FILES`, to be sure", "`Dependencies(false)`, with no file"],
   "answer": 0,
   "why": "The factory comes from this one file, and no new file can change it. With `true`, KSP writes it again after each change. With no file, KSP does not know the source of the output.",
   "from": "ksp-07"},
  {"q": "`Packer` and `TapeRoll` have no `@Singleton`. The crew is a singleton with two packers. The app asks three times for the moving day. How many tape rolls does one component make?",
   "options": ["One, for the two packers", "Two, one for each packer", "Six, two for each request", "None, until a packer uses one"],
   "answer": 1,
   "why": "The component builds the crew one time, and this line calls `newPacker()` two times. Each call makes a new roll. Later requests get the same moving day."},
  {"q": "You remove `@Singleton` from `Truck`. What does `plan.truck() === plan.movingDay().crew.truck` give?",
   "options": ["`true`, because the crew is still a singleton", "An error from the compiler", "An exception at the start", "`false`, and no error"],
   "answer": 3,
   "why": "The truck is now the function `newTruck()`. The crew got one truck when the component was built, and `truck()` builds a second one. The code is correct for the compiler, so you see this only in the result."},
  {"q": "`Driver` has no `@Inject`, and the constructor of `Truck` asks for a driver. Which place does the error name?",
   "options": ["The line in the processor that found it", "The generated component", "The line in `Truck.kt` that asks for the driver", "The line in `Driver.kt` with the class"],
   "answer": 2,
   "why": "The walk calls `logger.error` with the parameter that nobody can answer. KSP adds its file and its line. The component is not written, so no error can be there."},
  {"q": "An operator selects a plugin at the start, and the program finds it in a folder. Which design can do this?",
   "options": ["The container with reflection", "The generated component", "The two designs, with the same code", "A component with `aggregating = true`"],
   "answer": 0,
   "why": "The build writes the component, and it knows only the classes that it saw. The container reads the classes at the start, so the list can come from a folder.",
   "from": "cap4-03"}
 ],
 "flashcards": [
  {"front": "What is a binding?", "back": "A rule that says how to get an object of one type, such as an `@Inject` constructor."},
  {"front": "What does a factory do?", "back": "It takes what one constructor takes, and it calls this constructor."},
  {"front": "What is the component in this capstone?", "back": "The interface that lists what the app asks for, and the generated class that implements it."},
  {"front": "When does the walk write a class into the plan?", "back": "When it leaves the class, after all that the class needs. The name is post-order."},
  {"front": "What does Kotlin say when an initializer reads a property below it?", "back": "`Variable 'route' must be initialized.` It sees only a direct read, and not a read through a function."},
  {"front": "Which output needs `aggregating = true`, and why?", "back": "The component, because a new file can change it. A factory has one source file, so it needs `false`."}
 ],
 "terms": [
  {"term": "Dependency", "plain": "An object that another object needs."},
  {"term": "Dependency injection", "plain": "An object gets its dependencies from outside, usually through its constructor."},
  {"term": "Binding", "plain": "A rule that says how to get an object of one type."},
  {"term": "Singleton", "plain": "One object for each component. All classes that ask for it get the same one."},
  {"term": "Factory", "plain": "Generated code with one function that calls one constructor."},
  {"term": "Component", "plain": "The interface with what the app asks for, and the generated class that builds it all."},
  {"term": "Isolating output", "plain": "A generated file that comes only from the files that you name."},
  {"term": "Aggregating output", "plain": "A generated file that a new source file can change, so KSP writes it again after each change."}
 ],
 "explain_back": {
  "prompt": "A colleague opens `GeneratedMovingDayComponent.kt` and asks: \"Why are the lines in this order? Can I sort them by name?\" Explain the walk, and say what occurs after the sort.",
  "answer": "No. A processor writes this class in the build. It starts at the component interface and follows the constructors down. It writes a class only when it leaves it, so each line comes after the lines that it reads. Kotlin runs the lines from the top to the bottom. If you sort them by name, the line of the crew reads the truck before it exists, and the compiler refuses the file. The functions at the end can be in each order, because they run only when a line calls them. And the next build writes the file again, so a change by hand is lost."
 },
 "deeper": {
  "minutes": 4,
  "body": "Why do we write factories at all? In one project, the component can call the constructors. The factories help when the classes are in more than one project: each project writes its own factories, and the component only calls them. The lab has one project, so it does not show this.\n\nThe component builds all its singletons in its constructor. This has a good side: each one is in a `final` field, and another thread that gets the finished component sees all of them. The lesson on `final` fields has the rule. It also has a price: an object that nobody asks for is built too. The lesson on the payoff adds `Lazy` for such an object.\n\nA singleton belongs to one component object. I made two components in one program, and each one had a truck of its own. This helps in a test: each test makes a new component, and no test sees the objects of another one."
 },
 "sources": [
  {"title": "KSP overview (Kotlin docs)", "url": "https://kotlinlang.org/docs/ksp-overview.html"},
  {"title": "Incremental processing (Kotlin docs)", "url": "https://kotlinlang.org/docs/ksp-incremental.html"},
  {"title": "KotlinPoet: KSP interop (KotlinPoet docs, 2.4.0)", "url": "https://raw.githubusercontent.com/square/kotlinpoet/2.4.0/docs/interop-ksp.md"},
  {"title": "javax.annotation.processing.Filer (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.compiler/javax/annotation/processing/Filer.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/cap501_stage.py)
from cap501_stage import STAGE
L["stage"] = STAGE
if __name__ == "__main__":
    save(L, 6)
