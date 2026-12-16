"""Lesson ksp-05, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/ksp-05.py

Each output and each message in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5, Kotlin 2.4.21, KSP 2.3.14, Gradle 9.8.2 with --offline). The runs are listed in brief/retrofit/ksp-05.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, flow, sequence

UNIT = "l05"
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

MACHINE = MACHINE.replace("KSP 2.3.14)", "KSP 2.3.14, KotlinPoet 2.4.0)")
# ------------------------------------------------------------------ part 1
S0 = """Check each symbol before you read it. A processor that breaks tells the user nothing about the mistake.

`@Builder` can be on an interface, and Kotlin has no problem with that. But an interface has no constructor. The builder processor of the lesson on KotlinPoet did not check it:

""" + pair("""List<ExecutableElement> constructors = ElementFilter.constructorsIn(type.getEnclosedElements());
var parameters = constructors.getFirst().getParameters();       // an interface has none: exception""",
"""fun constructorParameters(cls: KSClassDeclaration): List<KSValueParameter> =
    cls.primaryConstructor!!.parameters                         // an interface has none: exception""") + """

I put `@Builder interface Wardrobe` into the real build. On """ + MACHINE + """, the build said this:

```text
> Task :ksp:app:kspL04Kotlin FAILED
e: [ksp] java.lang.NullPointerException
...
   > java.lang.NullPointerException (no error message)
```

There is no file, no line and no class. Does `--stacktrace` help? It gives more than 200 lines. The cause is in line 178 of them: `constructorParameters(BuilderProcessor.kt:88)`. That is a line of the processor. The name `Wardrobe` is nowhere in the output.

An exception also stops the other processors. `EndingsDemo` has two processors in one build, and the first one throws:

```text
=== logger.error
  first: process
  second: process
  first: onError
  second: onError
=== throw
  first: process
```

After `logger.error`, the second processor does its work, and KSP calls `onError()` of the two. After an exception, KSP calls nothing more.

The documentation of KSP says that `onError()` comes also after an exception. With KSP 2.3.14, it did not. So do not clean up only in `onError()`.

`javac` is the same: after an exception, the processor gets no last round.

Next action: run the box below, and look for the name of your file."""

# ------------------------------------------------------------------ part 2 (the video belongs here: index 1)
S1 = """Give three facts in each error: what is wrong, where it is, and what to do.

`KSPLogger` prints messages, and `Messager` does it in `javac`. The two take a text and a place. The place is the symbol:

""" + pair("""messager.printMessage(Diagnostic.Kind.ERROR, "@Builder cannot build this");       // no place

messager.printMessage(Diagnostic.Kind.ERROR,
        "@Builder needs a class to build, but Wardrobe is an interface. Put @Builder on a class.",
        element);                                                              // the place""",
"""logger.error("@Builder can't build this")                                      // no place

logger.error(
    "@Builder needs a class to build, but ${describe(cls)}. Put @Builder on a class with a primary constructor.",
    cls,                                                                       // the place
)""") + """

`ErrorLadderDemo` gives the same three wrong classes to four processors. These are the results of two of them:

```text
=== 2. a check with a vague message: COMPILATION_ERROR
e: [ksp] @Builder can't build this
=== 3. a precise message on the symbol: COMPILATION_ERROR
e: [ksp] Crate.kt:6: Crate has no primary constructor
```

The first message is true, but which class is "this"? With the symbol, KSP puts the file and the line before your text. In a real build, it is the full path, and many editors make a link from it.

Which line is it? `@Builder` is on line 5 of the file, and `class Crate` is on line 6. KSP gives line 6, the line of the declaration.

So your text has two jobs: what is wrong, and what to do. Read it as a person who does not know the processor. The long message above names the annotation, the class and its type, and it ends with an instruction. It has no word from the API of KSP.

Put the message on the symbol that is wrong. For a private constructor, that is the constructor, and not the class.

Next action: run the box below, and compare the four results."""
L1 = ("The same mistake in two builds. The mistake is in Wardrobe.kt, line 6. Left, the processor throws an exception, and the message leads to BuilderProcessor.kt, line 88. Right, the processor calls logger.error with the symbol, and the message leads to Wardrobe.kt, line 6.")
def d1(s, x, y, good):
    s.card(x + 70, y, 180, 46, "logger.error" if good else "exception", "sky", sub="with the symbol" if good else "from !!")
    s.card(x + 14, y + 100, 140, 46, "Wardrobe.kt:6", "acc" if good else "lilac", sub="your mistake")
    s.card(x + 166, y + 100, 140, 46, "Processor, 88" , "stone", sub="not your code")
    tx = x + 84 if good else x + 236
    s.line(tx, y + 50, tx, y + 95, "ln", True)
A1, B1 = ("The message leads to the processor", lambda s, x, y: d1(s, x, y, False)), ("The message leads to the mistake", lambda s, x, y: d1(s, x, y, True))
FIG1 = figure("Only a message with the symbol leads to your mistake", "The same wrong interface in two builds.", compare(L1, 150, A1, B1, True), compare(L1, 150, A1, B1, False),
              "From the real build on the test Mac. `Processor, 88` is line 88 of `BuilderProcessor.kt`.")

# ------------------------------------------------------------------ part 3
S2 = """Continue with the next class after an error. Then one build shows all problems.

The third processor of `ErrorLadderDemo` has a good message, but it found only `Crate`. `Wardrobe` and `Settings` are wrong too. The user corrects one class, builds, gets the next error, and builds again.

KSP did not stop it. `logger.error` only marks the build as failed. The processor itself had a `return` in the loop. The correction is one word:

""" + pair("""for (TypeElement type : ElementFilter.typesIn(roundEnv.getElementsAnnotatedWith(note))) {
    if (!check(type)) continue;        // reported: now the next class
    writeBuilder(type);
}""", """for (symbol in ready) {
    if (!check(symbol)) continue       // reported: now the next symbol
    builderFile(symbol as KSClassDeclaration).writeTo(codeGenerator, aggregating = false)
}""") + """

The fourth processor does this. It is the one from the lab:

```text
=== 4. every problem in one build, plus a warning: COMPILATION_ERROR
e: [ksp] Crate.kt:6: Crate has no primary constructor, so CrateBuilder doesn't know what to pass. ...
w: [ksp] Plant.kt:9: PlantBuilder can't see the default value of waterEveryDays, so build() will require it. ...
e: [ksp] Wardrobe.kt:6: @Builder needs a class to build, but Wardrobe is an interface. ...
e: [ksp] Wardrobe.kt:9: @Builder needs a class to build, but Settings is an object. ...
```

The good classes get their builders in the same round, also when a different class is wrong. A test of the lab checks this.

In the real build, more errors follow: `Unresolved reference 'PlantBuilder'.` is one of them. They have only a file name, with no folder. Correct the errors with the full path, and the others go away.

Next action: run the box below. It puts two wrong classes into the real build."""
L2 = "Three wrong classes and two loops. Left, the loop has a return: the processor reports Crate and never reaches Wardrobe and Settings. Right, the loop has a continue: the processor reports Crate, Wardrobe and Settings in one build."
def d2(s, x, y, good):
    for i, n in enumerate(("Crate", "Wardrobe", "Settings")):
        cy, seen = y + i * 62, good or i == 0
        if seen: s.card(x + 60, cy, 200, 42, n, "acc" if (i == 0 and not good) else "sky", sub="reported")
        else: s.rect(x + 60, cy, 200, 42, "card ghost").text(x + 160, cy + 18, n, "lbl mute").text(x + 160, cy + 34, "no message", "cap mute")
        if i and good: s.line(x + 160, cy - 17, x + 160, cy - 4, "ln", True)
A2, B2 = ("return: three builds", lambda s, x, y: d2(s, x, y, False)), ("continue: one build", lambda s, x, y: d2(s, x, y, True))
FIG2 = figure("With return, the user finds one problem in each build", "Three wrong classes, and the first build.", compare(L2, 170, A2, B2, True), compare(L2, 170, A2, B2, False),
              "From `ErrorLadderDemo`: the third processor left, the fourth one right.")

# ------------------------------------------------------------------ part 4
S3 = """Use an error when the new code is wrong or missing. Use a warning when it works, but not as the user thinks.

`Plant` has `waterEveryDays: Int = 7`. The builder works, but it cannot use the 7, because KSP does not show the value. This is not a mistake of the user, so the build must pass. A warning is correct:

""" + pair("""messager.printMessage(Diagnostic.Kind.WARNING, "build() needs a value for waterEveryDays", parameter);""",
sol("BuilderProcessor", "logger.warn(\n" if False else "for (param in constructor.parameters.filter", "param,") + "\n    )\n}") + """

The warning is on the parameter, so KSP gives its own line: `MoveMate.kt:21`.

I ran each function in the real build:

| Function | What you see | The build |
|---|---|---|
| `logger.error` | `e: [ksp] ...` | fails |
| `logger.warn` | `w: [ksp] ...` | passes |
| `logger.info` | nothing, or `i: [ksp] ...` with `--info` | passes |
| `logger.exception` | `e: [ksp] java.lang.IllegalStateException: ...` | passes |

The last line is a surprise. `logger.exception(e)` prints a line that looks like an error, and then `BUILD SUCCESSFUL`. If you catch an exception, report it with `logger.error`.

Two more facts about warnings, from the same build:

- With `-q`, Gradle shows no warnings.
- A team can write `ksp { allWarningsAsErrors = true }` in the build file. Then a warning also makes the build fail.

Warnings do not come in each build. If nothing changed, the KSP task does not run, and you see nothing. `--rerun` shows them again.

Next action: run the box below, and compare the two processors after each way."""

# ------------------------------------------------------------------ part 5
S4 = """Ask `validate()` before you read the types. If a type does not exist yet, give the symbol back to KSP.

Here is a class with an unknown type:

```text
@Builder
class Parcel(val label: String, val sticker: Sticker)
```

All checks pass: it is a class with a public constructor. Then `toTypeName()` of KotlinPoet gets a type that does not exist, and throws. `SetAsideDemo` shows it first with the old processor:

```text
=== without validate(): lesson 4's processor: INTERNAL_ERROR
java.lang.IllegalArgumentException: Error type '<ERROR TYPE: Sticker>' is not resolvable in the current round of processing.
=== with validate(): the lab's processor: COMPILATION_ERROR
e: Parcel.kt:6:46 Unresolved reference 'Sticker'.
```

Why "in the current round"? A different processor can write `Sticker` in this round. Then it exists in the next one. So the correct answer is to wait, and not to fail.

`validate()` looks at all types that a declaration names. If one is missing, it gives `false`. You give such symbols back from `process`, and KSP brings them again in the next round:

""" + pair(jv("SetAsideDemoJava", "waiting.removeIf(name -> {", "});"), sol("BuilderProcessor", "val symbols = resolver", "val (ready, later)") + "\n// check and write the ready ones\nreturn later") + """

`javac` has no such function. The processor looks for types of the kind `ERROR`, and keeps the names of the classes itself.

Here nobody writes `Sticker`, so the rounds end. Then the Kotlin compiler reports the mistake, on the line of the user. That is the message that he needs.

Two warnings about `validate()`:

- Write `validate(apiFeatures = apiFeatures)`. The form with no argument is old, and KSP 2.3.14 marks it as deprecated.
- It looks up many types, and this costs time.

Checks find only what you thought of. Put `@Builder` on an abstract class: all checks pass. The compiler then says `Cannot create an instance of an abstract class.`, and it names the file of the builder. That is one more check for you to write.

Next action: do the lab. There you write the checks and the loop."""
L4 = "A flow with a branch. A symbol goes to validate. If all types exist, it goes to check, and then to the new file. If a type is missing, it waits, and an arrow leads back to validate for the next round."
def fl(wide):
    if wide:
        s = Svg(700, 170, L4)
        for x, t, sub, hue in ((16, "Symbol", "has @Builder", "stone"), (192, "validate()", "all types exist?", "sky"), (368, "check()", "finds no problem", "sky"), (544, "Builder", "a new file", "mint")):
            s.card(x, 10, 140, 52, t, hue, sub=sub)
        for x in (160, 336, 512):
            s.line(x, 36, x + 27, 36, "ln", True)
        s.text(348, 26, "yes", "cap")
        s.card(192, 110, 140, 52, "Wait", "acc", sub="return it to KSP")
        s.line(240, 66, 240, 105, "ln", True).line(290, 106, 290, 67, "ln", True)
        s.text(226, 90, "no", "cap").text(304, 90, "next round", "cap", "start")
        return s.svg()
    s = Svg(340, 350, L4)
    for y, t, sub, hue in ((8, "Symbol", "has @Builder", "stone"), (94, "validate()", "all types exist?", "sky"), (204, "check()", "finds no problem", "sky"), (290, "Builder", "a new file", "mint")):
        s.card(12, y, 140, 52, t, hue, sub=sub)
    s.line(82, 64, 82, 89, "ln", True).line(82, 150, 82, 199, "ln", True).line(82, 260, 82, 285, "ln", True)
    s.text(100, 178, "yes", "cap")
    s.card(210, 94, 118, 52, "Wait", "acc", sub="give it back")
    s.line(156, 108, 205, 108, "ln", True).line(206, 132, 157, 132, "ln", True)
    s.text(181, 100, "no", "cap").text(200, 166, "next round", "cap")
    return s.svg()
FIG4 = figure("A symbol with a missing type waits for the next round", "The way of one symbol through the processor.", fl(True), fl(False),
              "If no round brings the type, the symbol never gets a builder. Then the compiler reports the missing type.")

# ------------------------------------------------------------------ the record
KDOC = "https://kotlinlang.org/docs/"
JDOC = "https://docs.oracle.com/en/java/javase/25/docs/api/java.compiler/javax/annotation/processing/"
CHECK = sol("BuilderProcessor", "fun check(symbol", "return true") + "\n}"
L = {
 "id": "ksp-05", "format": 2,
 "title": "Errors, validation and helpful messages",
 "minutes": 65,
 "goal": "By the end, you can write a processor that does not break on wrong code. It reports each problem in one build, with the file, the line and an instruction. It gives a warning where that is sufficient, and it waits for types that do not exist yet.",
 "before": [{"id": "ksp-04", "idea": "The builder processor reads the constructor, and KotlinPoet writes the new class."},
            {"id": "ksp-02", "idea": "`logger.error` with the symbol gives the line of the declaration, and the processor continues."}],
 "warmup": {
  "q": "A processor reads `cls.primaryConstructor!!`. A user puts its annotation on an interface. What does the build show?",
  "options": ["The file and the line of the interface", "A warning, and no new file", "`NullPointerException`, with no file and no line", "Nothing: KSP skips interfaces"],
  "answer": 2,
  "why": "An interface has no constructor, so `!!` throws. The exception knows only the code of the processor. Part 1 has the output of the real build."
 },
 "sections": [
  {"h": "An exception hides the mistake", "body": S0,
   "no_figure": "The figure of part 2 shows this case and the correct one side by side. Here the output itself is the proof.",
   "refs": [{"title": "Multiple round processing: errors and exceptions", "url": KDOC + "ksp-multi-round.html", "kind": "docs"}],
   "try": {"title": "Break the builder processor", "minutes": 5,
    "steps": ["Make the file `Wardrobe.kt` in `labs/ksp/app/src/l04/kotlin/workbench/ksp/app/l04`. Give it `package workbench.ksp.app.l04`, `import workbench.ksp.annotations.Builder`, and `@Builder interface Wardrobe`.",
              "Run `./gradlew :ksp:app:kspL04Kotlin`. Which file does the message name?",
              "Run it again with `--stacktrace`. Search for `Caused by: java.lang.NullPointerException`.",
              "Delete `Wardrobe.kt`, and run the command of step 2 again."],
    "expect": "Step 2 names no file. In step 3, the first line after `Caused by` is `constructorParameters(BuilderProcessor.kt:88)`. `Wardrobe` is not in the output. After step 4, the build passes."}},
  {"h": "What is wrong, where, and what to do", "body": S1, "figure": FIG1,
   "refs": [{"title": "Messager (Java SE 25)", "url": JDOC + "Messager.html", "kind": "docs"}],
   "try": {"title": "Four processors and the same wrong code", "minutes": 4,
    "steps": ["Run the command of the box. Read the results 1 to 3.",
              "In the class `Vague`, add `, cls` after the text in `logger.error`. Say what the message has now, and what is still missing. Run, and undo.",
              "Run the Java twin. Which exception does its first processor throw?"],
    "code": demo("ErrorLadderDemo"),
    "expect": "After step 2, the message is `Crate.kt:6: @Builder can't build this`. It has a place, but it does not say what is wrong. The Java processor throws `NoSuchElementException`."}},
  {"h": "All problems in one build", "body": S2, "figure": FIG2,
   "try": {"title": "Two wrong classes in the real build", "minutes": 5,
    "steps": ["Make `Wardrobe.kt` in `labs/ksp/app/src/l05/kotlin/workbench/ksp/app/l05`, with the package `workbench.ksp.app.l05` and the same import.",
              "Put `@Builder interface Wardrobe` and `@Builder class Crate { constructor(label: String) }` into it. Run `./gradlew :ksp:app:kspL05Kotlin`.",
              "Count the errors with a full path. Delete the file, and run the two programs of the box."],
    "code": app("Checks", "ChecksJava"),
    "expect": "There are two errors with a full path, one for each wrong class. The six errors after them have only a file name. The two programs print a plant and a box."}},
  {"h": "An error or a warning", "body": S3,
   "no_figure": "Four functions with the same two properties: a table.",
   "try": {"title": "Four ways to report a problem", "minutes": 4,
    "steps": ["Run the command of the box. After which way does `second` not do its work?",
              "After which way does KSP call `finish`, although the line starts with `e:`?",
              "Run `./gradlew :ksp:app:kspL05Kotlin --rerun`, and read the two warnings."],
    "code": demo("EndingsDemo"),
    "expect": "Only the exception stops the second processor. `logger.exception` ends with `finish`. A message on a class of a library has no file, because there is no source. Step 3 names `MoveMate.kt:9` and `MoveMate.kt:21`."}},
  {"h": "Wait for a type that does not exist yet", "body": S4, "figure": FIG4,
   "refs": [{"title": "Multiple round processing: deferred symbols", "url": KDOC + "ksp-multi-round.html", "kind": "docs"}],
   "try": {"title": "A class with an unknown type", "minutes": 4,
    "steps": ["Run the command of the box.",
              "In the source text, add `class Sticker(val text: String)` after `Parcel`. Run again.",
              "Replace the class `Parcel` with `abstract class Furniture(val legs: Int)`. Which file does the error name? Undo the changes."],
    "code": demo("SetAsideDemo"),
    "expect": "After step 2, the two processors end with `OK`. After step 3, the error is in `FurnitureBuilder.kt`, a file that the user did not write."}}
 ],
 "analogy": "The helper finds a wardrobe with the note \"pack the parts in order\". A wardrobe has no list of parts. In the first version, he drops his clipboard and goes home. You find the clipboard in the hall, and you do not know which thing was the problem.\n\nIn the second version, he puts a paper on the wardrobe: \"This note is for boxes. Remove it.\" Then he goes to the next room. In the evening, each problem has its paper, and you need one walk.\n\nOne box names a thing that is not here yet. He does not write an error. He puts the box at the door, and looks again after the next delivery.\n\nThe picture breaks in one place. A person can open the box and look. KSP can only wait.",
 "in_your_world": "Write down the last error that a tool of your team gave to a new colleague. Does it say what is wrong, where, and what to do? Correct the one that brings the most questions.\n\nIn your own processor, search for `!!`, `as` and `first()`. Each one on an answer from the resolver is a place for a check with a message. Then put the annotation on an interface, an object and an abstract class, and read what your users get.",
 "mistake": "The usual mistake is an exception as the message: `require(cls.classKind == ClassKind.CLASS)`. In an application, that is a good check. In a processor, the user gets an exception with no file, and all other processors stop.\n\nThe second mistake is `logger.exception(e)` in a `catch`. It prints an error, and the build passes with a missing file. Use `logger.error` with the symbol.",
 "compare": {
  "title": "The check before you read",
  "java": {"title": "BuilderProcessor.java", "src": "boolean check(TypeElement type) {\n    Messager messager = processingEnv.getMessager();\n    if (type.getKind() != ElementKind.CLASS) {\n        messager.printMessage(Diagnostic.Kind.ERROR, \"@Builder needs a class to build, but \"\n                + type.getSimpleName() + \" is of the kind \" + type.getKind() + \". Put @Builder on a class.\", type);\n        return false;\n    }\n    for (ExecutableElement constructor : ElementFilter.constructorsIn(type.getEnclosedElements())) {\n        if (!constructor.getModifiers().contains(Modifier.PRIVATE)) return true;\n    }\n    messager.printMessage(Diagnostic.Kind.ERROR, \"All constructors of \" + type.getSimpleName()\n            + \" are private. Make one of them public, or remove @Builder.\", type);\n    return false;\n}"},
  "kotlin": {"title": "BuilderProcessor.kt", "src": CHECK},
  "note": "The two have the same form: one `if` for each problem, a message with the place, and `return false`.\n\nA Java class always has a constructor: if you write none, the compiler adds one. A Kotlin class can have no primary constructor, so the Kotlin check has one more case.\n\nThe last message in Kotlin is a warning, so the function gives `true`. Java has no default values for parameters, and needs no such case."
 },
 "worked": {
  "title": "Make a bad message good",
  "steps": [
   {"say": "A colleague wrote this check. The sentence is true. Read it as a user: which class, and what must he do?",
    "code": "if (constructor.isPrivate()) {\n    logger.error(\"constructor is private\")\n    return false\n}", "lang": "kotlin",
    "alt_code": "if (constructor.getModifiers().contains(Modifier.PRIVATE)) {\n    messager.printMessage(Diagnostic.Kind.ERROR, \"constructor is private\");\n    return false;\n}", "alt_lang": "java"},
   {"say": "Add the place first. The constructor is the thing that is wrong, so give the constructor and not the class.",
    "code": "logger.error(\"constructor is private\", constructor)", "lang": "kotlin",
    "alt_code": "messager.printMessage(Diagnostic.Kind.ERROR, \"constructor is private\", constructor);", "alt_lang": "java"},
   {"say": "Then say what is wrong with names, and what to do. Give the user a choice if there are two ways.",
    "code": "logger.error(\n    \"$builder can't call $name's constructor, because it is private. Make it internal or public, or remove @Builder.\",\n    constructor,\n)", "lang": "kotlin",
    "alt_code": "messager.printMessage(Diagnostic.Kind.ERROR,\n        builder + \" cannot call the constructor of \" + name + \", because it is private. \"\n                + \"Make it public, or remove @Builder.\",\n        constructor);", "alt_lang": "java"},
   {"say": "Keep the message with a test. This line is from the tests of the lab. It checks the file, the line and the text. With `:10:`, the line of `@Builder`, it fails.",
    "code": "assertThat(run.messages).containsPattern(\n    \"\"\"e: \\[ksp] \\S*/Crate\\.kt:11: SafeBuilder can't call Safe's constructor, because it is private\\.\"\"\")", "lang": "kotlin",
    "alt_code": "assertThat(run.messages).contains(\n        \"ERROR Safe.java:7: SafeBuilder cannot call the constructor of Safe, because it is private. \"\n                + \"Make it public, or remove @Builder.\");", "alt_lang": "java"}
  ]
 },
 "lab": {
  "title": "Checks for the builder processor",
  "minutes": 20,
  "files": ["labs/ksp/src/main/kotlin/workbench/ksp/l05/BuilderProcessor.kt", "labs/ksp/src/test/kotlin/workbench/ksp/l05/BuilderChecksTest.kt", "labs/ksp/app/src/l05/kotlin/workbench/ksp/app/l05/MoveMate.kt"],
  "run": "./gradlew :ksp:test --tests 'workbench.ksp.l05.*'",
  "steps": [
   "Run the tests from the `labs` folder. All five fail. Your work is `processBuilders` and `check` in `BuilderProcessor.kt`.",
   "Write `processBuilders`. Divide the symbols with `partition` and `validate(apiFeatures = apiFeatures)`. Check and write the first list, and give the second one back.",
   "Write the three errors of `check`. The comment before the function has the exact messages. Put the message about a private constructor on the constructor.",
   "Add the warning for each parameter with a default, and give `true`. Run the tests: all five pass.",
   "Put a `@Builder interface Wardrobe` into `labs/ksp/app/src/l05`, and run `./gradlew :ksp:app:kspL05Kotlin -Pmine=l05`. Read your message, and delete the file."
  ],
  "hints": [
   "The first check: `symbol !is KSClassDeclaration || symbol.classKind != ClassKind.CLASS`. `describe(symbol)` gives the words `Wardrobe is an interface`.",
   "`primaryConstructor` is `null` for an interface too. So check the type of the class first.",
   "Do you get fewer than five errors in the third test? Look for a `return` in the loop."
  ],
  "done_when": "All five tests in `BuilderChecksTest` pass, and the real build prints your message with the path and the line."
 },
 "drill": {
  "title": "Two checks from memory",
  "minutes": 6,
  "prompt": "Close this page. Write `check(symbol: KSAnnotated): Boolean` with two rules: the symbol is a class, and its primary constructor is not private. Each message says what is wrong and what to do, and it is on the correct symbol. Then write the check for `javac`. Say which line each message gives.",
  "answer": {"lang": "kotlin", "src": "fun check(symbol: KSAnnotated): Boolean {\n    if (symbol !is KSClassDeclaration || symbol.classKind != ClassKind.CLASS) {\n        logger.error(\"@Builder needs a class, but ${describe(symbol)}. Put @Builder on a class.\", symbol)\n        return false                                   // the line of the declaration\n    }\n    val constructor = symbol.primaryConstructor ?: return true     // one more rule, for later\n    if (constructor.isPrivate()) {\n        logger.error(\"The constructor of ${symbol.simpleName.asString()} is private. Make it internal or public.\", constructor)\n        return false                                   // the line of the constructor\n    }\n    return true\n}",
             "alt": {"lang": "java", "src": "boolean check(TypeElement type) {\n    Messager messager = processingEnv.getMessager();\n    if (type.getKind() != ElementKind.CLASS) {\n        messager.printMessage(Diagnostic.Kind.ERROR, \"@Builder needs a class. Put @Builder on a class.\", type);\n        return false;                                  // the line of the declaration\n    }\n    for (ExecutableElement c : ElementFilter.constructorsIn(type.getEnclosedElements())) {\n        if (c.getModifiers().contains(Modifier.PRIVATE)) {\n            messager.printMessage(Diagnostic.Kind.ERROR, \"This constructor is private. Make it public.\", c);\n            return false;                              // the line of the constructor\n        }\n    }\n    return true;\n}"}}
 },
 "recap": [
  "An exception in a processor shows no file of the user, and stops all other processors.",
  "A good message says what is wrong and what to do. The symbol gives the file and the line.",
  "Use `continue` after an error. Then one build reports all problems.",
  "`logger.error` makes the build fail. `logger.warn` and also `logger.exception` do not.",
  "Use a warning when the new code works, but not as the user thinks.",
  "`validate()` finds symbols with a missing type. Give them back from `process`, and KSP brings them again."
 ],
 "quiz": [
  {"q": "A build has two processors. The first one calls `error(\"wrong class\")` from Kotlin in `process`. What does the second one do?",
   "options": ["It runs, and then KSP calls its `onError()`", "It does not run, and KSP calls its `onError()`", "It runs, and the build passes", "It does not run, and KSP calls nothing more"],
   "answer": 3,
   "why": "The function `error` of Kotlin throws an exception. `EndingsDemo` shows no line for the second processor after that. `logger.error` is the other case: the two processors complete the round."},
  {"q": "`@Builder` is on line 8 and `object Settings` on line 9. A test looks for `Wardrobe.kt:8`. What occurs?",
   "options": ["The test passes", "The test fails: the message has line 9", "The test fails: the message has no line", "The test fails: KSP gives the line of the import"],
   "answer": 1,
   "why": "The place of a symbol is its declaration. This is the output of `ErrorLadderDemo`: `Wardrobe.kt:9`."},
  {"q": "A processor catches an exception and calls `logger.exception(e)`. The new file is missing. What does the user see in the KSP task?",
   "options": ["A line with `e:`, and `BUILD SUCCESSFUL`", "`BUILD FAILED`, with the file", "Nothing", "A warning"],
   "answer": 0,
   "why": "In KSP 2.3.14, `logger.exception` only prints. The error comes later, when the compiler looks for the missing class. `logger.error` makes the task fail."},
  {"q": "A class names a type that a different processor writes in this round. `validate()` gives `false`. What must the processor do?",
   "options": ["Report an error on the class", "Write the file with the type as a text", "Give the symbol back from `process`", "Call `resolve()` again in the same round"],
   "answer": 2,
   "why": "In the next round, the type exists, and KSP brings the symbol again. An error makes the build fail although all is correct."},
  {"q": "The new builder has `private var boxes: Crate? = null`, and the import of `Crate` is missing. How did the processor write the type?",
   "options": ["With `%T`", "As a text in the format string", "With `toTypeName()`", "With `addParameter`"],
   "answer": 1,
   "why": "KotlinPoet adds an import only for a type that it knows as a type. In a text, it sees no type.",
   "from": "ksp-04"}
 ],
 "flashcards": [
  {"front": "What does a user see if a processor throws?", "back": "The exception, with no file and no line of his code."},
  {"front": "Which three facts does a good error have?", "back": "What is wrong, where it is, and what to do. The symbol gives the place."},
  {"front": "What does `logger.error` do to the round?", "back": "Nothing: the round continues. KSP then calls `onError()`, and the task fails."},
  {"front": "What does `logger.exception` do to the build?", "back": "It prints a line with `e:`, and the build passes."},
  {"front": "When is a warning correct?", "back": "When the new code works, but not as the user thinks."},
  {"front": "What does `validate()` check?", "back": "That all types that a declaration names exist."},
  {"front": "What do you do with a symbol that is not valid?", "back": "Give it back from `process`. KSP brings it again in the next round."}
 ],
 "terms": [
  {"term": "Stack trace", "plain": "The list of the functions that ran when an exception came."},
  {"term": "`KSPLogger`", "plain": "The object that prints the messages of a processor."},
  {"term": "`Messager`", "plain": "The same object for processors in `javac`."},
  {"term": "Validate", "plain": "To check that all types that a symbol names exist."},
  {"term": "Error type", "plain": "What KSP gives for a type that it cannot find."},
  {"term": "Deferred symbol", "plain": "A symbol that a processor gives back, so that it comes again in the next round."}
 ],
 "explain_back": {
  "prompt": "A colleague says: \"If the code of the user is wrong, I throw an exception. The build must fail.\" Explain what is better, and why. Use an interface with `@Builder`.",
  "answer": "The build must fail, but the user must also know why. An exception points to a line in my processor, and the user does not know that code. It also stops all other processors, so he does not see their messages. I check the symbol first. If it is an interface, I call logger.error with a sentence and with the symbol. KSP then prints the file and the line of the interface. My sentence says that the builder needs a class, and what to change. Then I continue with the next class, so that one build shows all problems."
 },
 "deeper": {
  "minutes": 3,
  "body": "Three facts for your own processor:\n\n- A class from a library has no source file. `EndingsDemo` puts a message on `kotlin.collections.ArrayDeque`, and KSP prints it with no path. `containingFile` is `null` for such a class, so do not write `containingFile!!` for it.\n- What if a symbol waits, and its type never comes? The documentation says that KSP reports an error for each processor with such symbols. KSP 2.3.14 did not: with a missing type in the real build, the KSP task passed. The compiler reported the type later.\n- `Messager` can also put a message on an annotation, or on one value in it:\n\n" + pair("messager.printMessage(Diagnostic.Kind.ERROR, \"The room has no name\", element, annotationMirror);", "logger.error(\"The room has no name\", annotation)      // a KSAnnotation is also a place") + "\n\nThe Java page says that such places can be missing or only near the correct one. With `javac` 25, the message had the line of the annotation."
 },
 "sources": [
  {"title": "Multiple round processing (Kotlin documentation)", "url": KDOC + "ksp-multi-round.html"},
  {"title": "Messager (Java SE 25)", "url": JDOC + "Messager.html"},
  {"title": "KotlinPoet: use with KSP", "url": "https://square.github.io/kotlinpoet/interop-ksp/"}
 ]
}

# the stage: the lesson in steps, at the top of the page (brief/gen/ksp05_stage.py)
from ksp05_stage import STAGE
L["stage"] = STAGE
save(L, 6)
