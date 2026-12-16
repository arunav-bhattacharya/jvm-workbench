"""Lesson cap5-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cap5-02.py

Each output in this lesson comes from a run of a lab demo, a lab test or a build of :injector:app on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, KSP 2.3.14, KotlinPoet 2.4.0, Gradle with
--offline). The runs are listed in brief/retrofit/cap5-02.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure

UNIT = "l02"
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
S0 = """Expect three mistakes in the plan of a program, and a different failure from each one. Two of them make noise, and one is silent.

The example is again MoveMate, the app for a family that moves. Here are the three mistakes:

- A class is missing: nobody says how to build the driver.
- A circle: the driver needs the truck, and the truck needs the driver.
- Two bindings for one type: there are two routes, and nothing says which one the driver means.

What do they do when the program runs? `RunTimeMistakesDemo` gives the three broken crews to a small container with reflection. This container has no check, on purpose. It builds what you ask for, and first all that this class needs:

```text
--- missing: Driver has no @Inject
java.lang.IllegalStateException: no @Inject constructor on workbench.injector.l02.demo.missing.Driver
  19 stack frames, the first three:
    at workbench.injector.l02.demo.ReflectionContainer.construct(ReflectionContainer.kt:47)
--- cycle: the driver waits for the truck
java.lang.StackOverflowError
  1024 stack frames, the first three:
--- twice: two routes, no names
no error: the driver takes the back roads
```

I cut some lines of the stack traces here. The first failure names the driver. It does not say who asked for him.

The second failure names nobody. The container asks for a truck, then for a driver, then for a truck, until the stack is full. The trace has 1,024 lines, because the JVM keeps no more than that.

The third failure is the worst one, because there is none. The container keeps its bindings in a map. The second route replaced the first one in the map, and the driver got the back roads. Which route is second? The documentation of `getDeclaredMethods()` says that its result has no particular order. On the test Mac, the back roads won in each of five runs.

The container of Part 4 finds these mistakes at the start, because somebody wrote the checks. Now you write the checks for the build.

Next action: run the box below, and look for a word that names the circle."""
L0 = ("The same crew with three mistakes. First: the truck needs a driver, and nobody provides one. The result is an exception. "
      "Second: the truck needs the driver, and the driver needs the truck. The result is a full stack. "
      "Third: the driver needs a route, and there are two. The result is no error.")
def three(wide):
    s = Svg(700, 172, L0) if wide else Svg(340, 440, L0)
    for i, (head, end) in enumerate((("Missing", "an exception"), ("Circle", "a full stack"), ("Two for one type", "no error"))):
        x, y = (-20 + i * 230, 0) if wide else (36, i * 140)
        w = 220
        m = x + w / 2
        s.text(m, y + 18, head, "lbl")
        if i == 0:
            s.card(m - 45, y + 30, 90, 32, "Truck", "sky"), s.line(m, y + 66, m, y + 84, "ln", True), s.card(m - 45, y + 90, 90, 32, "?", "ghost")
        elif i == 1:
            s.card(m - 45, y + 30, 90, 32, "Truck", "sky"), s.card(m - 45, y + 90, 90, 32, "Driver", "sky")
            s.line(m - 20, y + 66, m - 20, y + 84, "ln", True), s.line(m + 20, y + 86, m + 20, y + 68, "ln", True)
        else:
            s.card(m - 45, y + 30, 90, 32, "Driver", "sky")
            s.card(m - 106, y + 90, 101, 32, "highway", "lilac"), s.card(m + 5, y + 90, 101, 32, "back roads", "acc")
            s.line(m + 18, y + 66, m + 44, y + 84, "ln", True), s.line(m - 18, y + 66, m - 44, y + 84, "ln-b")
        if wide:
            s.text(m, y + 150, end, "cap")
        else:
            s.text(m + (115 if i < 2 else 0), y + (110 if i < 2 else 140), end, "cap sm")
    if wide:
        s.line(205, 8, 205, 160, "axis"), s.line(435, 8, 435, 160, "axis")
    return s.svg()
FIG0 = figure("Two mistakes make noise, and the third one takes a wrong route", "What a container with no check does when the program asks for the moving day.",
              three(True), three(False), "From `RunTimeMistakesDemo` on the test Mac. The dotted line is the route that the map lost.")

# ------------------------------------------------------------------ part 2
S1 = """Keep the path of the walk. Then the message can say who asked for the missing class, and why the plan needs it.

The first walk of this capstone said `Truck needs Driver, but nobody provides Driver.` This is enough if one class needs a driver. If ten classes need one, you also want the way from the app to this place.

The walk knows the way. It puts each class into a list when it goes in, and takes it out when it leaves. This list is the path:

""" + pair(cut(f"{J}/CompileTimeMistakesDemoJava.java", "if (constructor == null) {", "done.add(name)"), """fun visit(binding: Binding) {
    path += binding                                              // on the way in
    for (dependency in binding.dependencies) {
        val target = bindingFor(dependency.key, dependency.type)
        when {
            target == null -> error(                             // nobody provides it
                (path + dependency.key).joinToString(" needs ") +
                    ": nobody provides ${dependency.key}. ${hint(dependency.key)}",
                dependency.node,                                 // the parameter that asks
            )
            target.key in done -> Unit                           // ready: shared
            // the check for a circle comes here: see the next part
            else -> visit(target)
        }
    }
    path.removeAt(path.lastIndex)                                // on the way out
    done[binding.key] = binding
}""") + """

The path has the classes that the walk is in now. When the driver is missing, the path is `MovingDay`, `Crew`, `Truck`. With the missing name at the end, the list is the message.

`CompileTimeMistakesDemo` compiles the same broken files with the processors. This is the line for the missing driver:

```text
e: [ksp] Missing.kt:8: MovingDay needs Crew needs Truck needs Driver: nobody provides Driver. Add @Inject to its constructor, or a @Provides function in a @Module.
```

The figure shows its four parts. Line 8 is the truck, the class that asks. The processor gives this parameter to `logger.error`, and KSP adds the file and the line.

After the message, the walk continues with the next parameter. So one build can find more than one mistake.

A build tool is for people. A message with the way and the repair saves them a search.

Next action: run the box below, and find the way in each of the first two errors."""
L1 = ("The error message in four parts. Missing.kt colon 8 says where. MovingDay needs Crew needs Truck needs Driver says why. "
      "Nobody provides Driver says what is wrong. Add Inject to its constructor says what to do.")
PARTS = [("where", "Missing.kt:8", "stone"), ("why", "MovingDay needs Crew needs Truck needs Driver", "acc"), ("what", "nobody provides Driver", "peach"), ("repair", "Add @Inject to its constructor", "mint")]
def message(wide):
    if wide:
        s = Svg(700, 196, L1)
        for i, (name, t, hue) in enumerate(PARTS):
            s.text(150, 32 + i * 46, name, "lbl", "end"), s.line(156, 28 + i * 46, 174, 28 + i * 46, "ln-b")
            s.card(180, 10 + i * 46, 420, 36, t, hue)
        return s.svg()
    s = Svg(340, 296, L1)
    y = 4
    for name, t, hue in PARTS:
        s.text(10, y + 14, name, "lbl", "start")
        if name == "why":
            s.card(10, y + 22, 320, 50, "MovingDay needs Crew needs", hue, sub="Truck needs Driver")
            y += 82
        else:
            s.card(10, y + 22, 320, 36, t, hue)
            y += 68
    return s.svg()
FIG1 = figure("The path turns \"nobody provides Driver\" into a message that you can use", "The four parts of one error line.",
              message(True), message(False), "From `CompileTimeMistakesDemo` on the test Mac.")

# ------------------------------------------------------------------ part 3 (the video belongs here: index 2)
S2 = """Look at the path before you go into a class. If the class is on the path, you found a circle.

A circle is a way of needs that comes back to its start. The truck needs the driver, and the driver needs the truck. Nobody can build the first one.

Why is the list of the ready classes not enough? When the driver asks for the truck, the truck is not ready. The walk is still in it. The processors of the first lesson have only this list, and `FirstWalkDemo` gives them the circle:

```text
exit code: INTERNAL_ERROR
message: java.lang.StackOverflowError
1024 stack frames, 1014 of them in our walk
lines that name Truck or Driver: 0
```

So this walk also goes round until the stack is full. It is in the build now, but the message helps nobody.

With the path, the check is short:

""" + pair(cut(f"{J}/CompileTimeMistakesDemoJava.java", "if (path.contains(name)) {", "return;") + "\n}", cut(f"{SOL}/Graph.kt", "path.any { it.key == target.key }", "dependency.node,") + "\n    )\n}") + """

Follow it with the broken crew. The path is `MovingDay`, `Crew`, `Truck`, `Driver`, and the driver asks for the truck. The truck is on the path. The code drops the names before the truck, and adds the truck at the end. The real build then says:

```text
e: [ksp] .../app/l02/Driver.kt:12: Dependency cycle: Truck needs Driver needs Truck. Nothing in a cycle can be built first: change one of these constructors.
```

`MovingDay` and `Crew` are not in the message. They go to the circle, but they are not a part of it. The error is on line 12, where the driver asks for the truck. If you remove this line, the circle is open.

The order of the checks matters. The driver and the moving day can need one route, and then the walk meets it two times. The route is shared, and this is not a circle. So look in the list of the ready classes first, and then on the path. The container of Part 4 uses the same order.

Which constructor is wrong? The program cannot know. It gives you the names, and you decide.

Next action: run the box below, and write the circle before you build."""
L2 = ("The path of the walk: MovingDay, Crew, Truck and Driver. An arrow goes from the driver back to the truck, which is still on the path. "
      "The circle is Truck, Driver, Truck.")
def circle(wide):
    names = ("MovingDay", "Crew", "Truck", "Driver")
    if wide:
        s = Svg(700, 152, L2)
        s.text(350, 18, "the path: the classes that the walk is in now", "cap")
        for i, n in enumerate(names):
            x = 20 + i * 178
            s.card(x, 32, 126, 42, n, "acc" if n == "Truck" else "sky" if i == 3 else "stone")
            if i:
                s.line(x - 47, 53, x - 6, 53, "ln", True)
        s.line(617, 78, 617, 110, "ln"), s.line(617, 110, 439, 110, "ln"), s.line(439, 110, 439, 80, "ln", True)
        s.text(528, 134, "needs the truck: a circle", "cap")
        return s.svg()
    s = Svg(340, 290, L2)
    s.text(136, 16, "the path of the walk", "cap")
    for i, n in enumerate(names):
        y = 28 + i * 70
        s.card(61, y, 150, 40, n, "acc" if n == "Truck" else "sky" if i == 3 else "stone")
        if i:
            s.line(136, y - 26, 136, y - 6, "ln", True)
    s.line(215, 258, 246, 258, "ln"), s.line(246, 258, 246, 188, "ln"), s.line(246, 188, 217, 188, "ln", True)
    s.text(252, 228, "a circle", "cap", "start")
    return s.svg()
FIG2 = figure("The driver asks for a truck that the walk is still in", "An arrow is a step of the walk. The last one goes back to a class on the path.",
              circle(True), circle(False), "The crew of `cycle/Cycle.kt`. The message starts at the truck, because the circle starts there.")

# ------------------------------------------------------------------ part 4
S3 = """Write a module for a class that you cannot change. A module is an object with functions that build such classes.

Until now, each binding was an `@Inject` constructor. But now `Route` comes from a library for maps. You cannot add an annotation to a library. So write a function that makes the route, and give it `@Provides`:

""" + pair("""// the same module in Java: a Kotlin object is a final class with one INSTANCE
// import the annotation by its full name, because java.lang also has a Module
import workbench.injector.annotations.Module;

@Module
public final class RouteModule {
    public static final RouteModule INSTANCE = new RouteModule();
    private RouteModule() { }

    @Provides @Singleton @Named("highway")
    public Route highway() { return new Route("highway", 42); }

    @Provides @Singleton @Named("back roads")
    public Route backRoads() { return new Route("back roads", 51); }
}""", cut(f"{AK}/RouteModule.kt", "@Module", "51)") + "\n}") + """

Read it like a constructor. The type that the function returns is what it provides. Its parameters are what it needs. `@Singleton` has the same meaning as on a class. The next part explains `@Named`.

In the plan, the component calls the module. There is no factory, because your function does that work:

```kotlin solo
private val highwayRoute: Route = RouteModule.highway()
private val driver: Driver = DriverFactory.create(highwayRoute)
```

The walk did not change for this. A binding now has two kinds: a constructor or a function. Each kind gives a list of its dependencies, and the walk reads only this list.

Why must a module be an object? The component calls its functions, and it must not build the module first. If you write a class, the processor says so: `@Module goes on an object, so the component can call its functions, but RouteModule is not an object`. It also refuses a private function, and a `@Provides` function outside a module.

Use a module for three cases:

- A class from a library.
- An interface, where you choose the implementation.
- An object that needs more than a constructor call.

For your own classes, `@Inject` is shorter.

Next action: run the box below, and make the module a class."""
L3 = ("How the component gets an object. For Driver, your own class: the component calls the generated DriverFactory, and the factory calls the constructor. "
      "For Route, a class from a library: the component calls your RouteModule, and the module calls the constructor.")
def d3(module):
    def draw(s, x, y):
        mid, hue, sub, end = ("RouteModule.highway()", "acc", "you write it", "Route(...)") if module else ("DriverFactory.create()", "mint", "KSP writes it", "Driver(route)")
        s.card(x + 60, y, 200, 34, "the component", "mint"), s.line(x + 160, y + 38, x + 160, y + 56, "ln", True)
        s.card(x + 45, y + 62, 230, 48, mid, hue, sub=sub), s.line(x + 160, y + 114, x + 160, y + 132, "ln", True)
        s.card(x + 60, y + 138, 200, 34, end, "stone" if module else "sky")
    return draw
A3, B3 = ("Driver: your class", d3(False)), ("Route: a class from a library", d3(True))
FIG3 = figure("For a class from a library, your module does the work of the factory", "An arrow is a call in the plan.",
              compare(L3, 180, A3, B3), compare(L3, 180, A3, B3, wide=False), "The classes of `labs/injector/app/src/l02`.")

# ------------------------------------------------------------------ part 5
S4 = """Give each binding a name when one type has two of them. `@Named` is a part of the question, and not a note for the reader.

Take the names away from the two routes. Now two functions provide `Route`, and the plan cannot choose. The container in the first part kept one of them and said nothing. The processor refuses:

```text
e: [ksp] Twice.kt:13: Route is provided twice: by RouteModule.highway() and by RouteModule.backRoads(). Give each one its own @Named qualifier and ask for the one you mean.
```

How does it find this? It puts all `@Provides` functions into groups by their key. A key is a type and, if there is one, a name. If a group has two functions, the error goes to the second one. An `@Inject` constructor counts too: a route with `@Inject` and a module that also provides it are two bindings.

A name of this kind is a qualifier. Write it two times, at the function and at the parameter that asks:

""" + pair("""public class Driver {
    @Inject
    public Driver(@Named("highway") Route route) { /* ... */ }
}

public class MovingDay {
    @Inject
    public MovingDay(Crew crew, @Named("back roads") Route familyRoute) { /* ... */ }
}""", """@Singleton
class Driver @Inject constructor(@Named("highway") val route: Route)

@Singleton
class MovingDay @Inject constructor(val crew: Crew, @Named("back roads") val familyRoute: Route)""") + """

Now the truck takes the highway, and the family takes the back roads in its own car. The component has one line for each route: `highwayRoute` and `backRoadsRoute`.

What if you make a typing error in a name? The name is a part of the key, so nobody provides this key. The check for a missing class finds it:

```text
e: [ksp] .../app/l02/Driver.kt:11: MovingDay needs Crew needs Truck needs Driver needs @Named("hihgway") Route: nobody provides @Named("hihgway") Route. ...
```

Capital letters count too. `Highway` and `highway` are two keys. Put a name that you use in many places into a constant.

Next action: run the box below, and give the two routes the same name."""
L4 = ("Two routes of one type. With no names, the driver and the moving day both point at both routes, and the build stops. "
      "With names, the driver gets the highway, and the moving day gets the back roads.")
def d4(named):
    def draw(s, x, y):
        s.card(x + 10, y, 138, 38, "Driver", "sky"), s.card(x + 172, y, 138, 38, "MovingDay", "sky")
        s.card(x + 10, y + 100, 138, 38, "highway", "acc" if named else "lilac"), s.card(x + 172, y + 100, 138, 38, "back roads", "lilac")
        s.line(x + 60, y + 42, x + 60, y + 94, "ln" if named else "ln-b", True), s.line(x + 260, y + 42, x + 260, y + 94, "ln" if named else "ln-b", True)
        if not named:
            s.line(x + 100, y + 42, x + 206, y + 94, "ln-b", True), s.line(x + 220, y + 42, x + 114, y + 94, "ln-b", True)
    return draw
A4, B4 = ("No names: the build stops", d4(False)), ("@Named: one answer for each", d4(True))
FIG4 = figure("With a name, each class asks for one route", "A dotted arrow is a possible answer, and a solid arrow is the answer in the plan.",
              compare(L4, 146, A4, B4), compare(L4, 146, A4, B4, wide=False), "From the app of the lab. With no names, the error is `Route is provided twice`.")

# ------------------------------------------------------------------ part 6
S5 = """Report a mistake and continue. Then one build shows all the mistakes, and you do not repair them one at a time.

`CompileTimeMistakesDemo` puts the three broken crews into one build. It prints three errors:

```text
exit code: COMPILATION_ERROR
e: [ksp] Twice.kt:13: Route is provided twice: ...
e: [ksp] Missing.kt:8: MovingDay needs Crew needs Truck needs Driver: nobody provides Driver. ...
e: [ksp] Cycle.kt:7: Dependency cycle: Truck needs Driver needs Truck. ...
```

`logger.error` does not stop the processor. It marks the build as failed, and the code continues. An exception stops all: you saw it above as `INTERNAL_ERROR`.

Each check gives the symbol that you must edit:

| Mistake | The error is on | Why there |
|---|---|---|
| Missing class | The parameter that asks | Here you see who needs it |
| Circle | The parameter that closes it | Without it, there is no circle |
| Two bindings | The second function | The first one was good alone |

The processor looks for two bindings one time, before the walk, because they belong to the modules. Then it walks through each component. It writes a component only if there was no error.

So after a failed build, the file is missing, and KSP can add lines like this one:

```text
e: [ksp] MovingDayApp.kt:6: Unresolved reference 'GeneratedMovingDayComponent'.
```

This is a result of the first error, and not a new mistake. Read from the top, and repair the lines with a message from your processor.

What do the checks not see? They know types, names and constructors. They do not know if a constructor throws an exception, or if 42 minutes is correct. They also do not tell you about a binding that nobody uses. I added a third route that nobody asks for, and the build was good, with no warning. The component had no line for it.

Next action: do the lab. You write the two checks."""

# ------------------------------------------------------------------ drill: compiled and run in scratch
DRILL_K = """fun findCycle(needs: Map<String, List<String>>, start: String): List<String>? {
    val done = mutableSetOf<String>()
    val path = mutableListOf<String>()
    fun visit(name: String): List<String>? {
        if (name in done) return null                                  // ready: shared, not a circle
        if (name in path) return path.dropWhile { it != name } + name  // we are in it now
        path += name                                                   // on the way in
        for (n in needs[name].orEmpty()) visit(n)?.let { return it }
        path.removeAt(path.lastIndex)                                  // on the way out
        done += name
        return null
    }
    return visit(start)
}"""
DRILL_J = """static List<String> findCycle(Map<String, List<String>> needs, String start) {
    return visit(start, needs, new HashSet<>(), new ArrayList<>());
}

static List<String> visit(String name, Map<String, List<String>> needs, Set<String> done, List<String> path) {
    if (done.contains(name)) return null;                              // ready: shared, not a circle
    if (path.contains(name)) {                                         // we are in it now
        List<String> circle = new ArrayList<>(path.subList(path.indexOf(name), path.size()));
        circle.add(name);
        return circle;
    }
    path.add(name);                                                    // on the way in
    for (String n : needs.getOrDefault(name, List.of())) {
        List<String> circle = visit(n, needs, done, path);
        if (circle != null) return circle;
    }
    path.remove(path.size() - 1);                                      // on the way out
    done.add(name);
    return null;
}"""

# ------------------------------------------------------------------ the record
L = {
 "id": "cap5-02", "format": 2,
 "title": "Wiring mistakes as compile errors",
 "minutes": 65,
 "goal": "By the end, your processor finds a missing class, a circle and two bindings for one type. It reports all of them in one build. You can also write a module for a class from a library, and use `@Named` for two objects of one type.",
 "before": [{"id": "cap5-01", "idea": "A processor walks from the component interface down, and writes each class after the classes that it needs."},
            {"id": "ksp-05", "idea": "`logger.error` with a symbol gives an error with a file and a line."},
            {"id": "cap4-01", "idea": "A walk that keeps its path finds a circle."}],
 "warmup": {
  "q": "A small container with reflection checks nothing. It has two bindings for `Route`: the highway and the back roads. The driver asks for a route. What occurs?",
  "options": ["An exception that names the two bindings", "The program stops when the container starts", "No error: the driver gets one of them", "The driver gets a list with the two routes"],
  "answer": 2,
  "why": "`RunTimeMistakesDemo` printed `no error: the driver takes the back roads`. The container keeps the bindings in a map, and the second one replaces the first. The processor of this lesson stops the build in this case."
 },
 "sections": [
  {"h": "Three mistakes, three failures", "body": S0, "figure": FIG0,
   "refs": [{"title": "Class.getDeclaredMethods (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Class.html#getDeclaredMethods()", "kind": "docs"}],
   "try": {"title": "Run three broken crews", "minutes": 4,
    "steps": ["In `injector/src/demo/kotlin/workbench/injector/l02/demo`, read `missing/Missing.kt`, `cycle/Cycle.kt` and `twice/Twice.kt`. Guess which one gives no error.",
              "Run the command of the box from the `labs` folder.",
              "Run the Java demo. It asks the same container for the same crews."],
    "code": demo("RunTimeMistakesDemo"),
    "expect": "The first crew gives an `IllegalStateException`, with 19 stack frames in Kotlin and 18 in Java. The second one gives a `StackOverflowError` with 1024 frames. The first lines of this trace can be different in each run. The third one prints `no error: the driver takes the back roads`."}},
  {"h": "A missing class, with the way to it", "body": S1, "figure": FIG1,
   "refs": [{"title": "javax.annotation.processing.Messager (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.compiler/javax/annotation/processing/Messager.html", "kind": "docs"}],
   "try": {"title": "Find the mistakes in the build", "minutes": 4,
    "steps": ["Run the command of the box. It compiles the three files of the last box in one build.",
              "Compare each error with the failure of the last box.",
              "Run the Java demo. It has a javac processor with the first two checks."],
    "code": demo("CompileTimeMistakesDemo"),
    "expect": "The Kotlin demo prints `exit code: COMPILATION_ERROR` and three errors: `Twice.kt:13`, `Missing.kt:8` and `Cycle.kt:7`. The Java demo prints `javac succeeded: false`, and then `Missing.java:7: error: MovingDay needs Crew needs Truck needs Driver: nobody provides Driver` and `Cycle.java:6: error: Dependency cycle: Truck needs Driver needs Truck`."}},
  {"h": "A circle is still on the path", "body": S2, "figure": FIG2,
   "try": {"title": "Let the driver wait for the truck", "minutes": 5,
    "steps": ["Run the command of the box. It is the first walk, with no path.",
              "In `injector/app/src/l02/kotlin/workbench/injector/app/l02/Driver.kt`, remove the `//` before `val truck: Truck,`. Run `./gradlew -q :injector:app:kspL02Kotlin --offline`.",
              "On the same line, write `val crew: Crew,` in place of the truck. Guess the circle, and run the task again.",
              "Put the line back as it was, with `//`."],
    "code": demo("FirstWalkDemo"),
    "expect": "The first walk ends with `INTERNAL_ERROR`, and it names no class. More than 1,000 frames are from the walk, and the exact number can change. The real build says `Driver.kt:12: Dependency cycle: Truck needs Driver needs Truck.` With the crew, it says `Crew needs Truck needs Driver needs Crew.`, on the same line 12."}},
  {"h": "A module for a class that you cannot change", "body": S3, "figure": FIG3,
   "try": {"title": "Make the module a class", "minutes": 3,
    "steps": ["Open `injector/app/src/l02/kotlin/workbench/injector/app/l02/RouteModule.kt`. Change the word `object` to `class`.",
              "Guess the first error. Run `./gradlew -q :injector:app:kspL02Kotlin --offline` from the `labs` folder.",
              "Undo the change."],
    "expect": "The first error is `RouteModule.kt:11: @Module goes on an object, so the component can call its functions, but RouteModule is not an object`. Two errors with `nobody provides` follow, because the processor does not use the module. The last two lines say `Unresolved reference`."}},
  {"h": "Two objects of one type need names", "body": S4, "figure": FIG4,
   "try": {"title": "Send the truck and the family on two roads", "minutes": 5,
    "steps": ["Run the command of the box. Which road does the truck take?",
              "Open `injector/app/build/generated/ksp/l02/kotlin/workbench/injector/app/l02/GeneratedMovingDayComponent.kt`, and find the two routes.",
              "In `RouteModule.kt`, change `back roads` in `@Named` to `highway`. Guess the errors, and run `./gradlew -q :injector:app:kspL02Kotlin --offline`.",
              "Undo the change."],
    "code": demo("MovingDayApp", app=True),
    "expect": "The app prints `Sam drives truck MOVE-1 on the highway (42 min)` and `the family takes the back roads (51 min)`. With two highways, the build has two real errors: `RouteModule.kt:16: @Named(\"highway\") Route is provided twice`, and `MovingDay.kt:12: MovingDay needs @Named(\"back roads\") Route: nobody provides` it. Two lines with `Unresolved reference` can follow."}},
  {"h": "One build shows all mistakes", "body": S5,
   "no_figure": "The part gives three mistakes with the place of the error and its reason. That is a table."}
 ],
 "analogy": "It is the evening before the move, and you check the plan. You call the truck company. They need to know the driver. You call the driver. He says: \"I come when the truck picks me up.\" Now you have two people on the phone, and each one waits for the other.\n\nThe people on the phone are the path of the walk. The people who said yes are the ready classes. A circle is a call to a person who is already on the phone.\n\nA missing driver is a name that nobody has a number for. Two routes on the table with no name on them are two bindings for one type. Write \"highway\" on one and \"back roads\" on the other.\n\nThe picture breaks in one place. Two people can find a solution when they talk. Two constructors cannot. You must change one of them.",
 "in_your_world": "Read the last start of a service that failed because of its wiring. Look for three things in the message: who asked, why, and what to do. Many messages have only the first one.\n\nThe same three parts help in each check that you write: for a configuration file, a schema or a pull request. Name the place to edit, name the way to it, and report all problems in one run.",
 "mistake": "The usual mistake is to say \"I met this class before, so it is a circle\". It works for the broken crew. Then two good classes need the same route, and the build stops for no reason. Two classes that share a third one are no circle.\n\nAsk two questions, in this order. Is the class ready? Then it is shared. Is it on the path? Then it is a circle. A test with a shared class shows the difference, so write one.",
 "compare": {
  "title": "One mistake, reported to javac and to KSP",
  "java": {"title": "GraphCheckProcessor (javac)", "src": """// in the processor: the message, and the element
processingEnv.getMessager().printMessage(Diagnostic.Kind.ERROR,
        String.join(" needs ", needs) + ": nobody provides " + name, askedBy);

// what the demo prints
// Missing.java:7: error: MovingDay needs Crew needs Truck needs Driver: nobody provides Driver"""},
  "kotlin": {"title": "Graph (KSP)", "src": """// in the processor: the message, and the symbol
logger.error(
    (path + dependency.key).joinToString(" needs ") +
        ": nobody provides ${dependency.key}. ${hint(dependency.key)}",
    dependency.node,
)

// what the build prints
// e: [ksp] /.../Missing.kt:8: MovingDay needs Crew needs Truck needs Driver: nobody provides Driver. ..."""},
  "note": "The two calls have the same form: a message, and the thing that it is about. Each tool adds the file and the line.\n\nEach call marks the build as failed, and the processor continues. So the two processors report more than one mistake in one build.\n\nThe line numbers are different because the two demo files are different. Each error is on the truck, the class that asks."
 },
 "worked": {
  "title": "Bind a ramp from a library",
  "steps": [
   {"say": "The truck needs a ramp for heavy furniture. The class comes from a library, so you cannot add `@Inject`.", "code": "class LoadingRamp(val lengthCm: Int)        // from a library", "lang": "kotlin", "alt_lang": "java", "alt_code": "public class LoadingRamp {                  // from a library\n    public LoadingRamp(int lengthCm) { /* ... */ }\n}"},
   {"say": "First, ask for it in the constructor of the truck, and build. The processor names the gap: `Truck.kt:7: MovingDay needs Crew needs Truck needs LoadingRamp: nobody provides LoadingRamp.`", "code": "@Singleton\nclass Truck @Inject constructor(val driver: Driver, val ramp: LoadingRamp)", "lang": "kotlin", "alt_lang": "java", "alt_code": "@Inject\npublic Truck(Driver driver, LoadingRamp ramp) { /* ... */ }"},
   {"say": "Now write a module with one function. An `Int` cannot come from the plan here, so the function has the number.", "code": "@Module\nobject RampModule {\n    @Provides\n    fun ramp(): LoadingRamp = LoadingRamp(240)\n}", "lang": "kotlin", "alt_lang": "java", "alt_code": "@Module\npublic final class RampModule {\n    public static final RampModule INSTANCE = new RampModule();\n    private RampModule() { }\n\n    @Provides\n    public LoadingRamp ramp() { return new LoadingRamp(240); }\n}"},
   {"say": "Build again. The component has a function for the ramp, because there is no `@Singleton`. The truck calls it one time.", "code": "private val truck: Truck = TruckFactory.create(driver, newLoadingRamp())\n\nprivate fun newLoadingRamp(): LoadingRamp = RampModule.ramp()", "lang": "kotlin", "alt_lang": "java", "alt_code": "private final Truck truck = TruckFactory.create(driver, newLoadingRamp());\n\nprivate LoadingRamp newLoadingRamp() { return RampModule.INSTANCE.ramp(); }"}
  ]
 },
 "lab": {
  "title": "Write the checks",
  "minutes": 15,
  "files": [f"{SRC}/main/kotlin/workbench/injector/l02/Graph.kt"],
  "run": "./gradlew :injector:test --tests 'workbench.injector.l02.*' --offline",
  "steps": [
   "Run the tests from the `labs` folder. Seven of eight fail. The one that passes tests a module that is not an object, and you get this check complete.",
   "Read `Key`, `Binding` and `Dependency` in `Bindings.kt`. A binding has its dependencies, a `node` for errors, and an `origin` for messages.",
   "In `Graph.kt`, write `checkDuplicates`. If the key has no name, an `@Inject` constructor comes first in the list. Now three tests pass.",
   "Write `creationOrder` with a path. For each dependency, there are four cases: missing, ready, on the path, or new. All eight tests pass.",
   "Let the driver wait for the truck in the app again, as in the third box. Build with `-Pmine=l02`, and read your own message. Undo the change."
  ],
  "hints": [
   "`(path + dependency.key).joinToString(\" needs \")` works, because a `Binding` prints as its key.",
   "Look in `done` before you look on the path. If not, a shared route becomes a circle.",
   "`path.dropWhile { it.key != target.key } + target` gives the circle from its start."
  ],
  "done_when": "All eight tests in `GraphChecksTest` pass. One of them wants exactly three errors from one build."
 },
 "drill": {
  "title": "Find a circle, from memory",
  "minutes": 5,
  "prompt": "Close this page. Write `findCycle(needs, start)`. The map `needs` has the names that each class needs. The function gives the first circle, such as `[Truck, Driver, Truck]`, or `null`. Test it with a shared class too: the result must be `null`. Then write it in the other language.",
  "answer": {"lang": "kotlin", "src": DRILL_K, "alt": {"lang": "java", "title": "FindCycle.java", "src": DRILL_J}}
 },
 "recap": [
  "A container with no check meets a missing class and a circle when the program runs. It does not see two bindings for one type at all.",
  "The path of the walk gives the message its reason: who needs whom, from the app to the missing class.",
  "A class on the path is a circle. A class that is ready is shared. Ask in this order: ready, then path.",
  "A module is an object with `@Provides` functions. It gives the plan a class that you cannot change.",
  "A key is a type and a name. `@Named` makes two keys from one type, and a typing error in a name is a missing class.",
  "`logger.error` does not stop the processor, so one build shows all mistakes. Repair the first errors, and the other lines go away."
 ],
 "quiz": [
  {"q": "The path is `MovingDay`, `Crew`, `Truck`, `Driver`. The driver asks for `Crew`. What does the processor report?",
   "options": ["`MovingDay needs Crew needs Truck needs Driver needs Crew`", "`Crew needs Truck needs Driver needs Crew`", "`Driver needs Crew needs Driver`", "Nothing, because the crew is shared"],
   "answer": 1,
   "why": "The circle starts at the class that comes again. The code drops `MovingDay`, because it is not in the circle. The crew is not ready, so it is not shared."},
  {"q": "`Crew` and `MovingDay` both need the singleton `Route`. The walk meets the route a second time. What occurs?",
   "options": ["An error: `Dependency cycle`", "An error: `Route is provided twice`", "The component builds a second route", "Nothing: the route is ready, so it is shared"],
   "answer": 3,
   "why": "The walk finished the route the first time. It looks in the list of the ready classes before it looks on the path. Two bindings for one type are something different: there, two functions provide the route.",
   "from": "cap4-01"},
  {"q": "A module has `@Named(\"highway\")`, and the driver asks for `@Named(\"Highway\")`. What does the build say?",
   "options": ["Nobody provides `@Named(\"Highway\") Route`", "Nothing, because capital letters do not count", "`Route` is provided twice", "Nothing, and the driver gets `null`"],
   "answer": 0,
   "why": "The name is a part of the key, and the two texts are different. So the key of the driver has no binding. The message has the full way to the driver."},
  {"q": "Your processor throws an exception with a good message when it finds a mistake. What do you lose?",
   "options": ["Nothing, because KSP shows the message too", "Only the color of the message", "The other mistakes of the same build", "The factories of the last build"],
   "answer": 2,
   "why": "An exception stops the processor at the first mistake. `logger.error` marks the build as failed and continues. It also gives the file and the line of the symbol.",
   "from": "ksp-05"},
  {"q": "The build prints `RouteModule.kt:16: ... provided twice`, and then two lines with `Unresolved reference 'GeneratedMovingDayComponent'`. What do you repair?",
   "options": ["The import in the app", "Only the module, and then you build again", "The generated file", "The version of KSP"],
   "answer": 1,
   "why": "The processor writes no component after an error. So the app uses a class that does not exist. With a good module, the component comes back, and the two lines go away."}
 ],
 "flashcards": [
  {"front": "What is the path of a walk?", "back": "The list of the classes that the walk is in now, from the app to this place."},
  {"front": "How does the processor find a circle?", "back": "A class asks for a class that is on the path. First look if that class is ready, because then it is shared."},
  {"front": "When do you write a module?", "back": "When you cannot add `@Inject`: for a class from a library, for an interface, or for an object that needs more than a constructor call."},
  {"front": "What is the key of a binding?", "back": "The type and, if there is one, the name from `@Named`."},
  {"front": "Where is the error for a circle?", "back": "On the parameter that closes it. Without this parameter, there is no circle."},
  {"front": "Why use `logger.error` and not an exception?", "back": "The processor continues, so one build shows all mistakes, each with its file and line."}
 ],
 "terms": [
  {"term": "Missing binding", "plain": "A class needs a type, and no constructor and no function provides it."},
  {"term": "Circle", "plain": "A way of needs that comes back to its start. The messages call it a dependency cycle."},
  {"term": "Path", "plain": "The classes that the walk is in now."},
  {"term": "Module", "plain": "An object with functions that say how to build classes."},
  {"term": "@Provides", "plain": "The mark of a function that provides its return type to the plan."},
  {"term": "Qualifier", "plain": "A name that makes two bindings of one type different."},
  {"term": "Key", "plain": "What a binding answers to: a type and, if there is one, a name."}
 ],
 "explain_back": {
  "prompt": "A colleague says: \"The walk already has a list of the ready classes. Why does it need a second list for the path?\" Explain it with the truck and the driver.",
  "answer": "The first list has only the classes that are complete. When the driver asks for the truck, the truck is not complete: the walk is still in it, and it waits for the driver. So the first list says nothing, and the walk goes into the truck again, until the stack is full. The path has the classes that the walk is in. The truck is there, so this is a circle, and the names from the truck on are the message. Keep the first list too. Without it, the walk goes through a shared route again for each class that needs it."
 },
 "deeper": {
  "minutes": 4,
  "body": "How do you open a circle? There are three good ways:\n\n- Move the thing that both classes need into a third class. Then the two classes need the third one, and not each other.\n- Pass the truck as a parameter of a method, at the moment when the driver needs it.\n- Make one of them wait, with `Lazy`. The processor of this capstone refuses this too, and the lesson on the payoff says why.\n\nThe first way is the best one in most cases. A circle often shows that one class has two jobs.\n\nThe walk is cheap. It goes into each class one time. The expensive part is to find the type of a parameter, and the code does this one time for each binding, with `by lazy`.\n\nYou can add more checks with the same walk. One useful check is a warning for a binding that nobody uses. A different one is a warning for a singleton that keeps an object which must be new each time."
 },
 "sources": [
  {"title": "Class.getDeclaredMethods (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Class.html#getDeclaredMethods()"},
  {"title": "javax.annotation.processing.Messager (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.compiler/javax/annotation/processing/Messager.html"},
  {"title": "KSP overview (Kotlin docs)", "url": "https://kotlinlang.org/docs/ksp-overview.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/cap502_stage.py)
from cap502_stage import STAGE
L["stage"] = STAGE
if __name__ == "__main__":
    save(L, 6)
