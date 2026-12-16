"""Lesson ksp-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/ksp-03.py

Each output and each message in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5, Kotlin 2.4.21, KSP 2.3.14, Gradle 9.8.2 with --offline). The runs are listed in brief/retrofit/ksp-03.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, flow, sequence

UNIT = "l03"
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

# ------------------------------------------------------------------ part 1
S0 = """Start at the file, and go down: KSP gives you your code as a tree of declarations.

A declaration is a thing that you gave a name. A file holds classes, and a class holds properties and functions. Each one has its own type in KSP:

| In the code | In KSP | In `javac` |
|---|---|---|
| file | `KSFile` | no type: you get the classes |
| class | `KSClassDeclaration` | `TypeElement` |
| property or field | `KSPropertyDeclaration` | `VariableElement` |
| function or constructor | `KSFunctionDeclaration` | `ExecutableElement` |
| parameter | `KSValueParameter` | `VariableElement` |

`TreeDemo` prints this tree for a small file. On """ + MACHINE + """, the part for `Mirror` was:

```text
  class Mirror  kind=CLASS  modifiers=[]  origin=KOTLIN
    property widthCm: Int
    property heightCm: Int
    property glass: String
    function areaCm2(): Int  origin=KOTLIN
      property area: Int
    function <init>(widthCm: Int, heightCm: Int, glass: String): Mirror  origin=KOTLIN
```

Read three things in it:

- The constructor is a function with the name `<init>`. `primaryConstructor` gives you the same function at once.
- `val area` in the body is a declaration, so it is in the tree. The calculation `widthCm * heightCm` is an expression, so it is not.
- `modifiers=[]` has only the words that are in the source. `Mirror` is public, but nobody wrote that word.

A data class has more functions. `Plant` also shows `component1` to `component3` and `copy`, with `origin=SYNTHETIC`. Nobody wrote them: the compiler adds them.

`javac` does the same for a Java record. `TreeDemoJava` shows `toString`, `hashCode` and `equals` for `Plant`. But it does not show the local variable `area`.

Next action: run the box below, and find `property area`."""
L0 = "A tree of declarations. The file Rooms.kt holds the class Mirror. The class holds the property widthCm and the function areaCm2. The function holds the local value area. The calculation widthCm times heightCm is not in the tree."
def tree(wide):
    s = Svg(700 if wide else 340, 5 * 48 + 8, L0)
    x0, step, w = (130, 60, 260) if wide else (43, 22, 210)
    items = [(0, "file Rooms.kt", "stone"), (1, "class Mirror", "sky"), (2, "property widthCm", "lilac"), (2, "function areaCm2()", "lilac"), (3, "property area", "acc")]
    for i, (d, t, hue) in enumerate(items):
        x, y = x0 + d * step, 8 + i * 48
        if d:
            px, pi = x0 + (d - 1) * step + 12, {1: 0, 2: 1, 3: 1, 4: 3}[i]
            s.line(px, 8 + pi * 48 + 36, px, y + 18, "ln").line(px, y + 18, x - 5, y + 18, "ln", True)
        s.card(x, y, w if not (not wide and d == 3) else 130, 36, t, hue)
    return s
FIG0 = figure("Each thing with a name is in the tree, also a local value", "A part of the tree for one file. An arrow means: holds this.", tree(True).svg(), tree(False).svg(),
              "From `TreeDemo` on the test Mac. The calculation `widthCm * heightCm` has no place here, because it has no name.")

# ------------------------------------------------------------------ part 2 (the video belongs here: index 1)
CORE = """// the core of typeText: the lab adds the star and the mark for Java types
fun typeText(ref: KSTypeReference): String {
    val type = ref.resolve()
    val name = type.declaration.simpleName.asString()
    val arguments = if (type.arguments.isEmpty()) "" else
        type.arguments.joinToString(", ", "<", ">") { typeText(it.type!!) }
    val mark = if (type.nullability == Nullability.NULLABLE) "?" else ""
    return name + arguments + mark
}"""
JTYPE = """static String typeText(TypeMirror type) {
    if (type instanceof DeclaredType declared) {                  // a class, and possibly its arguments
        String name = declared.asElement().getSimpleName().toString();
        List<? extends TypeMirror> arguments = declared.getTypeArguments();
        if (arguments.isEmpty()) return name;
        return name + arguments.stream().map(ShapeDemoJava::typeText).collect(Collectors.joining(", ", "<", ">"));
    }
    return type.toString();                                       // int and the other primitive types
}"""
S1 = """Resolve the type one time, and make the text from three facts: the name, the arguments and the mark for null.

Why is there work to do? A parameter gives you a `KSTypeReference`. That is the type as you wrote it, and KSP did not look it up. `resolve()` looks it up, and gives a `KSType`. Now KSP knows the class, the type arguments, and if the value can be `null`.

The documentation calls this step "one of the most expensive operations in the KSP API". So KSP does it only when you ask, and you ask one time for each type.

`ShapeDemo` prints some types in three ways. These are five of its eight lines:

```text
parameter                toString()                name only  typeText
Crate.shade              String?                   String     String?
Crate.water              [typealias Litres]        Litres     Litres
Crate.sizes              Map<String, List<Int?>>?  Map        Map<String, List<Int?>>?
Crate.odds               List<*>                   List       List<*>
MovingCrate.label        (String..String?)         String     String!
```

- `toString()` is correct for usual types, so a first test passes. For a type alias and for a Java type, its text is not Kotlin. Use it only in messages.
- The name only loses each `?` and each `<...>`. `shade` can be null, and the label says that it cannot.
- `typeText` is the function of the lab. It is correct in all lines.

A type argument is a type too. So `typeText` calls itself for each one:

""" + pair(JTYPE, CORE) + """

Two cases are for the lab. `List<*>` has an argument with no type, so `it.type` is `null`. And `String!` is a type from Java: Kotlin does not know if it can be null.

The Java version never prints `?`. The types of Java do not say if a value can be `null`.

Next action: run the box below, and look at the second column."""
L1 = "The text Map of String and List of nullable Int, nullable, in three pieces. Map comes from the declaration. The part in angle brackets comes from the arguments, with the same function for each one. The last question mark comes from nullability."
R1 = [("Map", ("declaration.simpleName", "declaration"), "sky"), ("<String, List<Int?>>", ("arguments: typeText for each one", "arguments"), "sky"), ("?", ("nullability: NULLABLE", "nullability"), "acc")]
FIG1 = figure("The text of a type has three pieces", "The type `Map<String, List<Int?>>?`, and where each piece comes from.",
              rows2(L1, ("piece of the text", "comes from"), R1, True), rows2(L1, ("piece of the text", "comes from"), R1, False, xn=(10, 188, 232)),
              "The name only loses the second and the third piece.")

# ------------------------------------------------------------------ part 3
S2 = """Find each value of an annotation by its name, and never by its position.

A value in an annotation is an argument. `@Handling` has three, each with a default:

""" + pair("""public @interface Handling {
    Care care() default Care.NORMAL;                // an enum
    boolean stackable() default true;
    Class<?> packWith() default Object.class;
}""", """annotation class Handling(
    val care: Care = Care.NORMAL,                   // an enum
    val stackable: Boolean = true,
    val packWith: KClass<*> = Any::class,
)""") + """

The bookshelf in `LabelDemo` gives only two of them: `@Handling(care = Care.UPRIGHT, packWith = Lamp::class)`. KSP still gives you a list of three. First come the written ones, in the order of the source. Then come the others, with their defaults.

How do you see the difference? `isDefault()` is `true` for a value that nobody wrote.

""" + pair("""Map<? extends ExecutableElement, ? extends AnnotationValue> written = handling.getElementValues();
var all = processingEnv.getElementUtils().getElementValuesWithDefaults(handling);
all.forEach((argument, value) -> {
    String name = argument.getSimpleName().toString();          // care, packWith, stackable
    boolean isDefault = !written.containsKey(argument);
});""", """fun argument(name: String) = handling.arguments.first { it.name?.asString() == name }

val care = argument("care").value as KSClassDeclaration       // an enum: the declaration of UPRIGHT
val stackable = argument("stackable").value as Boolean        // a Boolean is a Boolean
val packWith = argument("packWith").value as KSType           // a class comes as a type
val isDefault = argument("stackable").isDefault()             // true: nobody wrote it""") + """

`LabelDemo` runs the full processor. Its label for the bookshelf has this line:

```text
const val HANDLING: String = "care=UPRIGHT, stackable=true (default), packWith=Lamp"
```

`LabelDemoJava` prints the three values in the same order, with the same mark.

Look at `packWith`. It comes as a type, and not as a Java class. `Lamp` is a class of this build, so it is not compiled yet.

How do you find the annotation itself? Its short name is `Room`, but a different package can have a `Room` too. The lab compares the short name first, because that needs no `resolve()`. Only if it fits does the lab compare the full name.

Next action: run the box below, and change the note."""
L2 = "Two lists of three values. Left, the order of the declaration: care, stackable, packWith. Right, the list from KSP: care, packWith, and then stackable with its default. The second place has a different value."
def d2(s, x, y, ksp):
    names = ["care", "packWith", "stackable"] if ksp else ["care", "stackable", "packWith"]
    for i, n in enumerate(names):
        s.text(x + 52, y + i * 50 + 25, str(i + 1), "lbl mute")
        s.card(x + 72, y + i * 50, 200, 42, n, "acc" if i == 1 and ksp else "sky", sub=(("written", "written", "default: true")[i] if ksp else ("", "", "")[i]) or None)
A2, B2 = ("In the declaration", lambda s, x, y: d2(s, x, y, False)), ("In the list from KSP", lambda s, x, y: d2(s, x, y, True))
FIG2 = figure("The second value is not the second argument", "The arguments of `@Handling(care = ..., packWith = ...)`.", compare(L2, 146, A2, B2, True), compare(L2, 146, A2, B2, False),
              "The written values come first, and the defaults come after them.")

# ------------------------------------------------------------------ part 4
S3 = """Use the same calls for a Java class, and prepare for three differences.

KSP also reads the Java files of the module. `TreeDemo` has one, `MovingCrate.java`:

```text
  class MovingCrate  kind=CLASS  modifiers=[PUBLIC]  origin=JAVA
    property label: (String..String?)
    function getLabel(): (String..String?)  origin=JAVA
    function <init>(label: (String..String?)): MovingCrate  origin=JAVA
```

| | Kotlin class | Java class |
|---|---|---|
| `origin` | `KOTLIN` | `JAVA` |
| `primaryConstructor` | the first constructor | `null`: Java has no such idea |
| type of a text | `String` or `String?` | `String!` |

So the label of a Java class needs a second way to the constructor:

""" + pair("""List<ExecutableElement> constructors = ElementFilter.constructorsIn(type.getEnclosedElements());
ExecutableElement constructor = constructors.getFirst();      // all constructors are equal in Java""",
"""val constructor = cls.primaryConstructor ?: cls.getConstructors().firstOrNull()""") + """

What is `String!`? Kotlin calls it a platform type. The Java source does not say if `label` can be `null`, and so Kotlin does not know. `nullability` is then `PLATFORM`.

An `int` in Java is a plain `Int`, because it can never be `null`. An `Integer` is `Int!`.

The real build of this lesson has such a class. The KSP task writes `MovingCrateLabel.kt`, with the text `MovingCrate(label: String!, weightGrams: Int)`. It is a Kotlin file about a Java class. The program `MoveMateJava` then reads it with `MovingCrateLabel.SHAPE`.

Next action: run the box below, and open that file."""

# ------------------------------------------------------------------ part 5
S4 = """Use a visitor when you walk through many types of nodes. For one class and its constructor, use plain functions.

A visitor is an object with one function for each type of node: `visitFile`, `visitClassDeclaration`, `visitPropertyDeclaration`. You call `node.accept(visitor, data)`. The node then calls the function that fits its type. So you write no long `when`.

""" + pair("""class TreePrinter extends SimpleElementVisitor14<Void, String> {
    @Override public Void visitType(TypeElement type, String indent) {
        System.out.println(indent + "class " + type.getSimpleName());
        type.getEnclosedElements().forEach(child -> child.accept(this, indent + "  "));
        return null;
    }

    @Override public Void visitVariable(VariableElement field, String indent) {
        System.out.println(indent + "field " + field.getSimpleName() + ": " + field.asType());
        return null;
    }
}""", """inner class TreePrinter : KSVisitorVoid(apiFeatures) {
    override fun visitClassDeclaration(classDeclaration: KSClassDeclaration, data: Unit) {
        line("class ${classDeclaration.simpleName.asString()}")
        classDeclaration.declarations.forEach { it.accept(this, Unit) }
    }

    override fun visitPropertyDeclaration(property: KSPropertyDeclaration, data: Unit) {
        line("property ${property.simpleName.asString()}: ${property.type}")
    }
}""") + """

Does the visitor go to the children? Not by itself. Each function of `KSVisitorVoid` is empty, so a class with no override prints nothing. The line with `declarations.forEach` sends the visitor down. In Java, `SimpleElementVisitor14` is the same. `ElementScanner14` is different: it goes to all children.

Give `apiFeatures` to the constructor. Many examples have `KSVisitorVoid()`. With KSP 2.3.14, the compiler prints this warning for it:

```text
'constructor(): KSVisitorVoid' is deprecated. KSVisitorVoid() is deprecated in favor of KSVisitorVoid(apiFeatures)
```

`TreeDemo` uses a visitor, because it prints five types of nodes. The lab reads one class and its constructor, so it has plain functions.

Next action: do the lab. There you write `typeText` and three more functions."""
P4 = [(("Your code", "Your code"), "stone"), (("Class node", "Node"), "sky"), (("Visitor", "Visitor"), "mint")]
R4 = [("call", 0, 1, ("accept(visitor)", "accept")), ("call", 1, 2, ("visitClassDeclaration(node)", "visitClass...")), ("note", 2, ("prints one line", "prints"), "acc"), ("call", 2, 1, ("accept on each child", "each child"))]
L4 = "A sequence with three parties. Your code calls accept on a class node. The node calls visitClassDeclaration on the visitor. The visitor prints one line. Then the visitor calls accept on each child of the node."
FIG4 = figure("The node picks the function, and the visitor picks the way", "One step of the walk in `TreeDemo`.", sequence(L4, P4, R4, True), sequence(L4, P4, R4, False),
              "Without the last arrow, the walk ends at the class.")

# ------------------------------------------------------------------ the record
KDOC = "https://kotlinlang.org/docs/"
JDOC = "https://docs.oracle.com/en/java/javase/25/docs/api/java.compiler/javax/lang/model/"
L = {
 "id": "ksp-03", "format": 2,
 "title": "Reading declarations, types and annotations",
 "minutes": 60,
 "goal": "By the end, you can read a class in KSP: its properties, its functions and its constructor. You can print a type correctly, read the values of an annotation, and read a Java class of the same module.",
 "before": [{"id": "ksp-02", "idea": "A processor gets its classes from `getSymbolsWithAnnotation`, and writes one new file for each."},
            {"id": "ksp-01", "idea": "KSP shows declarations and types, and never an expression."}],
 "warmup": {
  "q": "A processor prints the type of `val shade: String?`. It takes `ref.resolve().declaration.simpleName`. What is the text?",
  "options": ["`String?`", "`kotlin.String`", "`String`", "`(String..String?)`"],
  "answer": 2,
  "why": "The declaration is the class `String`, and a class has no `?`. The mark is in `nullability` of the type. `ShapeDemo` in part 2 shows this in the column `name only`."
 },
 "sections": [
  {"h": "Your code is a tree of declarations", "body": S0, "figure": FIG0,
   "try": {"title": "Print the tree of a file", "minutes": 5,
    "steps": ["Run the command of the box from the `labs` folder. Find `property area`.",
              "In the source text of the demo, change `val glass: String)` to `val glass: String = \"plain\")`, and remove `data` before `class Plant`. Say which lines change. Run, and undo.",
              "Run the Java twin. What is missing in `areaCm2`?"],
    "code": demo("TreeDemo"),
    "expect": "In step 2, the constructor of `Mirror` gets `(hasDefault)`, with no value. `Plant` loses `component1` to `component3` and `copy`. In step 3, the Java tree has no local variable."}},
  {"h": "Print a type correctly", "body": S1, "figure": FIG1,
   "refs": [{"title": "Kotlin model and type resolution", "url": KDOC + "ksp-kotlin-model.html", "kind": "docs"}],
   "try": {"title": "Print a type in three ways", "minutes": 4,
    "steps": ["Run the command of the box. Find the two lines where `toString()` is not Kotlin.",
              "In the class `Crate`, add the parameter `val spare: Crate?,`. Write down the three texts for it, and run.",
              "Run the Java twin. Look at `sizes`: which mark is missing?"],
    "code": demo("ShapeDemo"),
    "expect": "The two lines are `water` and `label`. For `spare`, the texts are `Crate?`, `Crate` and `Crate?`. In Java, `sizes` is `Map<String, List<Integer>>`, with no `?`."}},
  {"h": "Read the values in an annotation", "body": S2, "figure": FIG2,
   "refs": [{"title": "Java annotation processing to KSP reference", "url": KDOC + "ksp-reference.html", "kind": "docs"},
            {"title": "Elements.getElementValuesWithDefaults", "url": JDOC + "util/Elements.html", "kind": "docs"}],
   "try": {"title": "Change the note on the bookshelf", "minutes": 4,
    "steps": ["Run the command of the box, and read the two labels.",
              "In the source text, change the note to `@Handling(stackable = false)`. Write down the line `HANDLING`, and run.",
              "Remove `@Room(\"study\")`, and run again. Undo the changes."],
    "code": demo("LabelDemo"),
    "expect": "Step 2 gives `care=NORMAL (default), stackable=false, packWith=Any (default)`. After step 3, the label has no line `ROOM`."}},
  {"h": "A Java class in the same module", "body": S3,
   "no_figure": "The part compares two classes with the same three properties. That is a table.",
   "try": {"title": "Label a Java class in the real build", "minutes": 5,
    "steps": ["Run `./gradlew :ksp:app:kspL03Kotlin`. Open `labs/ksp/app/build/generated/ksp/l03/kotlin/workbench/ksp/app/l03/MovingCrateLabel.kt`.",
              "Run the two programs of the box.",
              "In `labs/ksp/app/src/l03/java/workbench/ksp/app/l03/MovingCrate.java`, change `int` to `Integer` in three places. Run step 1 again, and undo the change."],
    "code": app("MoveMate", "MoveMateJava"),
    "expect": "The file has `MovingCrate(label: String!, weightGrams: Int)`. The two programs print the same five labels. After step 3, the label has `weightGrams: Int!`."}},
  {"h": "Walk the tree with a visitor", "body": S4, "figure": FIG4,
   "refs": [{"title": "SimpleElementVisitor14 (Java SE 25)", "url": JDOC + "util/SimpleElementVisitor14.html", "kind": "docs"}]}
 ],
 "analogy": "The helper reads the list on the side of each box: the room, and then each thing with its name. The list does not say how you packed them.\n\nOne line says \"2 l\". The helper opens a book to see what \"l\" is. That takes time, so he does it one time for each word. The word on the box is the `KSTypeReference`. The answer in the book is the `KSType`.\n\nA box from a friend has no word about \"fragile\". The helper does not guess, and writes \"!\" on his card. That is a type from Java.\n\nThe picture breaks in one place. A person forgets which words he looked up. KSP makes a note of each one, because a later build needs it.",
 "in_your_world": "Read one processor of your project, or of a library that you use. Search for `toString()` near a type, and for `arguments[0]` near an annotation. Both work in the first test. A type alias, a Java class or a different order of the values breaks them.\n\nIs the processor slow? Search for `resolve()` in a loop. First use what needs no look-up, for example the short name.",
 "mistake": "The usual mistake is the name only: `type.declaration.simpleName`. It is correct for `String` and `Int`, and for all classes in the first test.\n\nThen a class has `shade: String?`. The new code has `String`, and the first lamp with no shade stops the program. Make the text from three facts: name, arguments, mark.",
 "compare": {
  "title": "Read a type in javac and in KSP",
  "java": {"title": "ShapeDemoJava.java", "src": JTYPE},
  "kotlin": {"title": "LabelProcessor.kt", "src": sol("LabelProcessor", "fun typeText", "return name + arguments + mark") + "\n}"},
  "note": "The two functions have the same form: the name, and then the same function for each argument.\n\n`javac` gives you a type that is looked up. In KSP, you ask for it with `resolve()`.\n\nThe Kotlin version has three more cases, because Kotlin has more to say. `out` and `in` are in the type argument. `?` and `!` are the marks for `null`, and Java has no such marks."
 },
 "worked": {
  "title": "Print Map<String, List<Int?>>? by hand",
  "steps": [
   {"say": "Start on the outside. Resolve the type one time, and read its three facts.",
    "code": "val type = ref.resolve()\ntype.declaration.simpleName.asString()   // \"Map\"\ntype.arguments                           // String, List<Int?>\ntype.nullability                         // NULLABLE", "lang": "kotlin",
    "alt_code": "DeclaredType type = (DeclaredType) parameter.asType();   // it is looked up already\ntype.asElement().getSimpleName();                        // Map\ntype.getTypeArguments();                                 // String, List<Integer>\n// Java has no fact about null", "alt_lang": "java"},
   {"say": "Call the same function for each argument. `String` has no arguments and no mark. `List` has one argument, so the function goes down again and gets `Int?`.",
    "code": "typeText(stringRef)   // \"String\"\ntypeText(listRef)     // \"List<Int?>\"", "lang": "kotlin",
    "alt_code": "typeText(stringMirror)   // \"String\"\ntypeText(listMirror)     // \"List<Integer>\"", "alt_lang": "java"},
   {"say": "Put the pieces together: the name, the arguments in `<` and `>`, and the mark of the outer type.",
    "code": "\"Map\" + \"<String, List<Int?>>\" + \"?\"", "lang": "kotlin",
    "alt_code": "\"Map\" + \"<String, List<Integer>>\"", "alt_lang": "java"},
   {"say": "Count the calls of `resolve()`: four, for `Map`, `String`, `List` and `Int`. `ShapeDemo` prints this type as `Crate.sizes`, and its last column has the same text.",
    "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "The label processor: types and notes",
  "minutes": 20,
  "files": ["labs/ksp/src/main/kotlin/workbench/ksp/l03/LabelProcessor.kt", "labs/ksp/annotations/src/main/kotlin/workbench/ksp/annotations/l03/Handling.kt", "labs/ksp/app/src/l03/kotlin/workbench/ksp/app/l03/MoveMate.kt"],
  "run": "./gradlew :ksp:test --tests 'workbench.ksp.l03.*'",
  "steps": [
   "Run the tests from the `labs` folder. One of five passes: the check for an object is given. Your work is the last four functions in `LabelProcessor.kt`.",
   "Write `typeText`. Use `*` for `Variance.STAR`. The marks are `?` for `NULLABLE`, `!` for `PLATFORM`, and nothing for `NOT_NULL`.",
   "Write `shapeOf`. Add ` = ...` if `hasDefault` is true, and `@Fragile ` before a parameter with that note.",
   "Write `roomOf` and `handlingOf`. Find each argument by its name. Run the tests: all five pass.",
   "Run `./gradlew :ksp:app:demo -Pmain=workbench.ksp.app.l03.MoveMateKt -Pmine=l03`. Your processor writes five labels in a real build."
  ],
  "hints": [
   "A type argument has `variance` and `type`. For each variance but the star, call `typeText(arg.type!!)`. Put `out ` before it for `COVARIANT`, and `in ` for `CONTRAVARIANT`.",
   "`getConstructors()` and `isDefault()` are extension functions in the package `com.google.devtools.ksp`.",
   "For `care`, use `(care.value as KSClassDeclaration).simpleName.asString()`. For `packWith`, use `(packWith.value as KSType).declaration.simpleName.asString()`."
  ],
  "done_when": "All five tests in `LabelProcessorTest` pass, and step 5 prints five labels."
 },
 "drill": {
  "title": "Print a type from memory",
  "minutes": 6,
  "prompt": "Close this page. Write `typeText(ref: KSTypeReference): String` with all cases: the star, `out`, `in`, and the three marks. Then write it for a `TypeMirror` in Java. Say why the Java version has no `?` for null.",
  "answer": {"lang": "kotlin", "src": sol("LabelProcessor", "fun typeText", "return name + arguments + mark") + "\n}",
             "alt": {"lang": "java", "src": jv("ShapeDemoJava", "static String typeText", "return type.toString();") + "\n}\n// No mark for null: the types of Java do not have that fact. A ? here is the star of Java."}}
 },
 "recap": [
  "KSP gives a tree of declarations. A local value is in it, and an expression is not.",
  "`KSTypeReference` is the type as written. `resolve()` gives the `KSType`, and it costs time.",
  "Make the text of a type from the name, the arguments and the mark. `toString()` is for messages.",
  "Find the values of an annotation by name. The written ones come first, and `isDefault()` marks the others.",
  "A Java class has no primary constructor, and its types have the mark `!`.",
  "A visitor goes only to the children that you send it to."
 ],
 "quiz": [
  {"q": "A label shows `[typealias Litres]` for the parameter `water: Litres`. What did the processor do?",
   "options": ["It called `resolve()` two times", "It put the `toString()` of the type into the text", "It used the name of the declaration", "It found a type alias that has no type"],
   "answer": 1,
   "why": "`toString()` of a reference is for messages, and its text for an alias is not Kotlin. The name of the declaration gives `Litres`."},
  {"q": "The source has `@Handling(packWith = Lamp::class)`. What is `handling.arguments[0]`?",
   "options": ["`care`, with its default", "`packWith`", "`stackable`, with its default", "Nothing: the list is empty"],
   "answer": 1,
   "why": "The written values come first, and then the defaults. In the declaration, `care` is the first one. So find the value by its name."},
  {"q": "`cls.primaryConstructor` is `null`, and the class has a constructor with two parameters. What is the likely cause?",
   "options": ["The class is a data class", "The constructor is private", "KSP needs `resolve()` first", "The class is a Java class"],
   "answer": 3,
   "why": "In Java, all constructors are equal, so KSP names no primary one. `getConstructors()` finds them. A Kotlin class with a `constructor` only in its body also has no primary one."},
  {"q": "A visitor has only `visitPropertyDeclaration`. You call `file.accept(visitor, Unit)`. The file has one class with three properties. What does it print?",
   "options": ["Nothing", "Three properties", "The class and three properties", "An error: `visitFile` is missing"],
   "answer": 0,
   "why": "`visitFile` of `KSVisitorVoid` is empty, so the walk ends at the file. You must send the visitor to the children, at the file and at the class."},
  {"q": "The label processor also has to handle `@Label object Truck`. It calls `logger.error(message, symbol)` and continues. What occurs?",
   "options": ["The message has the line of the annotation", "Only `Truck` gets no label, and the build passes", "The build fails, with the file and the line of `object Truck`", "The processor stops at once"],
   "answer": 2,
   "why": "`logger.error` makes the build fail, but the processor continues with the next class. The symbol gives the file and the line of the declaration.",
   "from": "ksp-02"}
 ],
 "flashcards": [
  {"front": "What is the difference between `KSTypeReference` and `KSType`?", "back": "The reference is the type as you wrote it. The `KSType` is the result of `resolve()`."},
  {"front": "Which three pieces make the text of a type?", "back": "The name of the declaration, the type arguments, and the mark for null."},
  {"front": "What does `String!` say?", "back": "A type from Java. Kotlin does not know if the value can be null."},
  {"front": "In which order does KSP list the arguments of an annotation?", "back": "The written ones in their order, and then the defaults."},
  {"front": "How does the value of an enum argument come?", "back": "As a `KSClassDeclaration`: the declaration of the entry."},
  {"front": "How do you get the constructor of a Java class?", "back": "With `getConstructors()`, because `primaryConstructor` is null."},
  {"front": "Does `KSVisitorVoid` go to the children?", "back": "No. Call `accept` on each child yourself."}
 ],
 "terms": [
  {"term": "Declaration", "plain": "A thing with a name in your code: a class, a function, a property, a parameter."},
  {"term": "Type reference", "plain": "A type as it is written in the source, before KSP looks it up."},
  {"term": "Resolve", "plain": "To look up which type a written name means."},
  {"term": "Type argument", "plain": "A type in `<` and `>`, for example `String` in `List<String>`."},
  {"term": "Platform type", "plain": "A type from Java. Kotlin does not know if it can be null, and writes `!`."},
  {"term": "Type alias", "plain": "A second name for a type, for example `typealias Litres = Double`."},
  {"term": "Visitor", "plain": "An object with one function for each type of node in a tree."}
 ],
 "explain_back": {
  "prompt": "A colleague asks: \"The type is in the file. Why can I not print it as it is?\" Explain it in your own words. Use the type `Map<String, List<Int?>>?` and a class from Java.",
  "answer": "KSP gives me the type as written, and it did not look it up. Its toString is for messages. It is correct for many types, but for an alias or a Java type it is not Kotlin. With resolve I get the facts: the class Map, two arguments, and that it can be null. A type argument is also a type, so I use the same function for String and for List, and again for Int. Then I put the name, the arguments and the mark together. A String from Java gets an exclamation mark, because Java does not say if it can be null."
 },
 "deeper": {
  "minutes": 4,
  "body": "Run `./gradlew :ksp:demo -Pmain=workbench.ksp.l03.demo.FactsDemoKt`. It shows calls that look alike:\n\n| Call | What it gives |\n|---|---|\n| `getDeclaredProperties()` | only the properties of the class itself |\n| `getAllProperties()` | also the properties of its superclass |\n| `(ref.element as? KSClassifierReference)?.referencedName()` | the written name, with no `resolve()` |\n| `simpleName` of the class `Kitchen.Drawer` | only `Drawer` |\n| `any.isAssignableFrom(string)` | `true`: an `Any` can hold a `String` |\n\nIn `javac`, the same question has the two types in the other order:\n\n" + pair("boolean fits = types.isAssignable(string, any);     // can the first one go into the second one?", "val fits = any.isAssignableFrom(string)            // can the second one go into the first one?") + "\n\nAnd `==` also looks at the mark: `String` and `String?` are not equal.\n\n`FactsDemoJava` is the twin for `javac`.\n\nThere is a shorter call for annotations: `getAnnotationsByType(Room::class)`. It gives an object of the annotation, and it worked for `@Room`. For `packWith`, it gave `KSTypeNotPresentException`, because the class is not compiled yet. `javac` gives a `MirroredTypeException` for the same question."
 },
 "sources": [
  {"title": "Kotlin model and type resolution (Kotlin documentation)", "url": KDOC + "ksp-kotlin-model.html"},
  {"title": "Java annotation processing to KSP reference (Kotlin documentation)", "url": KDOC + "ksp-reference.html"},
  {"title": "TypeMirror (Java SE 25)", "url": JDOC + "type/TypeMirror.html"}
 ]
}

# the stage: the lesson in steps, at the top of the page (brief/gen/ksp03_stage.py)
from ksp03_stage import STAGE
L["stage"] = STAGE
save(L, 6)
