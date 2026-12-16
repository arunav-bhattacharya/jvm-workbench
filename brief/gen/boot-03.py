"""Lesson boot-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/boot-03.py

Each result in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max, 12 cores, 32 GB, macOS 27.0.1,
OpenJDK 25.0.5, Kotlin 2.4.21). No GraalVM is on this Mac, so each fact about a native image comes from the documentation,
and the text says so. The runs, the sources and the choice of each figure are in brief/retrofit/boot-03.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, tw

UNIT = "l03"
SRC = "labs/startup/src"
P = f"java/workbench/startup/{UNIT}/demo"
K = f"kotlin/workbench/startup/{UNIT}/demo"
read = lambda p: (ROOT / p).read_text()
run = lambda cls, args="": f"./gradlew -q :startup:demo -Pmain=workbench.startup.{UNIT}.demo.{cls}{' -Pargs=' + args if args else ''} --offline"
def demo(name, args=""):
    """A Java demo Foo.java and its Kotlin twin Foo.kt (class FooKt), read from the lab files."""
    d = {"lang": "java", "title": f"{name}.java", "src": read(f"{SRC}/demo/{P}/{name}.java"), "run": run(name, args), "file": f"{SRC}/demo/{P}/{name}.java"}
    d["alt"] = {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{SRC}/demo/{K}/{name}.kt"), "run": run(name + "Kt", args), "file": f"{SRC}/demo/{K}/{name}.kt"}
    return d
def bash(*lines): return {"lang": "bash", "title": "terminal", "src": "\n".join(lines), "run": ""}
def save(L, video_min=0.0):
    """Write the record, and print the time estimate: read time, boxes, task, questions, drill, video."""
    words = sum(len(re.sub(r"```.*?```", " ", s["body"], flags=re.S).split()) for s in L["sections"])
    m = words / 130 + sum(s["try"]["minutes"] for s in L["sections"] if "try" in s) + 3 * len(L["lab"]["steps"]) + 5 + L["drill"]["minutes"] + video_min
    out = ROOT / f"content/lessons/{L['id']}.json"
    out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
    print(out, f"{words} words, estimate {m:.0f} min, record says {L['minutes']}")

NI = "https://github.com/oracle/graal/blob/master/docs/reference-manual/native-image/"
META, CINIT, BASIC, PGO, MEM, AGENT = NI + "ReachabilityMetadata.md", NI + "ClassInitialization.md", NI + "NativeImageBasics.md", NI + "PGO.md", NI + "MemoryManagement.md", NI + "AutomaticMetadataCollection.md"
SCHEMA = NI + "assets/reachability-metadata-schema-v1.2.0.json"
QBUILD = "https://github.com/quarkusio/quarkus/blob/main/docs/src/main/asciidoc/building-native-image.adoc"
QTIPS = "https://github.com/quarkusio/quarkus/blob/main/docs/src/main/asciidoc/writing-native-applications-tips.adoc"

# ------------------------------------------------------------------ part 1 (the video is at this index)
S0 = """Before you think about a native image, ask one question. Does your program find a class by a name that only exists at run time?

A native image is one file that runs without a JVM. The tool `native-image` makes it from your JARs. It comes with GraalVM, or with Mandrel, which is a smaller version for Quarkus. A plain OpenJDK does not have the tool.

The build has three steps:

1. It starts at `main`, and follows each call that it sees. It keeps what it can reach.
2. It runs some static code, and stores the objects in the file.
3. It compiles all code that it keeps to machine code.

Everything else stays out. After the build, nothing can come in: there is no class loading. This is the closed world.

There is no GraalVM on the test Mac, so `ClosedWorldDemo` is a model with a normal JVM. It starts at `main`, and follows each class name in the class files with the tool `jdeps`. Only these classes go into a new JAR. Then it runs the JAR, and gives it the name `ParcelScanned`:

```text
== no list ==
in the JAR: [DepotProgram, TrackRequest]
  PX-1042 is OUT FOR DELIVERY
  Exception in thread "main" java.lang.ClassNotFoundException: ...world.ParcelScanned
  exit 1
== a list with ParcelScanned ==
in the JAR: [DepotProgram, ParcelScanned, TrackRequest]
  PX-1042 is OUT FOR DELIVERY
  a parcel was scanned
  exit 0
```

`TrackRequest` is in, because the code has `new TrackRequest()`. `ParcelScanned` is out, because its name comes from an argument. The class `YearReport` is never in, and nobody misses it.

The real tool does more than the model. It follows methods and not only classes, and it also cuts the JDK down. It understands `Class.forName("a.B")` with the name in the code. A missing class ends with `MissingReflectionRegistrationError`. (Not measured on the test Mac. Source: the GraalVM documentation.)

So the build needs a list from you, for each thing that only data names. The third part shows this list.

Next action: run the box below, and find the line that the model did not see."""
def world(listed):
    """The same four classes: inside the frame of the binary, or outside."""
    def draw(s, x, y):
        s.rect(x + 2, y + 2, 316, 176 if listed else 104, "card")
        s.text(x + 160, y + 22, "inside the binary", "cap")
        s.card(x + 16, y + 42, 112, 40, "main", "sky")
        s.line(x + 132, y + 62, x + 170, y + 62, "ln", True)
        s.card(x + 176, y + 42, 132, 40, "TrackRequest", "sky")
        if listed:
            s.card(x + 16, y + 124, 112, 40, "your list", "butter")
            s.line(x + 132, y + 144, x + 170, y + 144, "ln", True)
            s.card(x + 176, y + 124, 132, 40, "ParcelScanned", "acc")
        else:
            s.text(x + 72, y + 149, "no arrow: left out", "cap")
            s.card(x + 176, y + 124, 132, 40, "ParcelScanned", "stone")
    return draw
L0 = "The same program in two builds. In both, main calls TrackRequest, and both are inside the binary. Without a list, no arrow goes to ParcelScanned, and it is outside the binary. With a list, an arrow goes from the list to ParcelScanned, and it is inside."
A0, B0 = ("No list", world(False)), ("A list with ParcelScanned", world(True))
FIG0 = figure("A class that only data names is in the binary only if you list it",
              "An arrow shows how the build finds a class.",
              compare(L0, 182, A0, B0), compare(L0, 182, A0, B0, wide=False),
              "The same result as `ClosedWorldDemo`, which is a model of the build with a normal JVM.")

# ------------------------------------------------------------------ part 2
S1 = """Choose a native image for a quick start and little memory. Do not choose it for the highest speed under load.

The Quarkus project measured one of its services in three ways. (Not measured on the test Mac. Source: the Quarkus guide to native builds. The run had Quarkus 3.34.3, JDK 25.0.2, GraalVM Community Edition and 4 CPUs.)

| | JVM | JVM with AOT cache | Native image |
|---|---|---|---|
| First request after | 4,417 ms | 1,859 ms | 581 ms |
| Requests per second at full load | 13,265 | 12,389 | 5,411 |
| Memory (RSS) | 304 MiB | 240 MiB | 95 MiB |
| Build | about 30 s | a build and a training | 3 to 10 minutes |

The start is so quick because much of its work is already done. No class loads, nothing is verified, and no interpreter runs. The machine code is in the file.

Now look at the second line. At full load, the native image answers 59% fewer requests. Why?

A JVM watches your program while it runs. The JIT compiler sees which way an `if` goes, and which class a call meets. Then it makes machine code for exactly this case. The build of a native image has never seen your program run. So it must make code for each case.

There is a repair, with the name profile-guided optimization. You build the program one time with counters, run it with real work, and build it again with the numbers. Only Oracle GraalVM has this. The free Community Edition does not.

The garbage collector is also a different one. The default is Serial, which uses one thread. G1 works only with Oracle GraalVM on Linux.

The last line is a cost for you. The guide says that a build needs 4 to 8 GB of memory. So most teams work with a normal JVM each day, and build the native image on a server.

Next action: write down the limit of your service. Is it the start, the memory, or the requests per second?"""
R1 = [("JVM", 4417, "4,417 ms", "stone"), ("JVM with AOT cache", 1859, "1,859 ms", "stone"), ("native image", 581, "581 ms", "stone")]
L1 = "Time to the first request of one Quarkus service. JVM: 4,417 ms. JVM with an AOT cache: 1,859 ms. Native image: 581 ms."
FIG1 = figure("The native image answers its first request after 581 ms, and the JVM after 4,417",
              "Time from the launch to the first request, in milliseconds.",
              bars(R1, 4417, L1, 2), bars(R1, 4417, L1, 2, wide=False),
              "Not measured on the test Mac. Source: the Quarkus guide to native builds, measured by the Quarkus project.")

# ------------------------------------------------------------------ part 3
S2 = """Write one entry for each class that your code finds by name. List the class, and each member that the code uses.

The file has the name `reachability-metadata.json`. It is in the folder `META-INF/native-image/<groupId>/<artifactId>/` of your JAR. These two names identify a library, for example `com.example` and `tracker`.

The message reader of the parcel service makes an event like this:

```java
Class<?> type = Class.forName(typeName);                       // a name from data
return type.getConstructor(String.class, String.class, long.class)
        .newInstance(parcelId, depot, weightGrams);
```

```kotlin
val type = Class.forName(typeName)                             // a name from data
return type.getConstructor(String::class.java, String::class.java, Long::class.javaPrimitiveType)
    .newInstance(parcelId, depot, weightGrams)
```

So the entry needs the class and this constructor. Later the code calls `parcelId()` by its name, so the entry needs this method too:

```json
{ "reflection": [ {
    "condition": { "typeReached": "tracker.EventDecoder" },
    "type": "tracker.ParcelScanned",
    "methods": [
      { "name": "<init>", "parameterTypes": ["java.lang.String", "java.lang.String", "long"] },
      { "name": "parcelId", "parameterTypes": [] } ] } ] }
```

The figure shows the parts. A constructor has the name `<init>`. Each method needs `parameterTypes`, also when the list is empty. The condition is optional. With it, the entry is active only after the program uses `EventDecoder`.

The file can have four keys at the top: `reflection`, `resources`, `foreign` and `comment`. `resources` is for files in your JAR that the code opens by name. Old pages on the internet show other keys, and the current schema refuses them.

You do not have to write all of it by hand. GraalVM has an agent that watches a normal run and writes the file. It sees only what the run does, so use your tests for it:

```bash
java -agentlib:native-image-agent=config-output-dir=build/ni -jar tracker.jar
```

`DynamicLookupDemo` calls a method by two names from the command line, and prints the entry that it needs. The rules of the file in this part are from the GraalVM documentation and its schema, and not from a build.

Next action: run the box below with a class of your choice, and read the entry."""
def anatomy(wide):
    rows = [("condition", "typeReached: EventDecoder", "when this class is in use", "stone"),
            ("type", "ParcelScanned", "the class found by name", "acc"),
            ("method", "<init> (String, String, long)", "its constructor", "lilac"),
            ("method", "parcelId ()", "a method called by name", "lilac")]
    W, h = (700, 46) if wide else (340, 66)
    k = 50 if wide else 0                                  # moves the drawing to the centre line
    s = Svg(W, h * 4 + 8, "One entry of the metadata and its four parts. The condition: active after EventDecoder is in use. The type: ParcelScanned, the class that the code finds by name. The first method, init with two strings and a long: its constructor. The second method, parcelId: a method that the code calls by name.")
    for i, (key, val, why, hue) in enumerate(rows):
        y = 4 + i * h
        if wide:
            s.text(88 + k, y + 24, key, "cap", "end")
            s.card(100 + k, y, 266, 38, val, hue)
            s.line(398 + k, y + 19, 374 + k, y + 19, "ln", True)
            s.text(408 + k, y + 24, why, "lbl", "start")
        else:
            s.card(20, y, 300, 36, val, hue)
            s.text(170, y + 53, key + ": " + why, "cap")
    return s.svg()
FIG2 = figure("One entry names the class and each member that the code uses",
              "The parts of one entry in `reachability-metadata.json`.",
              anatomy(True), anatomy(False),
              "The entry for the message reader. A member that is not in the list is not in the binary for a call by name.")

# ------------------------------------------------------------------ part 4
S3 = """For a dynamic proxy, list its interfaces, and keep their order. A proxy is an object that Java makes at run time. It has the interfaces that you name, and one handler gets all its calls.

Why is it in this lesson? Java makes a new class for each proxy, and a native image cannot make a class at run time. So the build must make it, and it must know the interfaces.

The entry has a list in place of a class name:

```json
{ "reflection": [ { "type": { "proxy": ["tracker.DepotClient", "java.lang.AutoCloseable"] } } ] }
```

The order is a part of the name. `ProxyOrderDemo` makes three proxies from two interfaces on a normal JVM:

```text
first : jdk.proxy1.$Proxy0 [DepotApi, AutoCloseable]
second: jdk.proxy1.$Proxy1 [AutoCloseable, DepotApi]
same class for (A, B) and (B, A)? false
same class for (A, B) twice?      true
OUT FOR DELIVERY PX-1042
```

The second proxy has the same two interfaces in another order, and it is another class. The third one has the first order again, and Java used the first class again.

So an entry with the wrong order is an entry for another class. The build accepts it, and the program fails when it makes the proxy.

Who makes proxies in your programs? Often it is not your code. A library for web calls gives you an object for an interface, and that object is a proxy. A framework for transactions does the same. So read the documentation of the library first. Many libraries have the metadata in their own JAR.

Data can name more than classes: files in the JAR, objects that Java reads from bytes, and calls from C code. Each has its place in the same file. (Source: the GraalVM documentation.)

Next action: run the box below, and compare the names of the two classes."""
def order(a, b, cls, hue):
    def draw(s, x, y):
        for k, (dx, name) in enumerate(((2, a), (164, b))):
            s.card(x + dx, y + 4, 154, 44, f"{k + 1}. {name}", "peach" if name == "DepotApi" else "lilac")
            s.line(x + dx + 77, y + 52, x + (126 if k == 0 else 194), y + 94, "ln", True)
        s.card(x + 90, y + 100, 140, 44, cls, hue)
    return draw
L3 = "Two proxies from the same two interfaces. In the first, DepotApi is number one and AutoCloseable is number two, and Java makes the class Proxy0. In the second, AutoCloseable is number one and DepotApi is number two, and Java makes another class, Proxy1."
A3, B3 = ("DepotApi first", order("DepotApi", "AutoCloseable", "$Proxy0", "stone")), ("AutoCloseable first", order("AutoCloseable", "DepotApi", "$Proxy1", "acc"))
FIG3 = figure("The same two interfaces in another order make another class",
              "Two proxies, and the class that Java makes for each.",
              compare(L3, 148, A3, B3), compare(L3, 148, A3, B3, wide=False),
              "From `ProxyOrderDemo` on the test Mac, JDK 25.0.5.")

# ------------------------------------------------------------------ part 5
S4 = """Keep the clock, random numbers and passwords out of static code. In a native image, the build can run this code, and each start gets the same value.

Static code normally runs at the first use of a class. A native build can run it earlier, in the build. It stores the objects in the file, in a part with the name image heap. At the start, the objects are there.

This is good for a table of postcodes. It is bad for these two fields:

```java
static final Instant STARTED_AT = Instant.now();
static final Random JITTER = new Random();
```

```kotlin
val startedAt: Instant = Instant.now()
val jitter = Random()
```

The second one gives a random wait before a retry, so that many copies do not all try again at the same moment.

`BuildTimeInitDemo` is a model with a normal JVM. First it starts a program two times. Then one process runs the static code and writes the objects into a file, and two later starts read this file:

```text
the static code runs at each start:
  started at 2026-12-15T23:00:44.758537Z, wait 217 ms
  started at 2026-12-15T23:00:44.837574Z, wait 98 ms
the static code runs one time, in the build:
  started at 2026-12-15T23:00:44.922255Z, wait 60 ms
  started at 2026-12-15T23:00:44.922255Z, wait 60 ms
```

The time is wrong for each start, and the wait is not random. All copies of the service now try again at the same moment.

When does a real build do this? GraalVM does it for most classes of the JDK. For your classes, it does it only when it can prove that it is safe. Quarkus does it for all classes.

The build stops when it finds a `Random` among the stored objects. The documentation has no such check for a time. (Not measured on the test Mac. Source: the documentation of GraalVM and of Quarkus.)

The repair is an option of the build: `--initialize-at-run-time=tracker.InstanceInfo`. A better repair is to make such values in a method that runs at the start.

Next action: search your code for `static final` fields with `now()`, `Random` or `getenv`."""
def init(build):
    def draw(s, x, y):
        if build:
            s.card(x + 82, y + 4, 156, 42, "static code", "acc")
            s.line(x + 130, y + 50, x + 84, y + 92, "ln", True)
            s.line(x + 190, y + 50, x + 236, y + 92, "ln", True)
        else:
            for dx in (4, 168):
                s.card(x + dx, y + 4, 148, 42, "static code", "stone")
                s.line(x + dx + 74, y + 50, x + dx + 74, y + 92, "ln", True)
        for dx, name, val in ((4, "start 1", "60 ms" if build else "217 ms"), (168, "start 2", "60 ms" if build else "98 ms")):
            s.card(x + dx, y + 98, 148, 52, name, "sky", sub="wait " + val)
    return draw
L4 = "Two starts of one program. On the left, each start has its own run of the static code, and the two starts wait 217 and 98 ms. On the right, the static code ran one time in the build, and an arrow goes from there to both starts. Both wait 60 ms."
A4, B4 = ("At each start", init(False)), ("One time, in the build", init(True))
FIG4 = figure("Static code in the build gives each start the same value",
              "A random wait before a retry, in two starts of the same program.",
              compare(L4, 154, A4, B4), compare(L4, 154, A4, B4, wide=False),
              "From `BuildTimeInitDemo`, a model of the build with a normal JVM. Your values will be different.")

# ------------------------------------------------------------------ part 6
S5 = """In a Quarkus service, use annotations in place of the JSON file. Quarkus writes the file in the build.

Quarkus is a framework for services in Java and Kotlin. It does much of its work in the build, and not at the start. A library comes as an extension, and the extension knows which classes the library finds by name. So you list only your own classes.

For a class that you can change, put the annotation on it:

```java
@RegisterForReflection
public record ParcelScanned(String parcelId, String depot, long weightGrams) { }
```

```kotlin
@RegisterForReflection
data class ParcelScanned(val parcelId: String, val depot: String, val weightGrams: Long)
```

For the classes of another team, use `targets` on an empty class of your own:

```java
@RegisterForReflection(targets = {DepotReply.class, DepotError.class})
public class DepotReflection { }

@RegisterForProxy(targets = {DepotClient.class, AutoCloseable.class})   // keep the order
public class DepotProxy { }
```

```kotlin
@RegisterForReflection(targets = [DepotReply::class, DepotError::class])
class DepotReflection

@RegisterForProxy(targets = [DepotClient::class, AutoCloseable::class])  // keep the order
class DepotProxy
```

Files in the JAR need one line in `application.properties`: `quarkus.native.resources.includes=templates/**`.

If you still need a JSON file, put it into the folder with your group and artifact. Quarkus writes its own file one level higher, and it overwrites a file of yours there.

Quarkus 4 takes only the file `reachability-metadata.json`. Some old pages use `reflect-config.json` and `proxy-config.json`. Do not copy these.

How do you know that the list is complete? Only a test of the real binary shows it. `./mvnw verify -Dnative` builds the binary, and runs your integration tests with it. These tests start the program and send it requests. Add the option `--exact-reachability-metadata` to the build. Then a missing entry gives a clear error at the first use.

No Quarkus runs in this lab, so this part comes from the Quarkus guide and not from a run.

Next action: list the classes that your service makes from messages, and mark the ones of other teams."""

# ------------------------------------------------------------------ the record
WK = read(f"{SRC}/demo/{P}/world/DepotProgram.java")
L = {
 "id": "boot-03", "format": 2, "title": "GraalVM native image and Quarkus native", "minutes": 60,
 "goal": "You can say what a native image wins and what it costs. You can write the metadata for reflection and proxies, by hand and with Quarkus. You can also find static code that must not run in the build.",
 "before": [
  {"id": "boot-02", "idea": "The AOT cache does work before the start, and the JVM still runs the program."},
  {"id": "cls-04", "idea": "A dynamic proxy is a class that Java makes at run time for a list of interfaces."},
  {"id": "perf-01", "idea": "The JIT compiler makes machine code from what it sees while the program runs."}
 ],
 "warmup": {
  "q": "The Quarkus project measured one service on a JVM and as a native image. The first request came after 581 ms in place of 4,417 ms. What happened to the number of requests per second at full load?",
  "options": ["It went up, because all the code was machine code from the start", "It stayed the same within a few percent", "It went down by more than half", "It went up, because there was no garbage collector"],
  "answer": 2,
  "why": "It went from 13,265 to 5,411 requests per second, which is 59% less. A JVM watches the real work and makes machine code for it. The build of a native image cannot see this work. The second part has the full table and its source."
 },
 "sections": [
  {"h": "Native image builds a closed world", "body": S0, "figure": FIG0,
   "refs": [{"title": "GraalVM: Native Image Basics, the closed world", "url": BASIC, "kind": "docs"}],
   "try": {"title": "Build a small closed world", "minutes": 4, "steps": [
     "Read `DepotProgram` in the folder `world`. Which class does it name, and which one comes from `args`?",
     "Guess which of the four classes go into the first JAR.",
     "Run the demo, and compare the two JARs.",
     "Write `new YearReport();` as the first line of `TrackRequest.answer`. Run the demo again."],
    "code": demo("ClosedWorldDemo"),
    "expect": "The output of the text. After your change, `YearReport` is in both JARs, because the code now names it. `ParcelScanned` is in the JAR only with the list. The Kotlin twin gives the same result."}},
  {"h": "What a native image wins, and what it costs", "body": S1, "figure": FIG1,
   "refs": [{"title": "Quarkus guide: Building a native executable", "url": QBUILD, "kind": "docs"}, {"title": "GraalVM: Profile-Guided Optimization", "url": PGO, "kind": "docs"}]},
  {"h": "Reflection needs an entry for each class and member", "body": S2, "figure": FIG2,
   "refs": [{"title": "GraalVM: Reachability Metadata", "url": META, "kind": "docs"}, {"title": "The schema of the file, version 1.2.0", "url": SCHEMA, "kind": "docs"}],
   "try": {"title": "Call a method by two names", "minutes": 3, "steps": [
     "Run the demo with no argument. It calls `LocalDate.now()` by name.",
     "Run `" + run("DynamicLookupDemo", "'java.util.UUID randomUUID'") + "`.",
     "Read the two entries. What changed?",
     "Choose a static method with no parameters, and guess its entry before you run it."],
    "code": demo("DynamicLookupDemo"),
    "expect": "The first run prints the date of today and an entry for `java.time.LocalDate` with `now`. The second prints a random id and an entry for `java.util.UUID` with `randomUUID`. A normal JVM finds each class on the class path. A native image finds only the ones in its list."}},
  {"h": "A proxy needs its interfaces in the right order", "body": S3, "figure": FIG3,
   "refs": [{"title": "GraalVM: Reachability Metadata", "url": META, "kind": "docs"}],
   "try": {"title": "Two orders, two classes", "minutes": 3, "steps": [
     "Read the demo. It makes three proxies from two interfaces.",
     "Guess the two lines that start with `same class`.",
     "Run it, then the Kotlin twin."],
    "code": demo("ProxyOrderDemo"),
    "expect": "`$Proxy0` for the first order and `$Proxy1` for the second. The first line with `same class` ends with `false`, and the second one with `true`. The Kotlin twin prints the same."}},
  {"h": "The build is your program's first run", "body": S4, "figure": FIG4,
   "refs": [{"title": "GraalVM: Class Initialization in Native Image", "url": CINIT, "kind": "docs"}],
   "try": {"title": "Run static code in a build", "minutes": 3, "steps": [
     "Read `main`. Find the mode that runs the static code and writes the file.",
     "Guess: are the last two lines equal in the time, in the wait, or in both?",
     "Run the demo two times."],
    "code": demo("BuildTimeInitDemo"),
    "expect": "The first two lines have different times, and almost always different waits. The last two lines are equal in both. In the second run, all values are new, because the demo makes the file again. A service with such a build keeps one value until the next build."}},
  {"h": "Quarkus writes most of the metadata for you", "body": S5,
   "no_figure": "two annotations and a place for a file: code shows them best",
   "refs": [{"title": "Quarkus guide: Tips for writing native applications", "url": QTIPS, "kind": "docs"}],
   "try": {"title": "See the names that an annotation saves you", "minutes": 3, "steps": [
     "Guess the names of the three methods that read a `ParcelScanned`, in Java and in Kotlin.",
     "Run the Java demo, then the Kotlin twin.",
     "Compare the names. What is wrong if you copy the entry of one to the other?"],
    "code": demo("AccessorNamesDemo"),
    "expect": "Java prints `depot`, `parcelId` and `weightGrams`. Kotlin prints `getDepot`, `getParcelId` and `getWeightGrams`. The line for `<init>` is the same: two strings and a `long`. A copied entry names methods that do not exist. The annotation takes the names from the class, so this mistake cannot happen."}}
 ],
 "analogy": "Think of a shop in a van. A factory fills the van, and then the van drives to its place. You open the door and sell at once. Nobody opens boxes in the morning. The factory uses your catalogue: each thing on a page goes in, and nothing else does.\n\nOne day a customer comes with a piece of paper and asks for a thing by its name. It is in no catalogue, so it is not in the van. Your list for the factory must have it.\n\nHere the picture breaks. In a real shop, you can put one more thing on the shelf. A native image takes nothing after the build. For one new line of code, you build the full van again.",
 "in_your_world": "You meet this when a function in the cloud starts for each request, or when a service must run in a small container. Somebody then wants a native image. Before that, search the code for `Class.forName(`, `getMethod(`, `newProxyInstance` and `getResource`. Each one with a name from data needs an entry.\n\nSearch also for `static final` fields with a time, a random number or a value of the environment. The libraries that you use have the same questions. Look for metadata in their JAR.",
 "mistake": "The usual mistake is to test on the JVM only. All tests pass, because a JVM finds each class by name. The native binary then fails in production, on the first message of a rare type.\n\nThe fix is to run the integration tests with the binary, and to send one message of each type. Build it with `--exact-reachability-metadata`, so that a missing entry gives a clear error.",
 "compare": {
  "title": "One event class, and two sets of names",
  "java": {"title": "ParcelScanned.java", "src": "public record ParcelScanned(String parcelId, String depot, long weightGrams) { }\n\n// the entry: { \"type\": \"...ParcelScanned\", \"methods\": [\n//   { \"name\": \"<init>\", \"parameterTypes\": [\"java.lang.String\", \"java.lang.String\", \"long\"] },\n//   { \"name\": \"parcelId\", \"parameterTypes\": [] } ] }"},
  "kotlin": {"title": "ParcelScanned.kt", "src": "data class ParcelScanned(val parcelId: String, val depot: String, val weightGrams: Long)\n\n// the entry: { \"type\": \"...ParcelScanned\", \"methods\": [\n//   { \"name\": \"<init>\", \"parameterTypes\": [\"java.lang.String\", \"java.lang.String\", \"long\"] },\n//   { \"name\": \"getParcelId\", \"parameterTypes\": [] } ] }"},
  "note": "The two classes look the same in the source, and their methods have different names. A record of Java has `parcelId()`. A property of Kotlin has `getParcelId()`. The metadata has the names of the JVM, so the entry for the Kotlin class needs `getParcelId`.\n\nThe constructor is equal in both: two strings and a `long`. A `Long?` in Kotlin is `java.lang.Long`, and that is another constructor. The annotation `@RegisterForReflection` takes these names from the class, so you do not have to know them."
 },
 "worked": {
  "title": "Find the missing entry of a program",
  "steps": [
   {"say": "This is the program of the first box. It has one line that can fail in a native image. Find the call that takes its name from outside.",
    "code": textwrap.dedent(WK[WK.index("    public static void main"):WK.rindex("}")]).strip(), "lang": "java",
    "alt_lang": "kotlin", "alt_code": read(f"{SRC}/demo/{K}/worldkt/DepotProgram.kt").split("*/\n")[1].split("\n\n")[0]},
   {"say": "First, ask what the code names. `jdeps` reads the class file, and does not run it. In this package, the program names one class.",
    "code": "$ jdeps -verbose:class -filter:none startup/build/classes/java/demo/workbench/startup/l03/demo/world | grep 'DepotProgram ' | grep demo.world.Tr\n   ...world.DepotProgram      -> ...world.TrackRequest      world", "lang": "text"},
   {"say": "Second, ask what a real run loads. The log of the JVM has three classes of this package. One of them is not in the answer of `jdeps`: this is the class for your list.",
    "code": "$ java -Xlog:class+load -cp startup/build/classes/java/demo workbench.startup.l03.demo.world.DepotProgram workbench.startup.l03.demo.world.ParcelScanned | grep demo.world\n[0.019s][info][class,load] ...world.DepotProgram source: file:/.../classes/java/demo/\n[0.020s][info][class,load] ...world.TrackRequest source: file:/.../classes/java/demo/\n[0.026s][info][class,load] ...world.ParcelScanned source: file:/.../classes/java/demo/", "lang": "text"},
   {"say": "Third, ask what the code does with the class. It takes the constructor with no parameters. `println` calls `toString` in the normal way, and not by its name. So the entry has one method.",
    "code": "{ \"reflection\": [ {\n    \"type\": \"workbench.startup.l03.demo.world.ParcelScanned\",\n    \"methods\": [ { \"name\": \"<init>\", \"parameterTypes\": [] } ] } ] }", "lang": "json"},
   {"say": "Prove it with the binary, and not with the JVM. Each event type needs one test. These commands need GraalVM, so they did not run on the test Mac.",
    "code": "native-image --exact-reachability-metadata -cp depot.jar workbench.startup.l03.demo.world.DepotProgram depot\n./depot -XX:MissingRegistrationReportingMode=Exit workbench.startup.l03.demo.world.ParcelScanned", "lang": "bash"}
  ]
 },
 "lab": {
  "title": "Write the metadata for a class and a proxy",
  "minutes": 15,
  "files": ["labs/startup/src/main/resources/META-INF/native-image/workbench/startup/reachability-metadata.json", "labs/startup/src/main/java/workbench/startup/l03/MetadataWriter.java"],
  "run": "./gradlew :startup:test --tests 'workbench.startup.l03.*'",
  "steps": [
   "Run the tests from the `labs` folder. Eight of the ten fail. Two pass, because the empty file already has a correct form.",
   "Read `EventDecoder` and `DepotClients`. Write down each class, constructor, method and proxy that they find by name.",
   "Put these into `reachability-metadata.json`: one entry for `ParcelScanned`, and one for the proxy. Run `MetadataFileTest` until it passes.",
   "Write `MetadataWriter.reflection`. It makes the same entry from a `Class` object and its members.",
   "Write `MetadataWriter.proxy`, and run all ten tests."
  ],
  "hints": [
   "A method with no parameters also needs the key: `{\"name\": \"depot\", \"parameterTypes\": []}`.",
   "`Class.getName()` gives the names that the file wants: `java.lang.String` for a class, and `long` for a primitive type.",
   "`member instanceof Constructor<?>` tells you when the name is `<init>`. For the proxy, look at `Class.isInterface()` and at a set of the names."
  ],
  "done_when": "All ten tests of `MetadataFileTest` and `MetadataWriterTest` pass."
 },
 "drill": {
  "title": "Two entries from memory", "minutes": 4,
  "prompt": "Close this page. Write a file with two entries. The first is a proxy for `library.CatalogClient` and `java.io.Closeable`, in this order. The second is the constructor of `library.Loan` with a string and a `long`. It is active only after the program uses `library.LoanListener`.",
  "answer": {"lang": "json", "src": "{\n  \"reflection\": [\n    { \"type\": { \"proxy\": [\"library.CatalogClient\", \"java.io.Closeable\"] } },\n    {\n      \"condition\": { \"typeReached\": \"library.LoanListener\" },\n      \"type\": \"library.Loan\",\n      \"methods\": [ { \"name\": \"<init>\", \"parameterTypes\": [\"java.lang.String\", \"long\"] } ]\n    }\n  ]\n}"}
 },
 "recap": [
  "The build follows the code from `main` and keeps only what it reaches, so nothing can come in later.",
  "A native image starts quickly and needs little memory, but at full load it answers fewer requests than a JVM.",
  "A class that the code finds by a name from data needs an entry with the class and each member, in `reachability-metadata.json`.",
  "A proxy needs an entry with its interfaces in the right order, because another order is another class.",
  "The build can run your static code, so keep times and random numbers out of it.",
  "In Quarkus, `@RegisterForReflection` and `@RegisterForProxy` make the entries, and a test of the real binary shows that none is missing."
 ],
 "quiz": [
  {"q": "The code makes one proxy for `{A.class, B.class}` and one for `{B.class, A.class}`. How many entries does the metadata need?",
   "options": ["One, because the interfaces are the same", "Two, because each order is a class of its own", "None, because the build sees the two calls", "One, with the interfaces sorted by name"],
   "answer": 1, "from": "cls-04",
   "why": "The demo made `$Proxy0` for one order and `$Proxy1` for the other. The metadata names a proxy by its list of interfaces, so each order needs an entry."},
  {"q": "Which line needs an entry in the metadata?",
   "options": ["`new ParcelScanned(id, depot, 250)`", "`Class.forName(\"tracker.ParcelScanned\")`", "`Class.forName(message.type())`", "`events.forEach(this::print)`"],
   "answer": 2,
   "why": "The name comes from a message, so the build cannot know it. The build sees `new` and a method reference in the code. It also understands `Class.forName` when the name is written in the code."},
  {"q": "A Quarkus native service has `static final Instant STARTED = Instant.now()`. Its status page shows this value. You start three copies on three days. What do they show?",
   "options": ["Three different times", "The time of the build, three times", "An error at the start of each copy", "Nothing, because the field is `null`"],
   "answer": 1,
   "why": "Quarkus runs the static code of all classes in the build, if you do not change it. So the value is made one time and stored. Our model showed it: two starts printed the same time and the same random wait."},
  {"q": "A service handles the same load all day, and it starts one time in a week. Your team wants more requests per second. Is a native image a good choice?",
   "options": ["Yes, because machine code is faster than bytecode", "Yes, because it has no class loading at full load", "No, because the JIT makes better code from the real work", "No, because a native image cannot use more than one thread"],
   "answer": 2,
   "why": "In the Quarkus measurement, the native image answered 59% fewer requests at full load. Its gain is the start and the memory, and this service starts almost never."},
  {"q": "All tests pass on the JVM. The native binary fails on the first message of the type `ParcelLost`. What is the best first step?",
   "options": ["Give the binary more memory", "Look for an entry with the class and its members, and add a test for this type", "Build the binary again with the same settings", "Catch the error, and read the message again"],
   "answer": 1,
   "why": "A JVM finds each class on the class path, so its tests cannot show a missing entry. Only a test that runs the binary with this type can. The GraalVM documentation says not to handle the error."}
 ],
 "flashcards": [
  {"front": "What is the closed world of a native image?", "back": "All code that can run is known in the build. Nothing can load later."},
  {"front": "Which calls need metadata?", "back": "Calls where the name comes from data: reflection, proxies, files in the JAR, serialization and calls from C code."},
  {"front": "How does an entry name a constructor?", "back": "As `<init>`, with the full names of the parameter types, for example `java.lang.String` and `long`."},
  {"front": "How does an entry name a proxy?", "back": "With a list of its interfaces, in the order of the code: `{\"proxy\": [\"a.First\", \"b.Second\"]}`."},
  {"front": "Why is `static final Random R = new Random()` a problem?", "back": "The build can run this code one time. Then each start has the same random numbers. The build stops when it finds it."},
  {"front": "Quarkus: how do you register a class of another team?", "back": "`@RegisterForReflection(targets = {X.class})` on an empty class of your own."},
  {"front": "What does a native image lose?", "back": "The JIT compiler, so it has less speed at full load. Each change also needs a long build."}
 ],
 "terms": [
  {"term": "Native image", "plain": "One file with machine code, made from your JARs. It runs without a JVM."},
  {"term": "GraalVM", "plain": "A JDK with more tools. One of them is `native-image`."},
  {"term": "Mandrel", "plain": "A version of the native image tool for Quarkus."},
  {"term": "Closed world", "plain": "The rule that the build must see all code that can run."},
  {"term": "Reflection", "plain": "To find a class or a method by its name while the program runs."},
  {"term": "Reachability metadata", "plain": "Your list for the build: the classes, members, proxies and files that only data names."},
  {"term": "Image heap", "plain": "The part of the file with the objects that the build already made."}
 ],
 "explain_back": {
  "prompt": "Explain to a friend why `new ParcelScanned(...)` needs no entry, and the message reader needs one. Say what Quarkus does for you.",
  "answer": "The build starts at `main` and follows the code. It sees `new ParcelScanned(...)`, so it keeps the class and the constructor. The message reader calls `Class.forName` with a name from a message. The build cannot see a message, so it does not keep the class. An entry in the metadata tells it: keep this class, this constructor and these methods. In Quarkus, the extensions do this for the libraries. For my own classes, I put `@RegisterForReflection` on the class, or on an empty class with `targets`. Quarkus writes the file in the build."
 },
 "deeper": {
  "minutes": 8,
  "body": "These facts are from the GraalVM documentation, and not from a run on the test Mac.\n\nThe memory needs a limit (source: [Memory Management](" + MEM + ")). With the Serial collector and no limit, a native image can use a heap of up to 80% of the memory of the machine. In a container, give `-Xmx`.\n\nThe condition of an entry is exact. `typeReached` becomes true just before the static code of this class runs. The text `EventDecoder.class` in your code is not enough. A library uses conditions, so that its entries cost nothing in programs that do not use them.\n\nFiles in the JAR have their own key. An entry can have a pattern: `{ \"resources\": [ { \"glob\": \"templates/**\" } ] }`.\n\nProfile-guided optimization has three steps. Build with `--pgo-instrument`, and run this binary with real work. It writes a file with the numbers. Then build again with `--pgo`. This is the same idea as the training run of the AOT cache.\n\nHow is this different from the AOT cache? The cache helps a normal JVM. The world stays open, the JIT works, and a cache that does not fit costs only time. A native image has no JVM behind it. What is not in the file does not exist."
 },
 "sources": [
  {"title": "GraalVM: Native Image Basics", "url": BASIC},
  {"title": "GraalVM: Reachability Metadata", "url": META},
  {"title": "GraalVM: Class Initialization in Native Image", "url": CINIT},
  {"title": "Quarkus: Building a native executable, with the table of the measurement", "url": QBUILD},
  {"title": "Quarkus: Tips for writing native applications", "url": QTIPS}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/boot03_stage.py)
from boot03_stage import STAGE
L["stage"] = STAGE
save(L, 6)
