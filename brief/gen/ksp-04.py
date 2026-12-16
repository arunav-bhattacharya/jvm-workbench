"""Lesson ksp-04, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/ksp-04.py

Each output and each message in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5, Kotlin 2.4.21, KSP 2.3.14, Gradle 9.8.2 with --offline). The runs are listed in brief/retrofit/ksp-04.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, flow, sequence

UNIT = "l04"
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

def rows2(aria, head, rows, wide, xw=(60, 270, 396), xn=(16, 148, 206)):
    """Anatomy: a piece on the left (card), and where it comes from on the right (text)."""
    s = Svg(700 if wide else 340, len(rows) * 46 + 36, aria)
    x, w, n = xw if wide else xn
    s.text(x + w / 2, 18, head[0], "cap mute")
    s.text(n + 4, 18, head[1], "cap mute", "start")
    for i, (t, got, hue) in enumerate(rows):
        y = 30 + i * 46
        s.card(x, y, w, 36, t, hue)
        s.line(x + w + 6, y + 18, n - 6, y + 18, "ln", True)
        s.text(n + 4, y + 22.5, got[0 if wide else 1], "lbl", "start")
    return s.svg()

MACHINE = MACHINE.replace("KSP 2.3.14)", "KSP 2.3.14, KotlinPoet 2.4.0)")
# ------------------------------------------------------------------ part 1
JTPL = """out.write("package " + pkg + ";\\n\\nclass " + name + "Builder {\\n");
for (var c : type.getRecordComponents())
    out.write("    private " + c.asType() + " " + c.getSimpleName() + " = null;\\n");"""
KTPL = """appendLine("class ${name}Builder {")
for (p in params) {
    appendLine("    private var ${p.name!!.asString()}: ${p.type.resolve()}? = null")
}"""
S0 = """Test a processor with more than one class, because plain text breaks on ordinary code.

The task: for each class with `@Builder`, write a builder. A builder is a class that collects the values one by one, and then makes the object. `LampBuilder().name("desk lamp").bulbs(1).build()` gives a `Lamp`.

The quick way is a text template, as for the inventory card:

""" + pair(JTPL, KTPL) + """

For `Lamp` it works, with a warning about two `?`. `TemplateBuilderDemo` then tries four more classes. On """ + MACHINE + """, I got this:

| Class | Result | What the template forgot |
|---|---|---|
| `Load(val first: Box)` in a different package | `Unresolved reference 'Box'.` | the import |
| `Shelf(val boxes: List<Box?>?)` | it compiles, with `Redundant '?'.` | the type has a `?` already |
| `Kitchen.Drawer` | `Unresolved reference 'Drawer'.` | the outer class |
| ``Crate(val `in`: String)`` | `Syntax error: Expecting property name or receiver type.` | the backticks: `in` is a word of Kotlin |

Look at the first words of these messages. They have no `[ksp]`. KSP wrote all files and said nothing. The Kotlin compiler found the errors later, in the new file.

A Java template breaks in other places. `TemplateBuilderDemoJava` has no problem with the import, because a type in `javac` prints its full name. But it writes `private int bulbs = null`, and that does not compile. The nested class fails too.

You can correct each error by hand. Then you write a program that knows the rules of Kotlin: imports, backticks, nested names. Such a program exists.

Next action: run the box below, and read the two lines after each file."""

# ------------------------------------------------------------------ part 2 (the video belongs here: index 1)
S1 = """Describe the file with objects, and let KotlinPoet write the text.

KotlinPoet is a library from Square. You give it one object for each piece of code. Such an object is a spec. Each spec has a builder, and `build()` ends it.

This is the smallest one, a function. The lab has no such library for Java, so the Java side writes the text by hand:

""" + pair("""String greet = "    public String greet() {\\n"
        + "        return \\"Hello from Lamp\\";\\n"
        + "    }\\n";""", """val greet = FunSpec.builder("greet")
    .returns(STRING)
    .addStatement("return %S", "Hello from Lamp")
    .build()""") + """

KotlinPoet printed this line:

```text
public fun greet(): kotlin.String = "Hello from Lamp"
```

It changed three things. It added `public`. It made a short body with `=`. And it wrote the full name `kotlin.String`, because this function is not in a file yet. In a file, KotlinPoet writes `String` and adds the import.

A builder class needs five types of specs. Each one gives one piece of `LampBuilder.kt`: see the figure.

`PoetBuilderDemo` runs the processor with KotlinPoet on the same five classes. All builders compile. These are the lines that the template got wrong:

```text
import movemate.Box                                          (LoadBuilder.kt)
  private var boxes: List<Box?>? = null                      (ShelfBuilder.kt)
  public fun build(): Kitchen.Drawer = Kitchen.Drawer(       (KitchenDrawerBuilder.kt)
  public fun `in`(`in`: String): CrateBuilder {              (CrateBuilder.kt)
```

`PoetBuilderDemoJava` shows the work without a library. It has one line of code for each rule: the full name, `Integer` in place of `int`, and the outer name.

Next action: run the box below, and find these four lines."""
L1 = "Five specs, and the piece of LampBuilder.kt that each one gives. FileSpec gives the package and the imports. TypeSpec gives the class. PropertySpec gives a field. FunSpec gives a function. ParameterSpec gives the parameter in the round brackets."
R1 = [("FileSpec", ("package movemate, and import kotlin.Int", "the imports"), "acc"), ("TypeSpec", ("class LampBuilder { }", "the class"), "sky"), ("PropertySpec", ("private var name: String? = null", "a field"), "sky"),
      ("FunSpec", ("fun name(...): LampBuilder", "a function"), "sky"), ("ParameterSpec", ("name: String", "a parameter"), "sky")]
H1 = ("you give", "in the file")
FIG1 = figure("Each spec is one piece of the file", "The five types of specs in the builder processor.", rows2(L1, H1, R1, True, xw=(100, 170, 336)), rows2(L1, H1, R1, False, xn=(38, 136, 220)),
              "You give no import. `FileSpec` collects each type that the other specs use.")

# ------------------------------------------------------------------ part 3
S2 = """Give each value to the placeholder for its type: `%T` for a type, `%N` for a name, `%S` for a text.

The body of a function is a format string. A placeholder is a place in it, and KotlinPoet fills it with the next argument.

| Placeholder | You give | KotlinPoet writes |
|---|---|---|
| `%T` | a type | its name, and the import in the file |
| `%N` | a name | the name, with backticks if it needs them |
| `%S` | a text | the text in quotes, with each `"` and `$` made safe |
| `%L` | any value | the value as it is |

`PlaceholderDemo` prints each one:

```text
%N  `in`
%S  "Write ${'$'}room on each \\"fragile\\" box"
%L  Write $room on each "fragile" box
```

The text for `%S` was `Write $room on each "fragile" box`. The result looks strange, and it is correct. In the new file, Kotlin reads it as the same text, with a dollar sign. `%L` gives `$room` with no protection. Between quotes, Kotlin then looks for a variable with the name `room`.

This is the setter of the builder, with two names in each format string:

""" + pair(jv("PoetBuilderDemoJava", "return \"    public \" + builder", "+ \"    }\\n\";"), sol("BuilderProcessor", "return FunSpec.builder(name)", ".build()")) + """

In Java, you put the pieces together by hand. `c.asType()` is the type, and no rule protects the name.

Why not `"this.$name = $name"` in Kotlin? Because `$name` is the template of Kotlin itself. KotlinPoet gets a finished text, so it cannot see that a part of it is a name. For a parameter with the name `in`, the file is wrong again.

Java has a tool for the text too. `getConstantExpression` in `javac` gives the quotes and the backslashes.

Next action: run the box below, and compare `%S` and `%L`."""

# ------------------------------------------------------------------ part 4
S3 = """Change the symbols of KSP into names of KotlinPoet with three functions of the library `kotlinpoet-ksp`.

KSP gives you a `KSClassDeclaration`, and KotlinPoet needs a `ClassName`. The functions between them are these:

| Function | From | To |
|---|---|---|
| `cls.toClassName()` | a class | package and names, for example `Kitchen.Drawer` |
| `param.type.toTypeName()` | a type reference | the full type: `List<Box?>?` |
| `file.writeTo(codeGenerator, aggregating)` | the finished file | a new file in the build |

`toTypeName()` does the work that you did by hand for the label: name, arguments and mark. It calls `resolve()`, so it costs the same.

Each field of the builder starts as `null`, so its type needs a `?`:

""" + pair(jv("PoetBuilderDemoJava", "private String boxed", "boxedClass(p)") + "\n}", sol("BuilderProcessor", "fun builderProperty", ".build()")) + """

`copy(nullable = true)` gives `String?` for `String`. For `String?` it also gives `String?`, and not two marks. In Java, the same problem is `int`: a field of the type `int` cannot be `null`, so the processor writes `java.lang.Integer`.

At the end, the file goes to KSP. Two things say where it came from:

```kotlin solo
TypeSpec.classBuilder(builder)
    // ... the fields, the setters and build()
    .addOriginatingKSFile(cls.containingFile!!)      // this builder comes from Lamp.kt

builderFile(symbol).writeTo(codeGenerator, aggregating = false)
```

`addOriginatingKSFile` names the source file. `aggregating = false` says: this new file comes only from the files that I named. From the two, `writeTo` makes the `Dependencies` that you wrote by hand for the card.

A wrong value here does not show in the first build. It shows later, when you change one file. The lesson on incremental builds has the test.

Next action: run the box below. It builds seven builders in a real build."""
ST3 = [(("KSP class", "KSP class"), "from the resolver", "sky"), (("Names", "Names"), ("toClassName()", "toClassName(), toTypeName()"), "acc"), (("Specs", "Specs"), ("the pieces", "the pieces of the file"), "lilac"), (("New file", "New file"), ("writeTo()", "writeTo() gives it to KSP"), "mint")]
L3 = "A flow with four stages. The class from the resolver of KSP. Then names for KotlinPoet, made with toClassName and toTypeName. Then the specs, the pieces of the file. Then the new file, written with writeTo."
FIG3 = figure("The names connect KSP and KotlinPoet", "The way of one class through the processor.", flow(L3, ST3, True), flow(L3, ST3, False),
              "The first stage knows KSP only. The third stage knows KotlinPoet only.")

# ------------------------------------------------------------------ part 5
S4 = """Compile the new code in a test, and call it. KotlinPoet writes correct Kotlin, but it does not know what you want.

The body of a function is only a text for KotlinPoet. The last part of `PlaceholderDemo` has the result `String` and the body `return bulbs`. KotlinPoet printed it with no message:

```text
public fun wrong(): kotlin.String = bulbs
```

There is no `bulbs` here. Only the compiler finds that. So each test of the lab does three things: it compares the text, it compiles, and it calls the builder.

The second limit is from KSP. A processor sees that a parameter has a default, but not the value. `Plant` has `waterEveryDays: Int = 7`. The builder cannot know the 7, so it asks for the value. The last line of the program `MoveDay` shows it:

```text
PlantBuilder: waterEveryDays was not set
```

This is the method that makes the object. Each field that must have a value has a check:

""" + pair("""public Lamp build() {
    if (name == null) throw new IllegalStateException("LampBuilder: name was not set");
    if (bulbs == null) throw new IllegalStateException("LampBuilder: bulbs was not set");
    return new Lamp(name, bulbs, shade);
}""", """public fun build(): Lamp = Lamp(
  name = name ?: error("LampBuilder: name was not set"),
  bulbs = bulbs ?: error("LampBuilder: bulbs was not set"),
  shade = shade,
)""") + """

`shade` can be null, so it has no check.

Is the library shorter? No. The template has 23 lines, and the functions with KotlinPoet have about two times as many. But the template compiles for two classes of five, each with a warning. The specs compile for all five.

Next action: do the lab. There you write the four functions with the specs."""

# ------------------------------------------------------------------ the record
PDOC = "https://square.github.io/kotlinpoet/"
L = {
 "id": "ksp-04", "format": 2,
 "title": "Generating code with KotlinPoet",
 "minutes": 60,
 "goal": "By the end, you can write a Kotlin file with KotlinPoet: a class, its fields and its functions. You can change KSP symbols into names, choose the placeholder for each value, and give the file to KSP.",
 "before": [{"id": "ksp-02", "idea": "`createNewFile` needs the package, the name, and `Dependencies` with the source file."},
            {"id": "ksp-03", "idea": "The text of a type has three pieces: the name, the arguments and the mark for null."}],
 "warmup": {
  "q": "A template writes `private var first: Box? = null` into a file of the package `movemate.van`. `Box` is in the package `movemate`. Who finds the problem?",
  "options": ["KSP, when the processor writes the file", "The Kotlin compiler, after KSP", "Nobody: the program fails later", "There is no problem: KSP adds the import"],
  "answer": 1,
  "why": "For KSP, a new file is only text. The compiler reads it later and says `Unresolved reference 'Box'.` `TemplateBuilderDemo` in part 1 shows it."
 },
 "sections": [
  {"h": "A text template breaks on ordinary classes", "body": S0,
   "no_figure": "The part gives four classes with the same two properties: the result and the cause. That is a table.",
   "try": {"title": "See four classes break a template", "minutes": 5,
    "steps": ["Run the command of the box from the `labs` folder. Which classes compile?",
              "Run the Java twin. Which class fails in Java and not in Kotlin?",
              "In `TemplateBuilderProcessor`, remove the `?` in `}? = null\")`. Say what occurs for `Lamp`. Run, and undo the change."],
    "code": demo("TemplateBuilderDemo"),
    "expect": "In Kotlin, `Lamp` and `Shelf` compile with a warning. In Java, the class with the number fails: `<nulltype> cannot be converted to int`. After step 3, `Lamp` does not compile, because `name` is a `String` with the value `null`."}},
  {"h": "Describe the file with specs", "body": S1, "figure": FIG1,
   "refs": [{"title": "KotlinPoet documentation", "url": PDOC, "kind": "docs"}],
   "try": {"title": "The same classes with KotlinPoet", "minutes": 4,
    "steps": ["Run the command of the box. Find the import in `LoadBuilder.kt`.",
              "In the source text of `Crate`, add the parameter `` val `fun`: String ``. In `Use.kt`, add `` .`fun`(\"glue\") `` before `.build()` of the crate. Run, and undo.",
              "Run the Java twin, and look at the field `bulbs`."],
    "code": demo("PoetBuilderDemo"),
    "expect": "All builders compile, and the last lines show five results. In step 2, the new setter is ``public fun `fun`(`fun`: String): CrateBuilder``. In Java, `bulbs` has the type `java.lang.Integer`."}},
  {"h": "A placeholder for each type of value", "body": S2,
   "no_figure": "Four placeholders with the same two properties: a table.",
   "refs": [{"title": "KotlinPoet: %N for names", "url": PDOC + "n-for-names/", "kind": "docs"}],
   "try": {"title": "Print each placeholder", "minutes": 3,
    "steps": ["Run the command of the box. Find the line for `%N`.",
              "In the demo, change `CodeBlock.of(\"%N\", \"in\")` to `CodeBlock.of(\"%N\", \"room\")`. Say what you get, and run.",
              "Run the Java twin. Which of the two names can a Java field not have?"],
    "code": demo("PlaceholderDemo"),
    "expect": "`in` has backticks, and `room` has none. In Java, the name `class` is not possible, and `in` is. The demo also shows the imports, two classes with the name `Box`, and a wrong body."}},
  {"h": "From KSP symbols to a new file", "body": S3, "figure": FIG3,
   "refs": [{"title": "KotlinPoet: use with KSP", "url": PDOC + "interop-ksp/", "kind": "docs"}],
   "try": {"title": "Seven builders in a real build", "minutes": 4,
    "steps": ["Run `./gradlew :ksp:app:kspL04Kotlin`.",
              "Open the folder `labs/ksp/app/build/generated/ksp/l04/kotlin/workbench/ksp/app/l04`. Read `KitchenDrawerBuilder.kt`, and `LoadBuilder.kt` in the folder `van`.",
              "Run the two programs of the box."],
    "code": app("MoveDay", "MoveDayJava"),
    "expect": "`LoadBuilder.kt` has `import workbench.ksp.app.l04.Box`. The two programs print the same six lines. In Java, `in` and `object` need no backticks, because they are not words of the Java language."}},
  {"h": "What KotlinPoet does not check", "body": S4,
   "no_figure": "The part shows one wrong line and one method. The code is the picture."}
 ],
 "analogy": "The helper writes the cards by hand. He writes \"Box\" and does not say which room it is from. He writes \"in\", and the next person reads it as an order.\n\nThen he gets a label printer. He types the parts: this is a name, this is a place, this is a text. The printer puts each part in the correct form. It also prints the list of rooms at the top. These are the imports.\n\nThe printer does not know the move. If the helper types the wrong lamp, he gets a clean label with the wrong lamp. So somebody must read the card and use it.\n\nThe picture breaks in one place. A label printer prints what you type. KotlinPoet changes the form: it adds `public`, and makes a short body.",
 "in_your_world": "Does your project make source code with text: a script, a template, a processor? Give it three inputs: a type from a different package, a nested class, and a name such as `in` or `object`. Then compile the result.\n\nTests for such code often compare only the text. Add one test that compiles the new code and calls it. It also finds the errors that a correct text can have.",
 "mistake": "The usual mistake is a Kotlin template in a format string: `addStatement(\"this.$name = $name\")`. It is shorter, and it works for `name` and `bulbs`.\n\nThen a property has the name `in` or `object`, and the new file has a syntax error. The same occurs with a type in the text: no `%T`, so no import. Put no `$` into a format string.",
 "compare": {
  "title": "A setter for a builder",
  "java": {"title": "PoetBuilderDemoJava.java", "src": jv("PoetBuilderDemoJava", "private static String setter", "+ \"    }\\n\";") + "\n}"},
  "kotlin": {"title": "BuilderProcessor.kt", "src": sol("BuilderProcessor", "fun setterFunction", ".build()") + "\n}"},
  "note": "The two make the same method: it puts the value into the field, and gives the builder back.\n\nIn Java, you see the form of the new code at once, with each space and each `\\n`. But you must know all rules: the full name of each type, and which names are not possible.\n\nIn Kotlin, you see only the pieces. KotlinPoet makes the spaces, the imports and the backticks."
 },
 "worked": {
  "title": "Add a function that goes back to the builder",
  "steps": [
   {"say": "A user has a lamp and wants the same lamp with two bulbs. Start with the text that you want to get.",
    "code": "public fun Lamp.toBuilder(): LampBuilder = LampBuilder().name(name).bulbs(bulbs).shade(shade)", "lang": "kotlin",
    "alt_code": "public static LampBuilder toBuilder(Lamp lamp) {\n    return new LampBuilder().name(lamp.name()).bulbs(lamp.bulbs()).shade(lamp.shade());\n}", "alt_lang": "java"},
   {"say": "Write the first line: the name, the class before the dot, and the result. Java has no extension function, so the lamp is a parameter there.",
    "code": "val toBuilder = FunSpec.builder(\"toBuilder\")\n    .receiver(cls.toClassName())\n    .returns(builder)", "lang": "kotlin",
    "alt_code": "String head = \"    public static \" + builder + \" toBuilder(\" + target + \" it) {\\n\";", "alt_lang": "java"},
   {"say": "Write the body: one call for each parameter. `%T` is for the builder, and `%N` is for the names.",
    "code": "val body = CodeBlock.builder().add(\"return %T()\", builder)\nfor (param in constructorParameters(cls)) {\n    body.add(\".%N(%N)\", nameOf(param), nameOf(param))\n}\ntoBuilder.addCode(body.build())", "lang": "kotlin",
    "alt_code": "String calls = type.getRecordComponents().stream()\n        .map(c -> \".\" + c.getSimpleName() + \"(it.\" + c.getSimpleName() + \"())\")\n        .collect(Collectors.joining());\nString body = \"        return new \" + builder + \"()\" + calls + \";\\n    }\\n\";", "alt_lang": "java"},
   {"say": "Add it to the file with `addFunction(toBuilder.build())`. I ran this version. KotlinPoet printed the line of step 1, and `Lamp(\"desk lamp\", 1, null).toBuilder().bulbs(2).build()` gave `Lamp(name=desk lamp, bulbs=2, shade=null)`.",
    "code": "", "lang": ""},
   {"say": "Ask one more question: when does this break? If a parameter of the constructor is not a property, `name` cannot be read. A careful processor checks that first.",
    "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "The builder processor with KotlinPoet",
  "minutes": 20,
  "files": ["labs/ksp/src/main/kotlin/workbench/ksp/l04/BuilderProcessor.kt", "labs/ksp/src/test/kotlin/workbench/ksp/l04/BuilderProcessorTest.kt", "labs/ksp/app/src/l04/kotlin/workbench/ksp/app/l04/MoveMate.kt"],
  "run": "./gradlew :ksp:test --tests 'workbench.ksp.l04.*'",
  "steps": [
   "Run the tests from the `labs` folder. All five fail. Then read `buildFunction` in `BuilderProcessor.kt`: it is given, and it uses three placeholders.",
   "Write `builderProperty` and `setterFunction`. The text that you want is in the comment before each function.",
   "Write `builderType`: the fields, the setters, `buildFunction`, and the source file with `addOriginatingKSFile`.",
   "Write `builderFile`, with the first comment line. Run the tests: no test passes before this step, and now all five pass.",
   "Run `./gradlew :ksp:app:demo -Pmain=workbench.ksp.app.l04.MoveDayKt -Pmine=l04`. Your processor writes seven builders in a real build."
  ],
  "hints": [
   "A field: `PropertySpec.builder(name, type, KModifier.PRIVATE).mutable(true).initializer(\"null\")`. The type is `param.type.toTypeName().copy(nullable = true)`.",
   "A setter: `addParameter(name, type)`, `returns(builder)`, and two calls of `addStatement`. Use `%N` for the two names.",
   "Does the first test fail on spaces? Remove each `\\n` that you wrote. KotlinPoet makes the empty lines."
  ],
  "done_when": "All five tests in `BuilderProcessorTest` pass, and step 5 prints six lines."
 },
 "drill": {
  "title": "A field and a setter from memory",
  "minutes": 6,
  "prompt": "Close this page. You have a `KSValueParameter` named `param` and a `ClassName` named `builder`. Write the spec for `private var name: String? = null`, and the spec for the setter that gives the builder back. Then write the text of the same setter in a processor for `javac`. Say which placeholder protects a name such as `in`.",
  "answer": {"lang": "kotlin", "src": "val name = param.name!!.asString()\n\nval field = PropertySpec.builder(name, param.type.toTypeName().copy(nullable = true), KModifier.PRIVATE)\n    .mutable(true)\n    .initializer(\"null\")\n    .build()\n\n// %N protects the name: it adds backticks when Kotlin needs them\nval setter = FunSpec.builder(name)\n    .addParameter(name, param.type.toTypeName())\n    .returns(builder)\n    .addStatement(\"this.%N = %N\", name, name)\n    .addStatement(\"return this\")\n    .build()",
             "alt": {"lang": "java", "src": jv("PoetBuilderDemoJava", "private static String setter", "+ \"    }\\n\";") + "\n}\n// in is a possible name in Java. A record cannot have a component with the name class."}}
 },
 "recap": [
  "A text template forgets imports, outer classes, backticks and marks. The compiler finds it, and KSP does not.",
  "A spec describes one piece: `FileSpec`, `TypeSpec`, `PropertySpec`, `FunSpec`, `ParameterSpec`.",
  "Use `%T` for a type, `%N` for a name and `%S` for a text. Put no `$` into a format string.",
  "`toClassName()` and `toTypeName()` change KSP symbols into names of KotlinPoet.",
  "`writeTo(codeGenerator, aggregating = false)` gives the file to KSP, with its source file.",
  "KotlinPoet does not check a body. Compile the new code in a test, and call it."
 ],
 "quiz": [
  {"q": "A processor has `addStatement(\"val b = Box()\")`. In the new file, `Box` is unresolved. What is the correction?",
   "options": ["`addStatement(\"val b = %L()\", \"Box\")`", "Add `import` to the format string", "`addStatement(\"val b = %T()\", boxClassName)`", "`addStatement(\"val b = %N()\", \"Box\")`"],
   "answer": 2,
   "why": "Only `%T` tells the file that it uses a type, so only `%T` adds the import. `%L` and `%N` write the word and nothing more."},
  {"q": "The new file must have the text `Costs $5` between quotes. Which placeholder do you use?",
   "options": ["`%S`", "`%L`", "`%N`", "`%T`"],
   "answer": 0,
   "why": "`%S` writes the quotes and makes the dollar sign safe. `%L` writes the text as it is, with no quotes."},
  {"q": "`param.type.toTypeName()` is `String?`. What gives `copy(nullable = true)`?",
   "options": ["`String??`", "An error", "`String`", "`String?`"],
   "answer": 3,
   "why": "The mark is a property of the type and not a sign in a text. So a second time changes nothing. The template wrote `String??`."},
  {"q": "KotlinPoet writes `public fun build(): Lamp = Lamp(name = bulbs)`. What occurs?",
   "options": ["KotlinPoet throws an exception", "The compiler reports the type error", "KSP reports an error with the line of `Lamp`", "The builder works, with a wrong name"],
   "answer": 1,
   "why": "The body is only a text for KotlinPoet, and KSP does not read the new body. The compiler knows that `bulbs` is not a `String`."},
  {"q": "A parameter has the type `List<*>`. Your own `typeText` calls `it.type!!` for each argument. What occurs?",
   "options": ["It prints `List<Any>`", "It prints `List`", "It throws an exception", "It prints `List<*>`"],
   "answer": 2,
   "why": "A star has no type, so `it.type` is `null`. Look at `variance` first. `toTypeName()` of KotlinPoet does this for you.",
   "from": "ksp-03"}
 ],
 "flashcards": [
  {"front": "Which four things does a text template forget?", "back": "The import, the outer class of a nested class, the backticks, and a mark that is there already."},
  {"front": "What is a spec?", "back": "An object that describes one piece of code, for example a class or a function."},
  {"front": "What does `%T` do that `%L` does not?", "back": "It adds the import of the type to the file."},
  {"front": "What does `%N` write for the name `in`?", "back": "The name with backticks."},
  {"front": "Which function makes a `TypeName` from a `KSTypeReference`?", "back": "`toTypeName()`. It calls `resolve()`."},
  {"front": "What does `addOriginatingKSFile` say?", "back": "Which source file the new class comes from. `writeTo` makes the `Dependencies` from it."},
  {"front": "Does KotlinPoet check the body of a function?", "back": "No. Only the compiler does."}
 ],
 "terms": [
  {"term": "Builder", "plain": "A class that collects values one by one, and makes the object at the end."},
  {"term": "Spec", "plain": "An object of KotlinPoet that describes one piece of code."},
  {"term": "Format string", "plain": "A text with places that the library fills."},
  {"term": "Placeholder", "plain": "One such place, for example `%T` for a type."},
  {"term": "Backticks", "plain": "The signs around a name that is also a word of the language, for example `` `in` ``."},
  {"term": "Originating file", "plain": "The source file that a new file comes from."},
  {"term": "Nested class", "plain": "A class in a different class. Its name from outside has two parts: `Kitchen.Drawer`."}
 ],
 "explain_back": {
  "prompt": "A colleague says: \"The new file is only text. I do not need a library to write text.\" Answer in your own words. Use a type from a different package and a property with the name `in`.",
  "answer": "It is text, but the Kotlin compiler reads it with all its rules. If my class uses a type from a different package, the new file needs an import. A template does not know that. A property named in needs backticks. With KotlinPoet I say what each value is: this is a type, this is a name. Then the library knows which rule to use. It writes the import and the backticks. But it does not check if the code is what I want. So my test also compiles the new code and calls it."
 },
 "deeper": {
  "minutes": 4,
  "body": "`PlaceholderDemo` also shows two more placeholders:\n\n| Placeholder | For | Result |\n|---|---|---|\n| `%P` | a Kotlin template | the `$name` stays a template in the new code |\n| `%M` | a function of a package | its name, and the import |\n\nWhat if two types have the same short name? The demo puts `move.van.Box` and `storage.Box` into one file. KotlinPoet gave each one a second name:\n\n```kotlin solo\nimport move.van.Box as VanBox\nimport storage.Box as StorageBox\n```\n\nA class with a type parameter, for example `Shelf<T>`, needs one more object: a `TypeParameterResolver`. You give it to `toTypeName()`. Not tested on the test Mac. Source: the page on KSP in the KotlinPoet documentation.\n\nFor Java processors, there is JavaPoet, with the signs `$T`, `$N`, `$S` and `$L`. The first version, from Square, is \"deprecated\" since 2020-10-10. Its page names the version from Palantir, `com.palantir.javapoet`. Not tested here, because the lab does not have it. Source: the README files of the two projects."
 },
 "sources": [
  {"title": "KotlinPoet documentation", "url": PDOC},
  {"title": "KotlinPoet: use with KSP", "url": PDOC + "interop-ksp/"},
  {"title": "JavaPoet from Square", "url": "https://github.com/square/javapoet"},
  {"title": "JavaPoet from Palantir", "url": "https://github.com/palantir/javapoet"}
 ]
}

# the stage: the lesson in steps, at the top of the page (brief/gen/ksp04_stage.py)
from ksp04_stage import STAGE
L["stage"] = STAGE
save(L, 6)
