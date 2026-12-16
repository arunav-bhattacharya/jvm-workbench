"""Lesson ksp-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/ksp-02.py

Each output and each message in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5, Kotlin 2.4.21, KSP 2.3.14, Gradle 9.8.2 with --offline). The runs are listed in brief/retrofit/ksp-02.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, flow, sequence

UNIT = "l02"
SRC, APP = "labs/ksp/src", f"labs/ksp/app/src/{UNIT}"
J, K = f"{SRC}/demo/java/workbench/ksp/{UNIT}/demo", f"{SRC}/demo/kotlin/workbench/ksp/{UNIT}/demo"
SOL = f"{SRC}/solution/kotlin/workbench/ksp/{UNIT}"
MACHINE = "the test Mac (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, KSP 2.3.14)"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :ksp:demo -Pmain=workbench.ksp.{UNIT}.demo.{cls}"
def demo(name):
    """A Kotlin demo and its Java twin, read from the lab files."""
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{K}/{name}.kt"), "run": run(name + "Kt"), "file": f"{K}/{name}.kt",
            "alt": {"lang": "java", "title": f"{name}Java.java", "src": read(f"{J}/{name}Java.java"), "run": run(name + "Java"), "file": f"{J}/{name}Java.java"}}
def app(kotlin, java):
    """A program of the real build (labs/ksp/app) and its Java twin."""
    k, j = f"{APP}/kotlin/workbench/ksp/app/{UNIT}/{kotlin}.kt", f"{APP}/java/workbench/ksp/app/{UNIT}/{java}.java"
    r = lambda c: f"./gradlew :ksp:app:demo -Pmain=workbench.ksp.app.{UNIT}.{c}"
    return {"lang": "kotlin", "title": f"{kotlin}.kt", "src": read(k), "run": r(kotlin + "Kt"), "file": k,
            "alt": {"lang": "java", "title": f"{java}.java", "src": read(j), "run": r(java), "file": j}}
def cut(path, first, last, skip=0):
    """The lines of a file from the line that contains `first` to the next line that contains `last`, with no indent."""
    rows = read(path).splitlines()
    a = [i for i, r in enumerate(rows) if first in r][skip]
    b = next(i for i, r in enumerate(rows) if i >= a and last in r)
    return textwrap.dedent("\n".join(rows[a:b + 1]))
def jv(name, first, last, skip=0): return cut(f"{J}/{name}.java", first, last, skip)
def kt(name, first, last, skip=0): return cut(f"{K}/{name}.kt", first, last, skip)
def sol(name, first, last, skip=0): return cut(f"{SOL}/{name}.kt", first, last, skip)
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
KFEAT = "    override val apiFeatures = buildApiFeatures { enableBackingFields = true; enableContextParameters = true }\n"
S0 = """Write three things to get a processor: a provider, a processor and one line of text. With one of them missing, nothing runs.

- The processor does the work. KSP calls its function `process` during the build.
- The provider makes the processor, and gives it its tools.
- The services file is a text file in the jar of the processor. It has the full name of the provider.

This is the smallest one. It only says which pass it is in:

""" + pair("""@SupportedAnnotationTypes("workbench.ksp.annotations.Inventory")
class RoundLogger extends AbstractProcessor {           // javac has no provider
    private int round = 0;

    @Override
    public boolean process(Set<? extends TypeElement> annotations, RoundEnvironment env) {
        processingEnv.getMessager().printMessage(Diagnostic.Kind.WARNING, "round " + ++round);
        return false;                                   // other processors can also read this annotation
    }
}""", """class RoundLoggerProvider : SymbolProcessorProvider {
    override fun create(environment: SymbolProcessorEnvironment): SymbolProcessor =
        RoundLogger(environment.logger)
}

class RoundLogger(private val logger: KSPLogger) : SymbolProcessor {
""" + KFEAT + """    private var round = 0

    override fun process(resolver: Resolver): List<KSAnnotated> {
        logger.warn("round ${++round}")
        return emptyList()                              // no symbol waits for a later round
    }
}""") + """

KSP calls `create` one time in each build. The environment has the tools: `codeGenerator` writes files, and `logger` prints messages. The `Resolver` in `process` answers questions about your code.

The line `apiFeatures` says that the processor accepts new behavior of KSP. Without it, KSP 2.3.14 prints three notes in each run.

The services file has one line:

```text
workbench.ksp.l02.InventoryProcessorProvider
```

In an ordinary project, its path is long. The folder is `src/main/resources/META-INF/services/`, and the name of the file is `com.google.devtools.ksp.processing.SymbolProcessorProvider`. In this lab, each lesson has a short path, and the build copies the file to the right place.

I made two mistakes in this file, and each one stopped the KSP task:

| Mistake | Message |
|---|---|
| The file is empty | `No providers found in processor classpath.` |
| One letter is missing in the name | `Provider workbench.ksp.l02.InventoryProcessorProvidr not found` |

Java has a services file too, with the name `javax.annotation.processing.Processor`.

Next action: run the box below, and make the two mistakes."""
ST0 = [(("Services file", "Services file"), "one line", "lilac"), (("Provider", "Provider"), ("create()", "KSP calls create() one time"), "sky"),
       (("Processor", "Processor"), ("has the tools", "has the logger and the code generator"), "sky"), (("process()", "process()"), ("does the work", "KSP calls it in each round"), "acc")]
L0 = "A flow with four stages. KSP reads the services file with one line. The line names the provider. KSP calls create one time, and gets the processor. Then KSP calls process."
FIG0 = figure("One line of text leads KSP to your processor", "The way from the jar file to your code.", flow(L0, ST0, True), flow(L0, ST0, False),
              "Each stage needs the one before it. With an empty services file, KSP stops at the first one.")

# ------------------------------------------------------------------ part 2
S1 = """Give KSP the full name of the annotation, with the package. A short name finds nothing, and KSP gives no warning.

A symbol is a thing with a name in your code, for example a class or a property. `getSymbolsWithAnnotation` gives you each symbol that has the annotation:

""" + pair("""TypeElement annotation = processingEnv.getElementUtils().getTypeElement("workbench.ksp.annotations.Inventory");
for (Element element : roundEnv.getElementsAnnotatedWith(annotation)) {
    messager.printMessage(Diagnostic.Kind.WARNING, "found " + element.getSimpleName(), element);
}""", """for (symbol in resolver.getSymbolsWithAnnotation("workbench.ksp.annotations.Inventory")) {
    if (symbol is KSClassDeclaration) logger.warn("found ${symbol.simpleName.asString()}", symbol)
}""") + """

A class comes as a `KSClassDeclaration`. The second argument of `logger.warn` is the symbol. With it, KSP prints the file and the line.

`RungsDemo` asks two times on one file. The file has two classes with the note, and `Wardrobe` with no note. On """ + MACHINE + """, the output was:

```text
w: [ksp] [rung 2] asked for "workbench.ksp.annotations.Inventory", found 2
w: [ksp] .../MoveMate.kt:6: [rung 2] found Lamp
w: [ksp] .../MoveMate.kt:9: [rung 2] found Plant
w: [ksp] [rung 2] asked for "Inventory", found 0
```

The answer 0 is correct: no annotation has the full name `Inventory`. But it is not what you want. The processor writes no file, and the build continues. The first error comes later, in code that calls a card: `Unresolved reference`. Then you look in the wrong place.

Java is better here. `getTypeElement("Inventory")` gives `null`, so you see the mistake at once.

Can the compiler check the name for you? Yes, if the processor can see the annotation class. Then write `Inventory::class.qualifiedName!!` in place of the text. The lab uses the text, so that you see the name.

Next action: run the box below, and compare the two counts."""
L1 = ("The same question to KSP with two names. Left, the full name workbench.ksp.annotations.Inventory: an arrow goes to the class Lamp, and one to the class Plant. Right, the short name Inventory: no arrow goes to a class, and the count is 0.")
def d1(s, x, y, full):
    s.card(x + 20, y, 280, 46, "...annotations.Inventory" if full else "Inventory", "sky" if full else "acc", sub="the full name" if full else "the short name")
    for i, n in enumerate(("Lamp", "Plant")):
        cx = x + 20 + i * 150
        if full:
            s.line(cx + 65, y + 50, cx + 65, y + 87, "ln", True)
        s.card(cx, y + 92, 130, 46, n, "lilac", sub="has @Inventory")
    if not full:
        s.text(x + 160, y + 74, "found 0, and no warning", "cap")
A1, B1 = ("The question finds 2", lambda s, x, y: d1(s, x, y, True)), ("The question finds 0", lambda s, x, y: d1(s, x, y, False))
FIG1 = figure("The short name reaches no class", "One file, and two questions to the resolver.", compare(L1, 144, A1, B1, True), compare(L1, 144, A1, B1, False),
              "From `RungsDemo` on the test Mac.")

# ------------------------------------------------------------------ part 3 (the video belongs here: index 2)
S2 = """Create each new file with `createNewFile`, and say which source file it comes from. Then write the text into it.

""" + pair(textwrap.dedent("""    try (Writer out = processingEnv.getFiler()
            .createSourceFile(pkg + "." + name + "InventoryCard", type).openWriter()) {
        out.write(source);
    }"""), sol("InventoryProcessor", "fun writeCard", ").use {") + "\n}") + """

`createNewFile` gives you a stream. `use` closes it at the end. Java does the same with the `Filer`: its last argument is the class that the file comes from.

What is `Dependencies`? It says that this card comes from one file, the file of `Lamp`. In a later build, KSP can then write only the cards of the files that changed. The lesson on incremental builds shows what goes wrong with a false value.

The text of the card is a template:

""" + "```kotlin solo\n" + sol("InventoryProcessor", "val pairs =", '"$name: $pairs"') + '\n    |""".trimMargin()' + "\n```" + """

Look at `"$it=\\$$it"`. The card is Kotlin, and it has its own `$name`. But the processor is Kotlin too, and it replaces each `$name` at once. The backslash protects the second dollar sign. For `name`, the result is `name=$name`.

You will see more problems of this type, for example with imports. The lesson on KotlinPoet replaces the template with a library.

Before the text, the processor needs the names. They come from the constructor:

""" + "```kotlin solo\n" + sol("InventoryProcessor", "cls.primaryConstructor?.parameters", ".map {") + "\n```" + """

The filter is important. A parameter with no `val` is not a property, so the card cannot read it.

`CardDemo` runs the full processor on two classes. It wrote `LampInventoryCard.kt` and `PlantInventoryCard.kt`, and the call gave `Lamp: name=desk lamp, bulbs=1, shade=null`.

Next action: run the box below, and read the two new files."""
L2 = ("The call createNewFile and what each piece gives. The package gives the folder movemate. The name gives LampInventoryCard.kt. The text gives the function inventoryCard. Dependencies with the file Lamp.kt gives no text. It tells KSP when to write the card again.")
def anat2(wide):
    rows = [("the package", ("the folder movemate/", "movemate/"), "sky"), ("the name", ("the file LampInventoryCard.kt", "the file name"), "sky"),
            ("the text", ("fun Lamp.inventoryCard()", "the function"), "sky"), ("Dependencies", ("when to write it again", "when to repeat"), "acc")]
    s = Svg(700 if wide else 340, 4 * 46 + 36, L2)
    x, w, n = (120, 190, 366) if wide else (28, 138, 210)
    s.text(x + w / 2, 18, "you give", "cap mute")
    s.text(n + 4, 18, "KSP gets", "cap mute", "start")
    for i, (t, got, hue) in enumerate(rows):
        y = 30 + i * 46
        s.card(x, y, w, 36, t, hue)
        s.line(x + w + 6, y + 18, n - 6, y + 18, "ln", True)
        s.text(n + 4, y + 22.5, got[0 if wide else 1], "lbl", "start")
    return s.svg()
FIG2 = figure("Three pieces make the file, and the fourth says when to write it again", "The four things that you give for one card.", anat2(True), anat2(False),
              "From `writeCard` in `InventoryProcessor.kt`, for the class `Lamp` in the package `movemate`.")

# ------------------------------------------------------------------ part 4
S3 = """Write each file one time. KSP calls `process` again after each round that wrote a file.

A round is one pass of all processors. Why is there a second one? A new file can have annotations too, so a processor must get the chance to read it. `CardDemo` prints one line for each round:

```text
i: [ksp] l02 round 1: @Inventory on [Lamp, Plant]
i: [ksp] l02 round 2: @Inventory on []
```

Round 1 wrote two cards. Round 2 looked at them and found no `@Inventory`. It wrote nothing, so the rounds ended.

Why is `Lamp` not in round 2? From the second round, `getSymbolsWithAnnotation` looks only at the new files, and at symbols that a processor gave back for later.

It is easy to lose this protection. `TwiceDemo` does not ask for the annotation. It goes through all files in each round, with `getAllFiles()`:

```text
exit code: INTERNAL_ERROR
w: [ksp] round 1: getAllFiles() = [Lamp.kt]
w: [ksp] round 2: getAllFiles() = [Lamp.kt, LampInventoryCard.kt]
kotlin.io.FileAlreadyExistsException: .../kotlin/movemate/LampInventoryCard.kt
```

`Lamp.kt` is there again in round 2. The processor wrote its card a second time, and the build stopped.

`javac` has the same rule. The Java twin got `FilerException: Attempt to recreate a file for type movemate.LampInventoryCard`.

One difference: `javac` adds a last round with no new files. `CardDemoJava` had three rounds, and in the third one `processingOver` was `true`. KSP has no such round. It calls `finish()` at the end.

KSP makes the processor one time, and calls the same object in each round. So a field such as `round` keeps its value.

Next action: run the box below, and find the round that fails."""
P3 = [("KSP", "stone"), (("Processor", "Processor"), "mint")]
R3 = [("call", 0, 1, ("round 1: process()", "round 1: process()")), ("note", 1, ("finds Lamp and Plant", "finds 2 classes"), "sky"), ("reply", 1, 0, ("two new files", "two new files")),
      ("call", 0, 1, ("round 2: process()", "round 2: process()")), ("note", 1, ("finds nothing", "finds nothing"), "acc"), ("reply", 1, 0, ("no new file", "no new file"))]
L3 = "A sequence between KSP and the processor. In round 1, KSP calls process. The processor finds Lamp and Plant, and gives two new files. So KSP calls process again, for round 2. The processor finds nothing and writes no file, and the rounds end."
FIG3 = figure("Round 1 wrote files, so there is a round 2", "What KSP and the card processor do in one build.", sequence(L3, P3, R3, True), sequence(L3, P3, R3, False),
              "From `CardDemo` on the test Mac. Round 2 looks only at the new files.")

# ------------------------------------------------------------------ part 5
S4 = """Report a wrong class with `logger.error`, and give it the symbol. Do not throw an exception.

Somebody puts `@Inventory` on an interface. An interface has no constructor, so there is nothing for a card. The processor must say this:

""" + pair("""if (element.getKind() != ElementKind.CLASS) {
    processingEnv.getMessager().printMessage(Diagnostic.Kind.ERROR,
            "@Inventory goes on a class, but " + element.getSimpleName() + " is " + element.getKind(), element);
    continue;
}""", sol("InventoryProcessor", "fun checkIsClass", "return null") + "\n}") + """

`classKind` is the type of the declaration: a class, an interface, an object, an enum class. The function `describe` in the lab makes words from it.

I put `@Inventory interface Shape` into the real build, and ran the KSP task. The first lines were:

```text
e: [ksp] /.../labs/ksp/app/src/l02/kotlin/workbench/ksp/app/l02/Shape.kt:6: @Inventory goes on a class, but Shape is an interface
e: [ksp] MovingDayJava.java:10: Unresolved reference 'of'
e: [ksp] MovingDayJava.java:11: Unresolved reference 'BoxInventoryCardKt'
...
   > KSP failed with exit code: PROCESSING_ERROR
```

Only the first line is your problem. It has the full path, the line and the reason. The annotation is on line 5, and the message says line 6. KSP gives the line of the declaration.

Where do the 12 errors after it come from? From the code that calls the cards. KSP prints them only if the task fails: without `Shape`, no such line appears. Those lines have a file name with no folder. So read the line with the full path first, and correct only that.

`logger.error` does not stop the processor. The loop continues with the next class. So one build can report all wrong classes.

The lesson on errors shows what you get from an exception: no file and no line.

Next action: run the box below, and look for the line with the full path."""

# ------------------------------------------------------------------ part 6
S5 = """Put the processor into its own module. It must exist as a program before the build of your app starts.

A module is one project of the build, with its own build file. A usual project has three:

| Module | What is in it | Who uses it |
|---|---|---|
| `annotations` | `@Inventory` | the app and the processor |
| `processor` | provider, processor, services file | only the build |
| `app` | your classes | the user |

The app names the processor in the configuration `ksp`. That is a list of dependencies only for the KSP task, so the processor is not in your program:

```kotlin solo
// app/build.gradle.kts
plugins {
    kotlin("jvm")
    id("com.google.devtools.ksp")
}

dependencies {
    implementation(project(":annotations"))
    ksp(project(":processor"))
}
```

Can the processor be in the app itself? I tried it: the app named itself in `ksp`. Gradle did not start the build:

```text
Circular dependency between the following tasks:
:ksp:app:classes
+--- :ksp:app:compileJava
|    +--- :ksp:app:compileKotlin
|    |    \\--- :ksp:app:kspKotlin
|    |         \\--- :ksp:app:jar
```

Read it from the bottom. The KSP task needs the jar of the app. The jar needs the compiled classes. The compiler waits for the KSP task. Each one waits for the next one, so nothing can start.

In this lab, the processors are in `labs/ksp`, the annotations in `labs/ksp/annotations`, and the app in `labs/ksp/app`. The build file gives each lesson its own jar, so the processors do not disturb each other.

Next action: do the lab. There you write the processor in four pieces."""
L5 = ("The same build in two versions. Left, the processor is in the app: the KSP task needs the jar, the jar needs the compiler, and the compiler needs the KSP task. The three arrows make a circle. Right, the processor is in its own module: its jar is ready, the KSP task needs it, and the compiler needs the KSP task. There is no arrow back.")
def d5(s, x, y, own):
    s.card(x + 90, y, 140, 46, "jar", "mint" if own else "acc", sub="of the processor" if own else "of the app")
    s.card(x + 90, y + 84, 140, 46, "KSP task", "sky", sub="of the app")
    s.card(x + 90, y + 168, 140, 46, "compiler", "stone", sub="of the app")
    s.line(x + 160, y + 80, x + 160, y + 51, "ln", True)
    s.line(x + 160, y + 164, x + 160, y + 135, "ln", True)
    if not own:
        s.line(x + 86, y + 23, x + 50, y + 23, "ln")
        s.line(x + 50, y + 23, x + 50, y + 191, "ln")
        s.line(x + 50, y + 191, x + 85, y + 191, "ln", True)
A5, B5 = ("The processor is in the app", lambda s, x, y: d5(s, x, y, False)), ("The processor has its own module", lambda s, x, y: d5(s, x, y, True))
FIG5 = figure("With the processor in the app, each task waits for the next one", "An arrow means: needs this first.", compare(L5, 218, A5, B5, True), compare(L5, 218, A5, B5, False),
              "From the message of Gradle 9.8.2 on the test Mac.")

# ------------------------------------------------------------------ the record
KDOC = "https://kotlinlang.org/docs/"
JDOC = "https://docs.oracle.com/en/java/javase/25/docs/api/java.compiler/javax/annotation/processing/"
L = {
 "id": "ksp-02", "format": 2,
 "title": "Your first processor",
 "minutes": 65,
 "goal": "By the end, you can write a KSP processor from an empty file: the provider, the processor and the services file. You can find classes with an annotation, write one new file for each, and report a wrong class with its line.",
 "before": [{"id": "ksp-01", "idea": "A processor runs in the build, before the Kotlin compiler. It reads declarations, and it only adds new files."}],
 "warmup": {
  "q": "A file has two classes with `@Inventory`. A processor calls `resolver.getSymbolsWithAnnotation(\"Inventory\")`, with the short name. What occurs?",
  "options": ["It finds the two classes", "It finds nothing, and KSP gives no warning", "KSP stops: the annotation is unknown", "It finds each annotation with a name that ends in `Inventory`"],
  "answer": 1,
  "why": "KSP compares the full name, with the package. No annotation has the full name `Inventory`, so the answer is an empty list. `RungsDemo` in part 2 prints `found 0`."
 },
 "sections": [
  {"h": "A provider, a processor and one line of text", "body": S0, "figure": FIG0,
   "refs": [{"title": "KSP quickstart", "url": KDOC + "ksp-quickstart.html", "kind": "docs"}],
   "try": {"title": "Break the services file, and correct it", "minutes": 5,
    "steps": ["Run `./gradlew :ksp:app:kspL02Kotlin -Pmine=l02 --rerun` from `labs`. The option `-Pmine` takes your processor. It is not complete, so it prints one warning.",
              "Open `labs/ksp/src/main/resources/workbench/ksp/l02/SymbolProcessorProvider`. Delete the line, keep the empty file, and run step 1 again.",
              "Write the name back with one letter missing, and run. Then correct the name.",
              "Run the command of the box. It calls the cards from the ready processor."],
    "code": app("MovingDay", "MovingDayJava"),
    "expect": "Step 1 prints `w: [ksp] l02 not done yet: 1. Find: ...` and `BUILD SUCCESSFUL`. So KSP found your processor. Steps 2 and 3 fail with the two messages of the table. Step 4 prints four cards. `--rerun` runs the task also if nothing changed."}},
  {"h": "Ask with the full name of the annotation", "body": S1, "figure": FIG1,
   "try": {"title": "Ask with two names", "minutes": 4,
    "steps": ["Before you run the box, write down the two counts. Then run the command.",
              "Run the Java twin. What does it say for the short name?",
              "In the source text of the demo, put `@Inventory` before `class Wardrobe`. Which line does KSP print for it? Run, and undo the change."],
    "code": demo("RungsDemo"),
    "expect": "The counts are 2 and 0. The Java twin says `found no such annotation`. After step 3, the full name finds 3 classes, and the line of `Wardrobe` is the line of `class`. The demo takes some seconds, because it starts a compiler in memory."}},
  {"h": "Write one new file for each class", "body": S2, "figure": FIG2,
   "try": {"title": "Read the new files", "minutes": 4,
    "steps": ["Run the command of the box. Compare each new file with its class in the source text.",
              "Run the Java twin. Where is the function now?",
              "In the source text of the Kotlin demo, remove `val` before `bulbs`, and run. Undo the change."],
    "code": demo("CardDemo"),
    "expect": "Two new files, and the result of one call. In Java, the function is a static method of the new class `LampInventoryCard`. In step 3, the compiler stops, because a data class needs `val` or `var` for each parameter. The card in the output has no `bulbs`."}},
  {"h": "KSP calls your processor again", "body": S3, "figure": FIG3,
   "refs": [{"title": "Multiple round processing", "url": KDOC + "ksp-multi-round.html", "kind": "docs"},
            {"title": "Filer (Java SE 25)", "url": JDOC + "Filer.html", "kind": "docs"}],
   "try": {"title": "Write one file two times", "minutes": 4,
    "steps": ["Run the command of the box. Find `Lamp.kt` in the list of round 2.",
              "Run the Java twin. Which exception does `javac` give?",
              "In the Kotlin demo, change `resolver.getAllFiles()` to `resolver.getNewFiles()`, and run. Undo the change."],
    "code": demo("TwiceDemo"),
    "expect": "The Kotlin demo ends with `INTERNAL_ERROR` and `FileAlreadyExistsException`. The Java twin prints a `FilerException`. After step 3, the exit code is `OK`: in round 2, the list has only the new card."}},
  {"h": "An error with the file and the line", "body": S4,
   "no_figure": "The part is about one line of text between other lines. The output is a text block, and the text says which line to read.",
   "refs": [{"title": "Messager (Java SE 25)", "url": JDOC + "Messager.html", "kind": "docs"}],
   "try": {"title": "Put the note on an interface", "minutes": 5,
    "steps": ["Make the file `Shape.kt` next to `labs/ksp/app/src/l02/kotlin/workbench/ksp/app/l02/MovingDay.kt`. Give it the same `package` line and the same import.",
              "Add `@Inventory` and, on the next line, `interface Shape`. Run `./gradlew :ksp:app:kspL02Kotlin`.",
              "Find the one error with a full path. Which line does it name?",
              "Delete `Shape.kt`, and run the command again."],
    "expect": "The first error names `Shape.kt` and the line of `interface Shape`. The other errors are from `MovingDay.kt` and `MovingDayJava.java`. After step 4, the build passes."}},
  {"h": "The processor has its own module", "body": S5, "figure": FIG5,
   "refs": [{"title": "KSP quickstart", "url": KDOC + "ksp-quickstart.html", "kind": "docs"}]}
 ],
 "analogy": "A family moves house, and a company sends a helper with a clipboard. The telephone book has one line for the company. Without that line, nobody can call it.\n\nThe company is the provider, and the line is the services file. The helper is the processor. The clipboard is the resolver: \"give me each box with this note\".\n\nThe helper must ask with the exact words on the note. With different words, the answer is an empty list.\n\nAfter one walk through the house, there are new cards. So the helper goes again, and looks only at the new things. If nothing is new, the work ends.\n\nThe picture breaks in one place. A real helper sees a new card at once. KSP shows the new files only in the next round.",
 "in_your_world": "Open the jar file of a processor that your project uses, for example from Room, Moshi or Dagger. A jar is a zip file. Look for the folder `META-INF/services`. The line in the file there is the provider.\n\nDoes a processor in your build write nothing? Check three things in this order: the services file, the full name of the annotation, and the configuration `ksp` in the module with the classes.",
 "mistake": "The usual mistake is an annotation with a wrong package in `getSymbolsWithAnnotation`. Somebody moves the annotation to a different package, and the text in the processor stays the same. The processor then finds nothing.\n\nYou see `Unresolved reference 'inventoryCard'` in the app, and you look in the app. Look in the processor first. Print the count, or use `Inventory::class.qualifiedName!!`, which the compiler checks.",
 "compare": {
  "title": "A full processor for javac and for KSP",
  "java": {"title": "InventoryProcessor.java", "src": "// META-INF/services/javax.annotation.processing.Processor names this class\n@SupportedAnnotationTypes(\"workbench.ksp.annotations.Inventory\")\npublic class InventoryProcessor extends AbstractProcessor {\n    @Override\n    public boolean process(Set<? extends TypeElement> annotations, RoundEnvironment env) {\n        for (Element type : env.getElementsAnnotatedWith(Inventory.class)) {\n            if (type.getKind() != ElementKind.CLASS) {\n                processingEnv.getMessager().printMessage(Diagnostic.Kind.ERROR, \"not a class\", type);\n                continue;\n            }\n            writeCard((TypeElement) type);       // with processingEnv.getFiler()\n        }\n        return false;\n    }\n}"},
  "kotlin": {"title": "InventoryProcessor.kt", "src": "// META-INF/services/com.google.devtools.ksp.processing.SymbolProcessorProvider names this class\nclass InventoryProcessorProvider : SymbolProcessorProvider {\n    override fun create(environment: SymbolProcessorEnvironment): SymbolProcessor =\n        InventoryProcessor(environment.codeGenerator, environment.logger)\n}\n\nclass InventoryProcessor(private val codeGenerator: CodeGenerator, private val logger: KSPLogger) : SymbolProcessor {\n    override fun process(resolver: Resolver): List<KSAnnotated> {\n        for (symbol in resolver.getSymbolsWithAnnotation(\"workbench.ksp.annotations.Inventory\")) {\n            if (symbol !is KSClassDeclaration || symbol.classKind != ClassKind.CLASS) {\n                logger.error(\"not a class\", symbol)\n                continue\n            }\n            writeCard(symbol)                    // with codeGenerator\n        }\n        return emptyList()\n    }\n}"},
  "note": "The two have the same form: find, check, read, write.\n\nThree things are different. `javac` makes the processor itself, so Java has no provider. A Java processor names its annotations before it starts, and KSP calls each processor for all files. The result of `process` is also different: Java says if it keeps the annotation for itself, and KSP gets the symbols that must wait."
 },
 "worked": {
  "title": "Find out why a processor writes no file",
  "steps": [
   {"say": "The build of a colleague has an error: `Unresolved reference 'inventoryCard'`. The KSP task had no error, and the folder with the new files is empty. First, let the processor say what it finds.",
    "code": "val found = resolver.getSymbolsWithAnnotation(\"Inventory\").toList()\nlogger.warn(\"round ${++round}: found ${found.size}\")", "lang": "kotlin",
    "alt_code": "TypeElement inventory = processingEnv.getElementUtils().getTypeElement(\"Inventory\");\nmessager.printMessage(Diagnostic.Kind.WARNING, \"round \" + ++round + \": \" + inventory);", "alt_lang": "java"},
   {"say": "The build prints `found 0`. So the processor runs, and the services file is correct. With an empty services file, the KSP task stops. The question to the resolver is wrong. In Java, the line shows `null`.",
    "code": "", "lang": ""},
   {"say": "Correct the question with the full name. In `RungsDemo`, the same change gives `found 2`.",
    "code": "val found = resolver.getSymbolsWithAnnotation(\"workbench.ksp.annotations.Inventory\").toList()", "lang": "kotlin",
    "alt_code": "TypeElement inventory = processingEnv.getElementUtils().getTypeElement(\"workbench.ksp.annotations.Inventory\");", "alt_lang": "java"},
   {"say": "Change `warn` to `info` when the processor works. `info` shows only if you ask for it. This command printed the rounds of the ready processor, and also the name of the provider.",
    "code": "./gradlew :ksp:app:kspL02Kotlin --rerun --info | grep '\\[ksp\\]'\n# i: [ksp] loaded provider(s): [workbench.ksp.l02.InventoryProcessorProvider]\n# i: [ksp] l02 round 1: @Inventory on [Box, Lamp, Bookshelf, Plant]\n# i: [ksp] l02 round 2: @Inventory on []", "lang": "bash", "solo": True}
  ]
 },
 "lab": {
  "title": "The card processor, in four pieces",
  "minutes": 20,
  "files": ["labs/ksp/src/main/kotlin/workbench/ksp/l02/InventoryProcessor.kt", "labs/ksp/src/main/resources/workbench/ksp/l02/SymbolProcessorProvider", "labs/ksp/app/src/l02/kotlin/workbench/ksp/app/l02/MovingDay.kt"],
  "run": "./gradlew :ksp:test --tests 'workbench.ksp.l02.*'",
  "steps": [
   "Run the tests from the `labs` folder. All four fail. Then read `processCards` in `InventoryProcessor.kt`: it calls the pieces that you write.",
   "Write `findAnnotated` and `checkIsClass`, and run. One test passes, the one for the interface.",
   "Write `readProperties`. The build now names the next piece: run `./gradlew :ksp:app:kspL02Kotlin -Pmine=l02`.",
   "Write `cardSource` and `writeCard`, and run the tests. All four pass.",
   "Run `./gradlew :ksp:app:demo -Pmain=workbench.ksp.app.l02.MovingDayKt -Pmine=l02`. Your processor writes the cards in a real build."
  ],
  "hints": [
   "`getSymbolsWithAnnotation` gives a `Sequence`. Use `toList()`. In `checkIsClass`, log the error with the symbol as the second argument.",
   "In `cardSource`, the text `\"$it=\\$$it\"` gives `name=$name`. The comment in the stub shows the full file.",
   "`codeGenerator.createNewFile(Dependencies(false, file), package, name)` gives a stream: `.use { it.write(source.toByteArray()) }`."
  ],
  "done_when": "All four tests in `InventoryProcessorTest` pass, and step 5 prints four cards."
 },
 "drill": {
  "title": "A processor from memory",
  "minutes": 8,
  "prompt": "Close this page. Write a provider and a processor for `@Hello` (`workbench.ksp.annotations.smoke.Hello`). For each class, it writes a file `<Name>Hello.kt` with the function `helloFrom<Name>()`. Write the line of the services file too. Then write the `process` method of the same processor for `javac`.",
  "answer": {"lang": "kotlin", "src": "class HelloProvider : SymbolProcessorProvider {\n    override fun create(environment: SymbolProcessorEnvironment): SymbolProcessor =\n        HelloProcessor(environment.codeGenerator)\n}\n\nclass HelloProcessor(private val codeGenerator: CodeGenerator) : SymbolProcessor {\n    override val apiFeatures = buildApiFeatures { enableBackingFields = true; enableContextParameters = true }\n\n    override fun process(resolver: Resolver): List<KSAnnotated> {\n        for (cls in resolver.getSymbolsWithAnnotation(\"workbench.ksp.annotations.smoke.Hello\")\n            .filterIsInstance<KSClassDeclaration>()) {\n            val name = cls.simpleName.asString()\n            val pkg = cls.packageName.asString()\n            codeGenerator.createNewFile(Dependencies(false, cls.containingFile!!), pkg, \"${name}Hello\")\n                .use { it.write(\"package $pkg\\n\\nfun helloFrom$name() = \\\"Hello from $name\\\"\\n\".toByteArray()) }\n        }\n        return emptyList()\n    }\n}\n// the services file: the full name of HelloProvider",
             "alt": {"lang": "java", "src": "@Override\npublic boolean process(Set<? extends TypeElement> annotations, RoundEnvironment env) {\n    for (Element type : env.getElementsAnnotatedWith(Hello.class)) {\n        String name = type.getSimpleName().toString();\n        String pkg = processingEnv.getElementUtils().getPackageOf(type).getQualifiedName().toString();\n        try (Writer out = processingEnv.getFiler().createSourceFile(pkg + \".\" + name + \"Hello\", type).openWriter()) {\n            out.write(\"package \" + pkg + \";\\n\\nclass \" + name + \"Hello {\\n\"\n                    + \"    static String helloFrom\" + name + \"() { return \\\"Hello from \" + name + \"\\\"; }\\n}\\n\");\n        } catch (IOException e) {\n            processingEnv.getMessager().printMessage(Diagnostic.Kind.ERROR, e.toString(), type);\n        }\n    }\n    return false;\n}"}}
 },
 "recap": [
  "A processor is a provider, a processor and a services file with the name of the provider.",
  "`getSymbolsWithAnnotation` needs the full name of the annotation. A short name finds nothing, and there is no warning.",
  "`createNewFile` needs the package, the name, and `Dependencies` with the source file.",
  "A round that writes files gives one more round. Writing one file two times stops the build.",
  "`logger.error` with the symbol gives the file and the line of the declaration, and the processor continues.",
  "The processor is in its own module, because it must be compiled before the KSP task of the app."
 ],
 "quiz": [
  {"q": "The KSP task passes, and it writes no file. The processor prints `found 0`. Which cause fits?",
   "options": ["The services file is empty", "The text in `getSymbolsWithAnnotation` is not the full name", "`process` gives back an empty list", "The processor is in its own module"],
   "answer": 1,
   "why": "The processor ran, so KSP found the provider. An empty services file stops the task with `No providers found`. An empty list from `process` only says that no symbol waits."},
  {"q": "A processor writes `LampInventoryCard.kt` in round 1. In each round, it calls `getSymbolsWithAnnotation` for `@Inventory`. What does it get in round 2?",
   "options": ["`Lamp` again", "All symbols of the new file", "Nothing", "There is no round 2"],
   "answer": 2,
   "why": "In round 2, KSP looks at the new files only, and the card has no `@Inventory`. Round 2 exists because round 1 wrote a file. With `getAllFiles()`, the processor gets `Lamp` again."},
  {"q": "`@Inventory` is on line 12, and `object Settings` is on line 13. The processor calls `logger.error(message, symbol)`. Which line is in the message?",
   "options": ["13", "12", "1", "No line: only the file name"],
   "answer": 0,
   "why": "The symbol is the declaration, so KSP gives its line. An error line with only a file name is usually a second error, from code that calls a card."},
  {"q": "A colleague wants to put the processor into `app/src/main`, next to the classes. What occurs in the build?",
   "options": ["It works, but KSP does not see the new classes", "KSP gives a warning about the services file", "The compiler runs two times", "Gradle stops with `Circular dependency`"],
   "answer": 3,
   "why": "The KSP task needs the compiled processor, and the compiler of the app waits for the KSP task. Gradle sees the circle before it starts a task."},
  {"q": "The card must show the default value of `waterEveryDays`, for example `7`. Can the processor read it from the declaration?",
   "options": ["Yes, with `parameter.defaultValue`", "No: it sees only that there is a default", "Yes, but only in round 2", "No: it does not see parameters with a default"],
   "answer": 1,
   "why": "A default value is an expression, and KSP gives no expressions. `hasDefault` is `true`. So the card reads the value at run time, with `$waterEveryDays`.",
   "from": "ksp-01"}
 ],
 "flashcards": [
  {"front": "Which three things make a KSP processor?", "back": "A provider, a processor, and a services file with the full name of the provider."},
  {"front": "What does `No providers found in processor classpath.` say?", "back": "The services file is empty."},
  {"front": "What does `getSymbolsWithAnnotation(\"Inventory\")` find?", "back": "Nothing. It needs the full name with the package, and it gives no warning."},
  {"front": "Why does `process` run again?", "back": "The last round wrote a file, and the new file can have annotations."},
  {"front": "What occurs if a processor writes one file two times?", "back": "`FileAlreadyExistsException` in KSP, and `FilerException` in `javac`. The KSP build stops."},
  {"front": "What does `Dependencies(false, file)` say?", "back": "The new file comes from this one source file. KSP uses it in later builds."},
  {"front": "Which line does `logger.error(message, symbol)` give?", "back": "The line of the declaration, and not the line of the annotation."}
 ],
 "terms": [
  {"term": "Provider", "plain": "A small class that makes the processor. KSP calls its function `create` one time in a build."},
  {"term": "Services file", "plain": "A text file in a jar with the full name of a class that Java or KSP must load."},
  {"term": "Resolver", "plain": "The object that answers questions about your code in one round."},
  {"term": "Symbol", "plain": "A thing with a name in your code. A class is a `KSClassDeclaration`."},
  {"term": "Full name", "plain": "The name of a class with its package, for example `workbench.ksp.annotations.Inventory`."},
  {"term": "Round", "plain": "One pass of all processors. A round that writes a file gives one more round."},
  {"term": "Module", "plain": "One project of a build, with its own build file."}
 ],
 "explain_back": {
  "prompt": "A colleague wrote a first processor. The KSP task passes, and no file appears. Say in your own words what you check, in which order, and why.",
  "answer": "The task passes, so KSP found a provider. With an empty services file or a wrong name, it stops. Then I let the processor print how many symbols it finds. If the count is 0, the name in getSymbolsWithAnnotation is wrong, or the classes are in a module that does not have this processor in its ksp configuration. The name must have the package. If the count is correct, I look at the check after it: possibly it skips each symbol and says nothing. A processor must report each symbol that it does not take."
 },
 "deeper": {
  "minutes": 4,
  "body": "Three calls look the same at first, and they give different lists in a later round:\n\n| Call | Round 1 | Round 2 |\n|---|---|---|\n| `getAllFiles()` | all source files | all source files and the new files |\n| `getNewFiles()` | all source files | only the new files |\n| `getSymbolsWithAnnotation(...)` | from all source files | from the new files, and the symbols that waited |\n\n`TwiceDemo` shows the first row, and step 3 of its box shows the second.\n\n`javac` has one more idea that KSP does not have. If `process` gives back `true`, the processor keeps the annotation for itself, and the processors after it do not get it:\n\n" + pair("return true;     // no other processor gets this annotation\nreturn false;    // the usual answer", "return emptyList()       // no symbol waits: each processor in KSP gets all symbols\nreturn listOf(symbol)    // this symbol comes again in the next round") + "\n\nDo you write many processors for `javac`? The library AutoService writes the services file for you. Not tested on the test Mac. Source: the README of AutoService."
 },
 "sources": [
  {"title": "KSP quickstart (Kotlin documentation)", "url": KDOC + "ksp-quickstart.html"},
  {"title": "Multiple round processing (Kotlin documentation)", "url": KDOC + "ksp-multi-round.html"},
  {"title": "Processor (Java SE 25): the result of process", "url": JDOC + "Processor.html"},
  {"title": "AutoService", "url": "https://github.com/google/auto/tree/main/service"}
 ]
}

# the stage: the lesson in steps, at the top of the page (brief/gen/ksp02_stage.py)
from ksp02_stage import STAGE
L["stage"] = STAGE
save(L, 5)
