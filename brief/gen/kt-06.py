"""Lesson kt-06, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/kt-06.py

Each output and each compiler message in this lesson comes from a run or a compile of a lab demo on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in
brief/retrofit/kt-06.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure, flow

UNIT = "l06"
SRC = "labs/kotlin/src"
J, K = f"{SRC}/demo/java/workbench/kotlin/{UNIT}/demo", f"{SRC}/demo/kotlin/workbench/kotlin/{UNIT}/demo"
MACHINE = "the test Mac (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21)"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :kotlin:demo -Pmain=workbench.kotlin.{UNIT}.demo.{cls}"
def demo(name):
    """A Kotlin demo and its Java twin, read from the lab files."""
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{K}/{name}.kt"), "run": run(name + "Kt"), "file": f"{K}/{name}.kt",
            "alt": {"lang": "java", "title": f"{name}Java.java", "src": read(f"{J}/{name}Java.java"), "run": run(name + "Java"), "file": f"{J}/{name}Java.java"}}
def cut(path, first, last, skip=0):
    """The lines of a demo from the line that contains `first` to the next line that contains `last`, with no indent."""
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
S0 = """Name your annotation in the build file. Without that line, the annotation on your class does nothing.

The shop has a class `PrintQueue`. A library for measurements wants to know how long each call takes. So it makes a subclass, with an override that starts a clock and calls your method through `super`. A subclass or a wrapper of this type is a proxy. Here is such a subclass, written by hand:

""" + pair(jv("AllOpenDemoJava", "static final class LoggedPrintQueue", "return super.print") + "\n    }\n}",
           "class TimedPrintQueue : PrintQueue() {\n    override fun print(job: String): String {\n        val start = System.nanoTime()\n        try { return super.print(job) }\n        finally { println(\"  print took ${(System.nanoTime() - start) / 1_000} us\") }\n    }\n}") + """

In Kotlin, each class and each method is `final`, unless you write `open`. So with an ordinary `PrintQueue`, the two versions do not compile. On """ + MACHINE + """, the messages were:

```text
Kotlin: This type is final, so it cannot be extended.
Java:   cannot inherit from final PrintQueue
```

You can write `open` before the class and before each method. But somebody forgets one method, and the proxy does not see its calls.

A compiler plugin is a library that the Kotlin compiler loads. It changes what the compiler writes into the class file. The plugin all-open removes `final` from each class that has your annotation. Two things are necessary in the build file, the plugin and the full name of the annotation:

```kotlin solo
plugins { kotlin("plugin.allopen") }

allOpen { annotation("workbench.kotlin.OpenForProxies") }
```

Now write `@OpenForProxies` before the class. `javap` shows the class file, and `final` is gone:

```text
public class PrintQueue {
  private final int traySize;
  public int getTraySize();
  public java.lang.String print(java.lang.String);
  private int secret();
}
```

I then removed only the line `allOpen { ... }` and left the annotation on the class. The old errors came back. The annotation is only a note. The plugin reads it, and the build file tells the plugin which note to look for.

Next action: run the box below, and delete the annotation."""
L0 = ("The class PrintQueue with the same annotation in two builds. Left, no plugin reads the annotation: the class file is final, and the subclass TimedPrintQueue is a compiler error. Right, all-open reads the annotation: the class file is open, and an arrow goes from the subclass to the class, because it can extend it.")
def d0(s, x, y, on):
    s.card(x + 40, y, 240, 46, "@OpenForProxies", "peach", sub="the note in your source")
    s.line(x + 160, y + 50, x + 160, y + 73, "ln", True)
    s.card(x + 40, y + 78, 240, 46, "PrintQueue", "acc" if on else "stone", sub="open in the class file" if on else "final in the class file")
    if on:
        s.line(x + 160, y + 160, x + 160, y + 129, "ln", True)
    else:
        s.text(x + 160, y + 149, "compiler error", "lbl")
    s.card(x + 40, y + 165, 240, 46, "TimedPrintQueue", "sky", sub="extends PrintQueue")
A0, B0 = ("No plugin reads the note", lambda s, x, y: d0(s, x, y, False)), ("all-open reads the note", lambda s, x, y: d0(s, x, y, True))
FIG0 = figure("The plugin opens the class, and the annotation alone does not", "The same source in two builds.",
              compare(L0, 217, A0, B0, True), compare(L0, 217, A0, B0, False), "From `AllOpenDemo` on the test Mac, without and with the line `allOpen { ... }` in the build file.")

# ------------------------------------------------------------------ part 2
S1 = """Give the plugin the full name of the annotation, with the package. The short name is not sufficient.

`OpenRulesDemo` has four desks, and it prints what is open in each class file:

```text
FrontDesk: open class; print:open
NightDesk: open class; lock:open
PackingDesk: open class; print:open
BackDesk: final class; print:final
```

Why are three of them open?

| Class | Where is `@OpenForProxies`? | Result |
|---|---|---|
| `FrontDesk` | on the class | open |
| `NightDesk` | on its superclass | open |
| `PackingDesk` | on its annotation `@ShopService` | open |
| `BackDesk` | nowhere: it has an annotation with the same short name, from a different package | final |

The third row is the most useful one. You can put your annotation on a different annotation, and each class with that one opens too.

The plugin does not open all things in an open class:

- A `private` method stays private.
- The field of a `val` stays `final`.
- A method with the word `final` stays final.
- `copy` and `component1` of a data class stay final.

Java needs no plugin, because a Java class is open until you write `final`:

""" + pair("class NightDeskJava { public String print() { return \"night\"; } }        // open", "class NightDesk : MarkedDesk() { fun lock() = \"locked\" }      // open, because MarkedDesk has the note") + """

Do you use a framework? Then a list of names is possibly ready for you. Such a list is a preset. The plugin `kotlin-spring` is all-open with a list for Spring: for example `@Component`, `@Transactional` and `@Async`. `@Service` is not in the list. Spring puts `@Component` on `@Service`, so the third row of the table applies.

A preset can be older than your framework. I looked into the file of the plugin 2.4.21. The preset `quarkus` has only two names, and both start with `javax.enterprise.context`. A class with the same annotation from `jakarta.enterprise.context` is like `BackDesk`: it stays final. Then write the name in `allOpen { ... }`.

Next action: run the box below, and correct the desk that stays final."""

# ------------------------------------------------------------------ part 3
S2 = """Give each property of a no-arg class its value after the object exists. The constructor of the plugin gives it none.

A library that reads rows from a database makes an object in two steps. First it calls a constructor with no parameters. Then it sets each field from the row. The class `JobRow` needs an id and a number of pages, so it has no such constructor:

""" + pair("public class JobRow {\n    private String id;\n    private int pages;\n    private String status = \"NEW\";\n\n    protected JobRow() { }                          // you write it by hand\n    public JobRow(String id, int pages) { this.id = id; this.pages = pages; }\n}",
           kt("NoArgDemo", "@NoArgEntity", "var status") + "\n}") + """

In Kotlin, the plugin no-arg adds the constructor to each class with your annotation. In the build file, you write `noArg { annotation("workbench.kotlin.NoArgEntity") }`.

Who can call it? Java can, and a library can through reflection. That is code that looks for a constructor at run time. In Kotlin, `JobRow()` does not compile: `No value passed for parameter 'id'.` The new constructor is hidden from Kotlin, so nobody makes an empty row by mistake.

Now the danger. The class says `var status: String = "NEW"`. But the demo makes an empty row and prints:

```text
blank.pages = 0
blank.status is null: true
```

The type is `String`, and the value is `null`. `javap -c` shows why. The constructor has three instructions: load the object, call the constructor of `Object`, and return. No instruction sets a field. In Java, the constructor by hand does set `status` to `NEW`.

The line `blank.status.length` compiles, and it stops with a `NullPointerException`. For a library that then sets each field, all is well. For other uses, there is an option: `noArg { invokeInitializers = true }`. With it, `status` was not null in the same demo.

Does your library use JPA, the Java standard for database classes? Then take the plugin `kotlin-jpa`. It has the names `@Entity`, `@Embeddable` and `@MappedSuperclass`. From Kotlin 2.3.20, it also opens these classes with all-open. Not measured on the test Mac. Source: the release notes of Kotlin 2.3.20.

Next action: run the box below, and read `status` of an empty row."""
L2 = ("An object JobRow after two constructors. Left, your constructor: it has three arrows, to id, pages and status, and the values are job-1, 12 and NEW. Right, the constructor of the plugin: no arrow goes to a field, and the values are null, 0 and null.")
def d2(s, x, y, gen):
    s.card(x + 20, y, 280, 46, "JobRow()" if gen else 'JobRow("job-1", 12)', "peach", sub="the constructor of the plugin" if gen else "your constructor")
    if gen:
        s.text(x + 160, y + 74, "sets no field", "cap")
    for i, (n, v) in enumerate((("id", "null"), ("pages", "0"), ("status", "null")) if gen else (("id", "job-1"), ("pages", "12"), ("status", "NEW"))):
        cx = x + 20 + i * 96
        if not gen:
            s.line(cx + 44, y + 50, cx + 44, y + 87, "ln", True)
        s.card(cx, y + 92, 88, 46, v, "acc" if gen and i == 2 else "stone" if gen else "sky", sub=n)
A2, B2 = ("You make the row", lambda s, x, y: d2(s, x, y, False)), ("A library makes the row", lambda s, x, y: d2(s, x, y, True))
FIG2 = figure("The constructor of the plugin sets no field, so status is null", "The three fields of one JobRow after the constructor.",
              compare(L2, 144, A2, B2, True), compare(L2, 144, A2, B2, False), "From `NoArgDemo` and `javap -c` on the test Mac.")

# ------------------------------------------------------------------ part 4
S3 = """Write `@Serializable` before each class that you want to save as text. The plugin then writes a second class, and that one does the work.

The shop saves what happens to a job: queued, printed, cancelled. The format is JSON: names and values as text, in braces. Somebody must write the code from `Queued` to JSON and back. In Java, you can write it by hand. In Kotlin, the plugin for kotlinx.serialization writes it:

""" + pair("record Queued(String jobId, int pages) {\n    String toJson() {\n        return \"{\\\"jobId\\\":\\\"\" + jobId + \"\\\",\\\"pages\\\":\" + pages + \"}\";\n    }\n    // and a second method that reads the text\n}",
           "@Serializable\n" + kt("SerializationDemo", '@SerialName("queued")', "data class Queued") + "\n\nprintln(Json.encodeToString(Queued(\"job-2\", 1)))      // {\"jobId\":\"job-2\",\"pages\":1}") + """

After the build, the folder has a class that you did not write. Its name is `Queued$$serializer`. `javap -p` shows two methods in it: `serialize` and `deserialize`. The new function `Queued.serializer()` gives you this object.

`javap -c` shows how it reads the values: it calls `getJobId`, and then it reads the field `pages`. There is no search for fields at run time. The compiler knew them.

Java can use the same class. Java writes `Queued.Companion.serializer()`.

There are two parts, and you can forget one of them:

| What is missing | When you see it | Message |
|---|---|---|
| the plugin in the build | compile time, at `Queued.serializer()` | `Unresolved reference 'serializer'.` |
| the annotation on the class | run time, at `Json.encodeToString(ticket)` | `Serializer for class 'Ticket' is not found.` |

The second row is the bad one: the build is green. So write a small test that saves each class one time and reads it back. The lab does this.

The plugin also checks your class. A constructor parameter that is not a property gives an error. A property of the type `LocalDate` too, because the plugin has no serializer for that class.

Next action: run the box below, and find the class that you did not write."""
ST3 = [(("class Queued", "class Queued"), "@Serializable", "peach"), (("Compiler", "Compiler"), "with the plugin", "stone"),
       (("A new class", "Queued$$serializer"), ("the serializer", "a new class"), "acc"), (("JSON text", "JSON text"), "at run time", "sky")]
L3 = "A flow with four stages. The class Queued, with the annotation Serializable, goes into the compiler with the plugin. The compiler writes a new class, Queued$$serializer. At run time, this class makes the JSON text."
FIG3 = figure("The compiler writes the class that makes the JSON", "The way from your source to the text.",
              flow(L3, ST3, True), flow(L3, ST3, False), "From `SerializationDemo` and `javap` on the test Mac.")

# ------------------------------------------------------------------ part 5
S4 = """Give each event a fixed name with `@SerialName`. The text lives longer than your code.

`JobEvent` is a sealed interface, so the compiler knows all its classes. A list of events needs one more thing in the text: which class is this? The plugin writes it as `type`:

```text
static type Queued:   {"jobId":"job-2","pages":1}
static type JobEvent: {"type":"queued","jobId":"job-2","pages":1}
```

It is the same object. `type` is there only if the compiler sees the type `JobEvent`, and not `Queued`. A reader of the first line must know the class.

I removed `@SerialName("queued")` and ran again. Then `type` was `workbench.kotlin.l06.demo.Queued`, the full name of the class. Move the class to a different package, and the old files do not fit your program.

`paper` is not in the text. It has its default value `A4`, and `Json` does not write defaults. `encodeDefaults = true` changes this.

Now the shop changes the event `printed`. Version 2 has a new property, `tray`. The label printer still has version 1:

""" + pair("// Java: the same reader, with the serializer of the Kotlin class\n" + jv("OldReaderDemoJava", "EventV1 event =", "EventV1 event =").replace("        ", ""),
           kt("OldReaderDemo", "val tolerant", "val tolerant") + "\nval event = tolerant.decodeFromString<EventV1>(newText)") + """

| Reader | Text | Result |
|---|---|---|
| old, with the plain `Json` | new | error: `Encountered an unknown key 'tray'` |
| old, with `ignoreUnknownKeys = true` | new | `PrintedV1(jobId=job-7, pages=12)` |
| new, with `tray: String? = null` | old | `tray` is `null` |
| new, with no default for `tray` | old | error: `Field 'tray' is required` |

So two habits keep old and new programs together. Let the reader ignore unknown keys. Give each new property a default value.

One thing stays an error: an unknown `type`. That is good, because the reader does not know what it is.

Make one `Json` object, and use it in all places. The documentation says that it is safe for many threads, and that it keeps data about your classes. In the test, the compiler gave a warning for a `Json { }` in a call.

Next action: run the box below, and take the default away."""
L4 = ("The text of one queued event in four parts. type with the value queued comes from SerialName. jobId and pages come from the properties. The fourth part, paper, is not in the text, because it has its default value.")
def sig(wide):
    rows = [('"type": "queued"', "from @SerialName", "acc"), ('"jobId": "job-2"', "from a property", "sky"), ('"pages": 1', "from a property", "sky"), ("paper", "not in the text", "stone")]
    if wide:
        s = Svg(700, 136, L4)
        for i, (t, src, hue) in enumerate(rows):
            x = 14 + i * 171
            s.card(x, 12, 159, 46, t, hue)
            s.line(x + 79.5, 62, x + 79.5, 96, "ln-b")
            s.text(x + 79.5, 114, src if i < 3 else "a default value", "cap")
            if i == 3:
                s.text(x + 79.5, 131, "not in the text", "cap")
        return s.svg()
    s = Svg(340, 4 * 56 + 2, L4)
    for i, (t, src, hue) in enumerate(rows):
        y = 6 + i * 56
        s.card(8, y, 160, 44, t, hue)
        s.line(172, y + 22, 204, y + 22, "ln-b")
        s.text(210, y + 26, src, "cap", "start")
    return s.svg()
FIG4 = figure("The name of the event comes from the annotation, and a default is not written", "The JSON text of one queued job, and where each part comes from.",
              sig(True), sig(False), "From `SerializationDemo` on the test Mac, with the static type `JobEvent`.")

# ------------------------------------------------------------------ part 6
S5 = """Use a compiler plugin to change a class that you have. Use KSP to get a new source file.

Many libraries write code for you, for example a class that copies the fields of one object into a different one. They do not change your class. They read its annotations during the build, and write a new source file. The compiler then compiles this file with your files. A program that does this is an annotation processor.

There are two tools for this in Kotlin:

""" + "```kotlin solo\n// in the build file, one of these two lines\nkapt(\"com.google.dagger:dagger-compiler:2.48\")\nksp(\"com.google.dagger:dagger-compiler:2.48\")\n```" + """

kapt runs processors that were made for Java. Such a processor cannot read Kotlin. So kapt first writes a Java file with the outline of each Kotlin class. Such a file is a stub. Then the processor reads the stubs.

KSP, Kotlin Symbol Processing, has no stubs. A processor for KSP reads the Kotlin declarations themselves.

| Tool | Reads | Writes | Limit |
|---|---|---|---|
| Compiler plugin | your code, in the compiler | into the class files | changes with the compiler |
| KSP | Kotlin declarations | new source files | sees no body of a function, changes no file |
| kapt | Java stubs | new source files | the stubs cost build time |

Which one do you take? If the library has a processor for KSP, take KSP. If it has only one for Java, take kapt. The two can work in one project, so you can change one library at a time.

Not measured on the test Mac: the lab module of this lesson has no processor. Source for this part: the Kotlin documentation of kapt, KSP, and the change from kapt to KSP. The page of the KSP project says "up to 2x faster" than kapt. Measure it in your own build. The track on KSP has labs where you write a processor.

One limit is the same for all these tools: your source does not show what they did. For a surprise, look at the class with `javap -p`. Then look in the build file for the tool that wrote it.

Next action: do the lab. There you need the three plugins."""

# ------------------------------------------------------------------ the record
DOC = "https://kotlinlang.org/docs/"
L = {
 "id": "kt-06", "format": 2,
 "title": "Compiler plugins: all-open, no-arg and kotlinx.serialization",
 "minutes": 65,
 "goal": "By the end, you can say what each of the three plugins writes into a class file. You can open a class for a proxy, and explain a `null` in a `String`. You can save events in JSON that older programs can read.",
 "before": [{"id": "pat-05", "idea": "A proxy stands before an object, does its own work, and passes the call on."},
            {"id": "dop-02", "idea": "A sealed type has a fixed list of subtypes, and the compiler knows them all."}],
 "warmup": {
  "q": "You put the annotation `@OpenForProxies` on a Kotlin class. The build file has no compiler plugins. What does `javap` show for the class?",
  "options": ["`public class`, because the annotation opens it", "`public final class`, because nobody reads the annotation", "Nothing, because the class does not compile", "`public abstract class`"],
  "answer": 1,
  "why": "A Kotlin class is final until you write `open`. An annotation is only a note on the class. Something must read it. In part 1, all-open does this, and only for the names in the build file."
 },
 "sections": [
  {"h": "An annotation is only a note", "body": S0, "figure": FIG0,
   "refs": [{"title": "All-open compiler plugin", "url": DOC + "all-open-plugin.html", "kind": "docs"}],
   "try": {"title": "Open a class, and close it again", "minutes": 4,
    "steps": ["Run the command of the box. Then run the Java twin, which extends the same Kotlin class.",
              "Run this command in `labs`: `javap -p -cp kotlin/build/classes/kotlin/demo workbench.kotlin.l06.demo.PrintQueue`. Which member is still `final`?",
              "Delete `@OpenForProxies` before `PrintQueue`, and run. How many errors do you expect? Undo the change."],
    "code": demo("AllOpenDemo"),
    "expect": "`PrintQueue` is an open class, and `PlainHelper` is a final one. In `javap`, only the field `traySize` is final. Step 3 gives two errors: one for the class, and one for `print`. The time that the demo prints is for one first call, so do not use it."}},
  {"h": "Which classes the plugin opens", "body": S1,
   "no_figure": "The part gives four cases with the same two properties, and a list of exceptions. That is a table, and the table is in the text.",
   "refs": [{"title": "Kotlin-spring plugin", "url": DOC + "kotlin-spring-plugin.html", "kind": "docs"}],
   "try": {"title": "Correct the desk that stays final", "minutes": 4,
    "steps": ["Before you run the box, say which of the four desks is final. Then run the command, and the Java twin.",
              "Change `@OtherLibrary.OpenForProxies` to `@OpenForProxies`, and run. Undo the change.",
              "Delete `@OpenForProxies` before `annotation class ShopService`, and run. Which desk changes? Undo the change."],
    "code": demo("OpenRulesDemo"),
    "expect": "`BackDesk` is final, and it opens in step 2. In step 3, `PackingDesk` is final. In the Java twin, the annotation is on a class with `final`, and the class stays final: the plugin works only in the Kotlin compiler."}},
  {"h": "An empty object for a library", "body": S2, "figure": FIG2,
   "refs": [{"title": "No-arg compiler plugin", "url": DOC + "no-arg-plugin.html", "kind": "docs"}],
   "try": {"title": "Make a row as a database library does", "minutes": 4,
    "steps": ["Run the command of the box. Then run the Java twin, which calls `new JobRow()`.",
              "Remove the comment marks from the last line of `main`, and run. Undo the change.",
              "Add `println(blank.status.length)` at the end of `main`. Does it compile? Run, and undo the change."],
    "code": demo("NoArgDemo"),
    "expect": "The empty row has 0 pages, and `status` is `null`. Step 2 gives two errors, for `id` and for `pages`. Step 3 compiles, and stops with `Cannot invoke \"String.length()\"`, because `getStatus()` gives `null`."}},
  {"h": "A serializer that you did not write", "body": S3, "figure": FIG3,
   "refs": [{"title": "Serialization (Kotlin documentation)", "url": DOC + "serialization.html", "kind": "docs"}],
   "try": {"title": "Find the new class", "minutes": 4,
    "steps": ["Run the command of the box, and then the Java twin. The last line has the name of the new class.",
              "Run this command in `labs`: `javap -p -cp kotlin/build/classes/kotlin/demo 'workbench.kotlin.l06.demo.Queued$$serializer'`. Find `serialize`.",
              "Remove `@SerialName(\"queued\")` from `Queued`, and run. What is the `type` now? Undo the change."],
    "code": demo("SerializationDemo"),
    "expect": "The first line has two events, each with a `type`. The name of the new class is `Queued$$serializer`. With no `@SerialName`, the `type` is `workbench.kotlin.l06.demo.Queued`."}},
  {"h": "The text lives longer than the code", "body": S4, "figure": FIG4,
   "refs": [{"title": "Configure the Json instance", "url": DOC + "serialization-json-configuration.html", "kind": "docs"}],
   "try": {"title": "Read new text with an old program", "minutes": 4,
    "steps": ["Run the command of the box, and then the Java twin.",
              "In `PrintedV2`, delete ` = null`, and run. Which reader fails now? Undo the change.",
              "Change the second `@SerialName(\"printed\")` to `@SerialName(\"printed2\")`, and run. Undo the change."],
    "code": demo("OldReaderDemo"),
    "expect": "The plain reader stops at the key `tray`, and the tolerant one gives an event. In step 2, the new reader fails on the old text: `Field 'tray' is required`. In step 3, the two old readers fail: the name `printed2` is unknown."}},
  {"h": "Tools that write new source files", "body": S5,
   "no_figure": "The part gives three tools with the same three properties: what they read, what they write and their limit. That is a table.",
   "refs": [{"title": "From kapt to KSP", "url": DOC + "ksp-kapt-migration.html", "kind": "docs"},
            {"title": "The KSP project", "url": "https://github.com/google/ksp", "kind": "read"}]}
 ],
 "analogy": "Picture the line in a print shop, from the file to the finished paper. Each job has a ticket, and there are notes on the ticket. Machines stand along the line.\n\nOne machine looks for the note \"cover later\". It leaves the job open, so that somebody can put a cover on it. The next machine looks for \"add a form\", and puts an empty form at the back. No field of the form has a value. The third machine looks for \"add a list\". It writes a list of what is in the job, so that a different shop can read it.\n\nA note with no machine does nothing. A note in the wrong words does nothing too.\n\nThe picture breaks in one place. In the shop, you can look at the finished job. In your source, you see only the note. `javap` shows the finished job.",
 "in_your_world": "Look at one build file of your work. Which lines start with `kotlin(\"plugin.`? For each one, find one class that it changes, and look at that class with `javap -p`.\n\nDoes your app save JSON in files or send it to other programs? Then look for a class with no fixed name for its `type`, and for a reader that stops at an unknown key.",
 "mistake": "The usual mistake is to trust the type `String` in a class of the no-arg plugin. The code says `var status: String = \"NEW\"`, so nobody checks for `null`. A library makes the object, and the row has no value for `status`. The failure comes later, in a different file.\n\nIf a field is possibly empty after the library, write `String?`. Then the compiler makes you check it.",
 "compare": {
  "title": "A class for a proxy and a class for a database: in Java and in Kotlin",
  "java": {"title": "Beans.java", "src": "class SheetPlanner {                                // open, as each Java class\n    public int sheetsFor(int pages) { return (pages + 1) / 2; }\n}\n\nclass JobRecord {\n    private String id;\n    private int pages;\n    private String status = \"NEW\";\n\n    protected JobRecord() { }                       // by hand, and status is NEW\n    public JobRecord(String id, int pages) { this.id = id; this.pages = pages; }\n}"},
  "kotlin": {"title": "Beans.kt", "src": "@OpenForProxies                                     // all-open removes final\nclass SheetPlanner {\n    fun sheetsFor(pages: Int): Int = (pages + 1) / 2\n}\n\n@NoArgEntity                                        // no-arg adds JobRecord()\n@OpenForProxies\nclass JobRecord(val id: String, var pages: Int) {\n    var status: String = \"NEW\"                      // null after JobRecord()\n}"},
  "note": "In Java, a class is open, and you write the empty constructor. In Kotlin, a class is final, and the plugins write what the library needs.\n\nThe class files are almost the same. One thing is different: after the empty constructor, `status` is `NEW` in Java and `null` in Kotlin. The option `invokeInitializers` removes this difference."
 },
 "worked": {
  "title": "Add a property to an event, and do not stop the old reader",
  "steps": [
   {"say": "This is version 1 of the event. The app writes it to a file, and the label printer reads it. Java uses the same class, through its serializer.",
    "code": kt("OldReaderDemo", '@SerialName("printed")', "data class PrintedV1"), "lang": "kotlin",
    "alt_code": "var serializer = PrintedV1.Companion.serializer();", "alt_lang": "java"},
   {"say": "The app gets a new property, `tray`. What does the old label printer do with the new text? With the plain `Json`, it stops: `Encountered an unknown key 'tray'`.",
    "code": "Json.decodeFromString<EventV1>(newText)      // SerializationException", "lang": "kotlin",
    "alt_code": "Json.Default.decodeFromString(EventV1.Companion.serializer(), newText);   // SerializationException", "alt_lang": "java"},
   {"say": "So correct the reader first. One shared `Json` object ignores the keys that it does not know. Send this version to all label printers.",
    "code": kt("OldReaderDemo", "val tolerant", "val tolerant") + "\ntolerant.decodeFromString<EventV1>(newText)  // PrintedV1(jobId=job-7, pages=12)", "lang": "kotlin",
    "alt_code": "OldReaderDemoKt.getTolerant().decodeFromString(EventV1.Companion.serializer(), newText);", "alt_lang": "java"},
   {"say": "Then change the writer. The name stays `printed`, and the new property has a default value. So the new app can also read the old files.",
    "code": kt("OldReaderDemo", '@SerialName("printed")', "data class PrintedV2", 1), "lang": "kotlin",
    "alt_code": "new PrintedV2(\"job-7\", 12, \"2\");            // Java passes all the values", "alt_lang": "java"}
  ]
 },
 "lab": {
  "title": "Events in JSON, and two classes for a framework",
  "minutes": 15,
  "files": ["labs/kotlin/src/main/kotlin/workbench/kotlin/l06/JobEvents.kt", "labs/kotlin/src/main/kotlin/workbench/kotlin/l06/Beans.kt"],
  "run": "./gradlew :kotlin:test --tests 'workbench.kotlin.l06.*'",
  "steps": [
   "Run the tests from the `labs` folder. All seven fail. Then do TODO 1 and TODO 2 in `JobEvents.kt`: the annotations and one `Json` object.",
   "Write `encodeEvents` (TODO 3), and run. Two tests pass.",
   "Write `decodeEvents` (TODO 4), and run. Five tests pass.",
   "In `Beans.kt`, put the annotation on `SheetPlanner` (TODO 5), and run. Six tests pass.",
   "Put the two annotations on `JobRecord` (TODO 6), and run. All seven pass."
  ],
  "hints": [
   "`@Serializable` goes on the interface and on the three classes. `@SerialName` goes only on the classes.",
   "The object is `Json { ignoreUnknownKeys = true; explicitNulls = false }`. The second option leaves out each property that is `null`.",
   "The two annotations are in the package `workbench.kotlin`. Import `OpenForProxies` and `NoArgEntity`. The build file already has their names."
  ],
  "done_when": "All seven tests in `PluginsTest` and `EventsFromJavaTest` pass. One of them calls the empty constructor of `JobRecord`, and expects `null` in `status`."
 },
 "drill": {
  "title": "Parcel events, from memory",
  "minutes": 5,
  "prompt": "Close this page. Write a sealed `ParcelEvent` with two classes: `ParcelWeighed(parcelId, grams)` and `ParcelSent(parcelId, courier)`. The names in JSON are `parcel_weighed` and `parcel_sent`. Add a `Json` object that ignores new keys. Then write the same JSON in Java by hand. What must you change in each version for a third event?",
  "answer": {"lang": "kotlin", "src": "@Serializable\nsealed interface ParcelEvent { val parcelId: String }\n\n@Serializable @SerialName(\"parcel_weighed\")\ndata class ParcelWeighed(override val parcelId: String, val grams: Long) : ParcelEvent\n\n@Serializable @SerialName(\"parcel_sent\")\ndata class ParcelSent(override val parcelId: String, val courier: String) : ParcelEvent\n\n// a third event is one more class: the plugin finds it\nval parcelJson = Json { ignoreUnknownKeys = true }",
             "alt": {"lang": "java", "src": "sealed interface ParcelEvent permits ParcelWeighed, ParcelSent { String parcelId(); }\nrecord ParcelWeighed(String parcelId, long grams) implements ParcelEvent { }\nrecord ParcelSent(String parcelId, String courier) implements ParcelEvent { }\n\n// a third event is one more record, and one more case here: the compiler asks for it\nstatic String toJson(ParcelEvent event) {\n    return switch (event) {\n        case ParcelWeighed(String id, long grams) ->\n            \"{\\\"type\\\":\\\"parcel_weighed\\\",\\\"parcelId\\\":\\\"\" + id + \"\\\",\\\"grams\\\":\" + grams + \"}\";\n        case ParcelSent(String id, String courier) ->\n            \"{\\\"type\\\":\\\"parcel_sent\\\",\\\"parcelId\\\":\\\"\" + id + \"\\\",\\\"courier\\\":\\\"\" + courier + \"\\\"}\";\n    };\n}"}}
 },
 "recap": [
  "An annotation does nothing. A compiler plugin reads it and changes the class file, if the build file has its full name.",
  "all-open removes `final` from the class and its methods. The annotation can be on the class, on a superclass, or on a different annotation.",
  "no-arg adds an empty constructor for Java and for libraries. It sets no field, so a `String` can be `null`.",
  "The serialization plugin writes the class `Queued$$serializer` at compile time. A missing annotation shows only at run time.",
  "Fix the `type` with `@SerialName`, ignore unknown keys in the reader, and give each new property a default value.",
  "KSP and kapt write new source files. A plugin changes the class file. `javap -p` shows the result."
 ],
 "quiz": [
  {"q": "The build file has `allOpen { annotation(\"com.shop.Proxied\") }`. Your class has `@com.shop.legacy.Proxied`. What do you see in `javap`?",
   "options": ["`public class`, with open methods", "`public class`, with final methods", "The build stops: the annotation is unknown to the plugin", "`public final class`"],
   "answer": 3,
   "why": "The plugin looks for the full name, with the package. This annotation has only the same short name, as `BackDesk` in part 2. The plugin gives no message. An old preset has the same effect."},
  {"q": "A class of the no-arg plugin has `var tags: MutableList<String> = mutableListOf()`. A library calls the empty constructor. What is in `tags`, before the library sets a field?",
   "options": ["An empty list", "`null`", "It is not possible: the class does not compile", "The list of the last object"],
   "answer": 1,
   "why": "The constructor of the plugin calls only the constructor of `Object`. It does not run `= mutableListOf()`. With `invokeInitializers = true`, it does."},
  {"q": "`val q = Queued(\"job-2\", 1)`. `Queued` has `@SerialName(\"queued\")`, and it is a `JobEvent`. Which call writes `\"type\":\"queued\"`?",
   "options": ["`Json.encodeToString<JobEvent>(q)`", "`Json.encodeToString(q)`", "The two calls", "None: `type` needs `encodeDefaults = true`"],
   "answer": 0,
   "why": "`type` is in the text only if the static type is the sealed type. For `encodeToString(q)`, the compiler sees `Queued`, and the reader must know the class."},
  {"q": "Version 2 of the app writes a new event class, with the type `recycled`. An old reader has `ignoreUnknownKeys = true`. What occurs at this event?",
   "options": ["The reader skips the event", "The reader gives an event with empty values", "The reader stops with a `SerializationException`", "The reader gives `null`"],
   "answer": 2,
   "why": "The option is for keys, and not for types. In the demo, the message was `Serializer for subclass 'recycled' is not found`. So update the readers before you write a new type of event."},
  {"q": "A proxy has the real `PrintQueue` in a field and passes each call on. `PrintQueue` is open now. Its method `printAll` calls `this.print(job)` three times. How many calls of `print` does the proxy see?",
   "options": ["3, because `print` is open", "0", "1", "3, but only in Kotlin"],
   "answer": 1,
   "why": "`this` is the real object, so these calls go around the proxy. all-open makes a subclass possible. It does not change the way of a call. A proxy that is a subclass, as `TimedPrintQueue`, does see them.",
   "from": "pat-05"}
 ],
 "flashcards": [
  {"front": "What does an annotation on a class do with no plugin?", "back": "Nothing. It is a note, and a plugin must read it."},
  {"front": "Where can the annotation for all-open be?", "back": "On the class, on a superclass, or on a different annotation of the class. The plugin looks for the full name."},
  {"front": "What stays final or private in a class of all-open?", "back": "The field of a `val`, a method with `final`, `copy` and `component1` of a data class. Private methods stay private."},
  {"front": "Who can call the constructor of the no-arg plugin?", "back": "Java, and a library through reflection. Kotlin code cannot."},
  {"front": "What is in `var status: String = \"NEW\"` after the no-arg constructor?", "back": "`null`, unless `invokeInitializers` is `true`."},
  {"front": "When is `type` in the JSON of kotlinx.serialization?", "back": "If the static type is the sealed type. The value is the name from `@SerialName`, or else the full class name."},
  {"front": "Which two habits let old and new programs read the same JSON?", "back": "`ignoreUnknownKeys = true` in the reader, and a default value for each new property."}
 ],
 "terms": [
  {"term": "Compiler plugin", "plain": "A library that the Kotlin compiler loads. It changes what the compiler writes into the class files."},
  {"term": "all-open", "plain": "The plugin that removes `final` from each class with a given annotation."},
  {"term": "no-arg", "plain": "The plugin that adds a constructor with no parameters, for Java and for libraries."},
  {"term": "Preset", "plain": "A ready list of annotation names for one framework, for example for Spring."},
  {"term": "Serializer", "plain": "An object that changes one class to text, and text to an object."},
  {"term": "Stub", "plain": "A Java file with only the outline of a Kotlin class. kapt writes it for Java processors."},
  {"term": "KSP", "plain": "Kotlin Symbol Processing: a tool for programs that read Kotlin declarations and write new source files."}
 ],
 "explain_back": {
  "prompt": "A colleague says: \"My class has the annotation of the framework, but the framework cannot make its proxy.\" `javap` shows `public final class`. Say in your own words what is wrong, and how you correct it.",
  "answer": "A Kotlin class is final until something opens it. The framework wants to make a subclass, and that is not possible for a final class. The annotation alone changes nothing. The plugin all-open must be in the build, and it must know the full name of this annotation. Possibly the plugin is missing, or its preset has the name of an older package. I write the full name in allOpen, build again, and look at the class with javap. The word final is gone from the class and from its methods."
 },
 "deeper": {
  "minutes": 4,
  "body": "Three more options of `Json` help with text from other programs. The first one changes the word `type`:\n\n```java\n// in Java, you write the key yourself\nString text = \"{\\\"kind\\\":\\\"b\\\",\\\"type\\\":\\\"flyer\\\"}\";\n```\n\n```kotlin\n@Serializable @SerialName(\"b\") data class Order(val type: String) : Message\n\nval kindJson = Json { classDiscriminator = \"kind\" }\nkindJson.encodeToString<Message>(Order(\"flyer\"))      // {\"kind\":\"b\",\"type\":\"flyer\"}\n```\n\nYou need this if your class has a property with the name `type`. With the plain `Json`, this event stopped with an error: the property has the same name as the key.\n\nThe second one is `coerceInputValues = true`. A text had `\"paper\":\"A5\"`, and the enum has only `A4` and `A3`. With the option, the result was the default value `A4`. Without it, the reader stopped: `Paper does not contain element with name 'A5'`.\n\nThe third one is `explicitNulls = false`. It leaves out each `null`. Be careful with a default that is not null. I saved `C(null)`, with `val a: String? = \"x\"`. The text was `{}`, and the object that came back was `C(a=x)`.\n\nThe no-arg plugin also checks the superclass. If the superclass has no constructor with no parameters, the build stops: `Zero-argument constructor was not found in the superclass.`"
 },
 "sources": [
  {"title": "All-open compiler plugin (Kotlin documentation)", "url": DOC + "all-open-plugin.html"},
  {"title": "Kotlin-spring plugin (Kotlin documentation)", "url": DOC + "kotlin-spring-plugin.html"},
  {"title": "What's new in Kotlin 2.3.20: kotlin-jpa also applies all-open", "url": DOC + "whatsnew2320.html"},
  {"title": "Configure the Json instance (Kotlin documentation)", "url": DOC + "serialization-json-configuration.html"},
  {"title": "From kapt to KSP (Kotlin documentation)", "url": DOC + "ksp-kapt-migration.html"}
 ]
}

# the stage: the lesson in steps, at the top of the page (brief/gen/kt06_stage.py)
from kt06_stage import STAGE
L["stage"] = STAGE
save(L, 5)
