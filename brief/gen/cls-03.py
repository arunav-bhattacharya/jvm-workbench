"""Lesson cls-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cls-03.py

Each number and each output in this lesson comes from a run of a lab demo, or of javap on its class file, on the test Mac
(Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21). The runs, the sources and the choice of each figure are in
brief/retrofit/cls-03.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure, sequence, tw

UNIT = "l03"
SRC = "labs/bytecode/src"
P = f"java/workbench/bytecode/{UNIT}"
K = f"kotlin/workbench/bytecode/{UNIT}"
read = lambda p: (ROOT / p).read_text()
run = lambda cls, args="": f"./gradlew -q :bytecode:demo -Pmain=workbench.bytecode.{UNIT}.{cls}{' -Pargs=' + args if args else ''} --offline"
def demo(name):
    """A Java demo Foo.java and its Kotlin twin Foo.kt (class FooKt), read from the lab files."""
    d = {"lang": "java", "title": f"{name}.java", "src": read(f"{SRC}/demo/{P}/{name}.java"), "run": run(name), "file": f"{SRC}/demo/{P}/{name}.java"}
    d["alt"] = {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{SRC}/demo/{K}/{name}.kt"), "run": run(name + "Kt"), "file": f"{SRC}/demo/{K}/{name}.kt"}
    return d
def cut(path, first, last):
    """The lines of a lab file from the line that contains `first` to the next line that contains `last`, with no indent."""
    rows = read(f"{SRC}/{path}").splitlines()
    a = next(i for i, r in enumerate(rows) if first in r)
    b = next(i for i, r in enumerate(rows) if i >= a and last in r)
    return textwrap.dedent("\n".join(rows[a:b + 1]))
def jv(name, first, last): return cut(f"demo/{P}/{name}.java", first, last)
def kt(name, first, last): return cut(f"demo/{K}/{name}.kt", first, last)
def pair(java, kotlin):
    """A Java fence and its Kotlin twin, side by side, as the validator expects."""
    return f"```java\n{java}\n```\n\n```kotlin\n{kotlin}\n```"
def save(L, video_min=0.0):
    """Write the record, and print the time estimate: read time, boxes, task, questions, drill, video."""
    words = sum(len(re.sub(r"```.*?```", " ", s["body"], flags=re.S).split()) for s in L["sections"])
    m = words / 130 + sum(s["try"]["minutes"] for s in L["sections"] if "try" in s) + 3 * len(L["lab"]["steps"]) + 6 + L["drill"]["minutes"] + video_min
    out = ROOT / f"content/lessons/{L['id']}.json"
    out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
    print(out, f"{words} words, estimate {m:.0f} min, record says {L['minutes']}")

def bash(*lines): return {"lang": "bash", "title": "terminal", "src": "\n".join(lines), "run": ""}
CLS = lambda name, lang="java": f"bytecode/build/classes/{lang}/demo/workbench/bytecode/l03/{name}.class"

API = "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/"
PKG = API + "invoke/package-summary.html"
LMF = API + "invoke/LambdaMetafactory.html"
OBM = API + "runtime/ObjectMethods.html"
JEP = "https://openjdk.org/jeps/280"
KT20 = "https://kotlinlang.org/docs/whatsnew20.html"

# ------------------------------------------------------------------ part 1 (the video is at this index)
S0 = """Use a lambda without fear of a search at each call. The JVM asks one time what a lambda line must do, and then it keeps the answer.

The theatre delays its light cues. `delay(5)` gives a function that adds 5 seconds to the time of a cue:

""" + pair(jv("FirstUseDemo", "static IntUnaryOperator delay", "static IntUnaryOperator early"), kt("FirstUseDemo", "    fun delay", "    fun early")) + """

Each of these lines becomes the instruction `invokedynamic`. The other call instructions name a method of a class. This one names only three things: a name, a type, and a bootstrap method. A bootstrap method is library code that finds the target of the call.

This is what occurs at the first run of the line:

1. The JVM calls the bootstrap method. For a lambda, it is `LambdaMetafactory.metafactory` in the JDK.
2. The bootstrap method gives back a `CallSite`. It is an object that holds the target.
3. The JVM links the instruction to this call site, and calls the target.

The target is a method handle: a reference to a method, with its exact types. At the second run, the JVM calls the target directly.

`FirstUseDemo` runs the two lines three times, and prints each class that the JDK makes for them. On the test Mac:

```text
run 1
  load FirstUseDemo$$Lambda
  delay: 772.917 microseconds, 90 -> 91
  load FirstUseDemo$$Lambda
  early: 90 -> 89
run 2
  delay: 1.167 microseconds, 90 -> 92
  early: 90 -> 88
run 3
  delay: 0.5 microseconds, 90 -> 93
  early: 90 -> 87
```

There are two lines of source, and two classes. Each line links only for itself. The first run of `delay` took 770 to 930 microseconds in three runs of the demo, and the second took about one. The first time also has the start of the lambda code of the JDK in it. Your numbers will be different.

"One time" has one exception. When several threads do the first run together, the bootstrap method can run in each of them. The JVM then keeps one answer. Not measured on the test Mac. Source: the documentation of `java.lang.invoke`.

Next action: run the box below, and count the `load` lines."""
L0 = ("Two runs of the line delay. At run 1, your code goes to the JVM, and the JVM asks LambdaMetafactory for a target. It gets a CallSite, links the line, and gives an object to your code. "
      "At run 2, your code goes to the JVM. The link is there, so the JVM gives an object and asks nobody.")
PA0 = [("Your code", "sky"), ("JVM", "stone"), (("LambdaMetafactory", "Factory"), "lilac")]
R0 = [("call", 0, 1, "run 1: delay(1)"), ("call", 1, 2, ("make a target", "target?")), ("reply", 2, 1, ("a CallSite", "CallSite")), ("note", 1, "links the line", "stone"),
      ("reply", 1, 0, "an object"), ("call", 0, 1, "run 2: delay(2)"), ("note", 1, ("the link is there", "link is there"), "acc"), ("reply", 1, 0, "an object")]
FIG0 = figure("At the second run, the JVM asks nobody: the line has its link",
              "Two runs of one lambda line, from the top to the bottom.",
              sequence(L0, PA0, R0), sequence(L0, PA0, R0, wide=False),
              "The order is from the documentation of `java.lang.invoke`. `FirstUseDemo` on the test Mac made one class for the line, at run 1: JDK 25.0.5.")

# ------------------------------------------------------------------ part 2
S1 = """To find your lambda in a class file, look for two things: a private method with its body, and an `invokedynamic` in its place.

`javap` shows the two for `delay` in `IndyTour`:

```text
static IntUnaryOperator delay(int);
   0: iload_0
   1: invokedynamic #11,  0   // InvokeDynamic #1:applyAsInt:(I)Ljava/util/function/IntUnaryOperator;
   6: areturn

private static int lambda$delay$0(int, int);
   0: iload_1
   1: iload_0
   2: iadd
   3: ireturn
```

The body method has two parameters, and your lambda has one. The first is `extra`. To capture a value is to store it inside the lambda, from the code around it. A captured value always comes first.

Now read the type in the instruction: `(I)IntUnaryOperator`. It is not the type of your lambda. It says what the instruction takes from the operand stack and what it puts there: take an `int`, and give an operator.

The table at the end of `javap -v` has the rest. These are the three arguments for the bootstrap method:

```text
1: ... LambdaMetafactory.metafactory
     (I)I                                  the method of the interface
     ... IndyTour.lambda$delay$0:(II)I     the body
     (I)I                                  the types of this lambda
```

With them, the JDK makes a class at the first run. On the test Mac, its name was `IndyTour$$Lambda/0x0000400000010210`. It is a hidden class: no class loader can find it by its name. `Class.forName` with this name gave `ClassNotFoundException`. The class belongs to the nest of `IndyTour`, so it can call the private body.

This is why a lambda has no class file of its own. You find no `IndyTour$1.class` in the build folder.

Kotlin does the same since 2.0. Its body method has the name `delay$lambda$0`, and its interface is `Function1`. There is one difference. For `val ref: (Int, Int) -> Int = ::addSeconds`, `kotlinc` 2.4.21 wrote a normal class file, `IndyTourKt$main$ref$1.class`.

Next action: run the two commands of the box, and write the type of each `invokedynamic`."""
L1 = ("The lambda s plus extra in two parts. The compiler makes a private method lambda$delay$0 with the body, and an invokedynamic instruction in the place of the lambda. "
      "At the first run, the instruction gets a hidden class from the JDK. The hidden class calls the body.")
def parts(wide):
    if wide:
        s = Svg(700, 196, L1)
        s.text(90, 20, "your source", "cap"); s.text(330, 20, "in the class file", "cap"); s.text(590, 20, "made at the first run", "cap")
        s.card(10, 88, 160, 44, "s -> s + extra", "sky")
        s.card(235, 36, 190, 54, "invokedynamic", "stone", sub="extra in, object out")
        s.card(235, 130, 190, 54, "lambda$delay$0", "peach", sub="private: the body")
        s.card(500, 36, 180, 54, "IndyTour$$Lambda", "acc", sub="a hidden class")
        s.line(174, 104, 230, 72, "ln", True); s.line(174, 116, 230, 148, "ln", True)
        s.line(429, 63, 495, 63, "ln", True); s.text(462, 54, "links", "cap sm")
        s.line(560, 94, 430, 152, "ln", True); s.text(532, 138, "calls", "cap sm")
        return s.svg()
    s = Svg(340, 282, L1)
    s.card(90, 8, 160, 40, "s -> s + extra", "sky", sub="your source")
    s.card(10, 98, 152, 50, "invokedynamic", "stone", sub="takes extra")
    s.card(178, 98, 152, 50, "lambda$delay$0", "peach", sub="private: the body")
    s.card(10, 222, 168, 50, "IndyTour$$Lambda", "acc", sub="a hidden class")
    s.line(140, 52, 90, 93, "ln", True); s.line(200, 52, 250, 93, "ln", True)
    s.line(86, 152, 86, 217, "ln", True); s.text(96, 190, "links", "cap sm", "start")
    s.line(182, 240, 254, 153, "ln", True); s.text(240, 206, "calls", "cap sm", "start")
    return s.svg()
FIG1 = figure("The class file has the body and the instruction, and the JDK makes the class",
              "One lambda: what the compiler wrote, and what comes at the first run.",
              parts(True), parts(False),
              "From `IndyTour` and `javap -c -p` on the test Mac: JDK 25.0.5.")

# ------------------------------------------------------------------ part 3
S2 = """Look at what a lambda captures before you put it in a hot loop. A lambda that captures nothing is one object for ever. A lambda that captures gets a new object each time the line runs.

`CaptureCostDemo` has one lambda of each kind:

""" + pair(jv("CaptureCostDemo", "static IntUnaryOperator plusFive", "static IntUnaryOperator delay"), kt("CaptureCostDemo", "    fun plusFive", "    fun delay")) + """

It runs each line 1,000,000 times, and counts the memory that its thread asks for. On the test Mac, in each of three runs:

| The line | Bytes for each run of the line |
|---|---|
| `s -> s + 5`, captures nothing | 0 |
| `s -> s + extra`, captures one `int` | 16 |

Kotlin gave the same two numbers. And a call of a finished lambda gives no new object. With one `delay(5)`, 1,000,000 calls of `applyAsInt` asked for 0 bytes.

So the cost is at the place where you write the lambda, and not at the place that calls it. 16 bytes are little. Change code for this only when a profile shows it.

The demo keeps each object in a shared field. Without that, the JIT compiler can remove an object that nobody else sees. The lesson on allocation shows this.

A lambda captures more than you see. When its body reads a field, it reads the field through `this`. So it captures `this`, the full object. As long as the lambda lives, the garbage collector keeps that object. The worked example below finds such a lambda with `javap`, and repairs it.

Do not write code that compares two lambdas with `==`. On the test Mac, `greeter() == greeter()` was `true` for a lambda that captures nothing. The documentation of `LambdaMetafactory` gives no promise for this. It says that the identity of such an object is not predictable.

In Kotlin, `list.forEach { ... }` makes no lambda object at all. `forEach` is an `inline` function, and the compiler copies the body into your loop.

Next action: run the box below, and say the number of bytes before you change the line."""
L2 = ("Each lambda line runs three times. With s plus 5, the three runs give one shared object. With s plus extra, the three runs give three objects of one class.")
def objs(many):
    def draw(s, x, y):
        for i in range(3):
            yy = y + i * 44
            s.card(x + 18, yy, 92, 34, f"run {i + 1}", "sky")
            if many:
                s.card(x + 188, yy, 112, 34, f"extra = {i + 1}", "acc" if i == 1 else "lilac")
                s.line(x + 114, yy + 17, x + 183, yy + 17, "ln", True)
            else:
                s.line(x + 114, yy + 17, x + 183, y + 61 + (i - 1) * 9, "ln", True)
        if not many:
            s.card(x + 188, y + 38, 112, 46, "one object", "lilac", sub="shared")
    return draw
FIG2 = figure("A captured value gives each run of the line its own object",
              "One lambda line that runs three times.",
              compare(L2, 126, ("s -> s + 5: 0 bytes", objs(False)), ("s -> s + extra: 16 bytes", objs(True))),
              compare(L2, 126, ("s -> s + 5: 0 bytes", objs(False)), ("s -> s + extra: 16 bytes", objs(True)), wide=False),
              "The bytes are for each run of the line, from `CaptureCostDemo` on the test Mac: JDK 25.0.5. The three objects have one class.")

# ------------------------------------------------------------------ part 4
S3 = """Write a short text with `+`, and do not replace it with a `StringBuilder` by hand. One `+` expression becomes one `invokedynamic`, and the JDK chooses how to join the parts.

This is the line of the light desk:

""" + pair(jv("CueRunnerDemo", "void fire", "void fire"), kt("CueRunnerDemo", "    fun fire", "    fun fire")) + """

`javac` writes it as follows:

```text
3: aload_1
4: iload_2
5: invokedynamic #13,  0   // InvokeDynamic #0:makeConcatWithConstants:(Ljava/lang/String;I)Ljava/lang/String;
```

The values go on the operand stack, and the type names them: a `String` and an `int`. The fixed parts of the text are in an argument for the bootstrap method. This argument is the recipe:

```text
0: ... StringConcatFactory.makeConcatWithConstants
     \\u0001 at \\u0001 s
```

Each `\\u0001` is a slot for one value. The recipe of the Kotlin template is the same text.

Older class files do not have this. `javac --release 8` writes a chain for the same kind of line: a new `StringBuilder`, one `append` for each part, and `toString`. The same is true for `kotlinc` with no `-jvm-target`, because its default is Java 8. `StringConcatFactory` is in the JDK since version 9.

What is the gain? The recipe says what the text is, and not how to make it. A new JDK can find a faster way, and your old class file uses it with no new compilation. This is the aim that JEP 280 gives.

A loop is a different case. This line runs one `invokedynamic` in each turn, and each turn copies the full text again:

```java solo
for (String name : names) line = line + name + ", ";
```

For such a loop, use a `StringBuilder`, `String.join` or `joinToString`. No compiler joins the turns for you.

Next action: compile one file for Java 8 with the box below, and compare the two outputs."""
L3 = ("The recipe of the text thunder at 95 s. It has a slot, the text at, a second slot, and the text s. The value thunder goes to the first slot, and 95 goes to the second. The result is thunder at 95 s.")
def recipe(wide):
    W = 700 if wide else 340
    s = Svg(W, 196, L3)
    ps = [("\\u0001", 110, "butter", "thunder"), ("at", 60, "stone", None), ("\\u0001", 110, "butter", "95"), ("s", 50, "stone", None)] if wide else \
         [("\\u0001", 92, "butter", "thunder"), ("at", 44, "stone", None), ("\\u0001", 92, "butter", "95"), ("s", 38, "stone", None)]
    g = 14 if wide else 10
    tot = sum(p[1] for p in ps) + g * 3
    x = (W - tot) / 2
    for t, w, hue, v in ps:
        s.card(x, 76, w, 38, t, hue)
        if v:
            s.card(x, 8, w, 34, v, "sky")
            s.line(x + w / 2, 46, x + w / 2, 71, "ln", True)
        x += w + g
    s.line(W / 2, 118, W / 2, 147, "ln", True)
    s.card(W / 2 - 80, 152, 160, 36, "thunder at 95 s", "acc")
    return s.svg()
FIG3 = figure("The recipe has a slot for each value and the fixed text between them",
              "The text of one light cue: the values, the recipe and the result.",
              recipe(True), recipe(False),
              "The recipe is from `javap -v`, and the result is from `CueRunnerDemo`, on the test Mac: JDK 25.0.5.")

# ------------------------------------------------------------------ part 5
S4 = """When you look for `toString` of a record in the bytecode, you find almost nothing. The record gives the JDK a description of itself, and the JDK makes the method.

This is the full method for `record Cue(String name, int seconds)`:

```text
public final java.lang.String toString();
   0: aload_0
   1: invokedynamic #17,  0   // InvokeDynamic #0:toString:(Lworkbench/bytecode/l03/IndyTour$Cue;)Ljava/lang/String;
   6: areturn
```

`hashCode` and `equals` have the same form, and the three use one entry of the bootstrap table. `ObjectMethods.bootstrap` gets the class, the text `name;seconds`, and a method handle for each field.

A Kotlin `data class` goes the other way. `kotlinc` writes the methods itself. In `KCue`, `toString` reads the two fields and joins them with a recipe: `KCue(name=\\u0001, seconds=\\u0001)`. `hashCode` is normal bytecode: a multiply by 31 and an add. So it has no `invokedynamic`.

The results look the same: `Cue[name=thunder, seconds=90]` and `KCue(name=thunder, seconds=90)`. The difference is where the code is. For a record, it is in the JDK that runs your program. For a data class, it is in your class file.

A `switch` over types is the third place where `javac` uses this instruction:

""" + pair(jv("SwitchDemo", "static String say", "    }") + "\n}", kt("SwitchDemo", "fun say", "KHouse.OPEN") + "\n}") + """

For Java, `javap` shows `invokedynamic typeSwitch:(Ljava/lang/Object;I)I`. It takes the object and gives the number of the case. Its bootstrap method is `SwitchBootstraps.typeSwitch`. For Kotlin, `when` is an `instanceof` and then a compare, with no `typeSwitch`.

| Source | Bootstrap method in the JDK |
|---|---|
| a lambda or `Class::method` | `LambdaMetafactory.metafactory` |
| a text with `+` or a template | `StringConcatFactory.makeConcatWithConstants` |
| a record | `ObjectMethods.bootstrap` |
| a `switch` over types | `SwitchBootstraps.typeSwitch` |

Next action: run the two commands of the box, and find the method that has an `invokedynamic` in only one of them."""
RC = ["aload_0", "invokedynamic", "areturn"]
DC = ["aload_0", "getfield name", "aload_0", "getfield seconds", "invokedynamic", "areturn"]
L4 = ("The instructions of toString. A record has three: aload_0, invokedynamic and areturn. The invokedynamic takes the full object. "
      "A Kotlin data class has six: it loads the field name and the field seconds first, and then invokedynamic joins the two values.")
def ins(rows, acc):
    def draw(s, x, y):
        for i, t in enumerate(rows):
            s.card(x + 70, y + i * 30, 180, 25, t, "acc" if i == acc else "lilac" if t == "invokedynamic" else "stone")
    return draw
P4 = (("record: 3 instructions", ins(RC, 1)), ("data class: 6 instructions", ins(DC, None)))
FIG4 = figure("A record gives the full object to the JDK, and a data class reads its own fields",
              "The instructions of `toString`, from the top to the bottom.",
              compare(L4, 180, *P4), compare(L4, 180, *P4, wide=False),
              "From `javap -c` on the test Mac: javac 25.0.5 and kotlinc 2.4.21.")

# ------------------------------------------------------------------ part 6
S5 = """To understand a bootstrap method fully, call one yourself. It is a normal public static method, and it needs no special instruction.

`ByHandDemo` makes a `Supplier<String>` from a static method `banner()`, with no lambda in the source:

```java
""" + jv("ByHandDemo", "CallSite site = ", "Supplier<String> s = ") + """
```

```kotlin
""" + kt("ByHandDemo", "val site = ", "    )") + "\n" + kt("ByHandDemo", "val s = ", "val s = ") + """
```

These are the six arguments. The last column says where each one comes from when the compiler makes a real lambda:

| | Value for `banner()` | What it is | Comes from |
|---|---|---|---|
| 1 | `lookup` | the access rights of your class | the JVM |
| 2 | `"get"` | the name of the interface method | the instruction |
| 3 | `()Supplier` | captured values in, object out | the instruction |
| 4 | `()Object` | the interface method in the bytecode | the bootstrap table |
| 5 | `banner` | the method with the body | the bootstrap table |
| 6 | `()String` | the types of this lambda | the bootstrap table |

With the `Lookup`, the JDK can use your private methods.

`getTarget()` is the factory, and a call of it makes the lambda object. Here it captures nothing, so you call it one time and keep the object. For a lambda that captures an `int`, the third argument is `methodType(IntUnaryOperator.class, int.class)`. Then you keep the factory, and call it with each value.

The demo does the same for a text, with the recipe `row \\u0001 has \\u0001 seats`. On the test Mac, it printed:

```text
curtain up in five minutes  <- workbench.bytecode.l03.ByHandDemo$$Lambda/0x00001ff800010210, call site: ConstantCallSite
row 12 has 30 seats  <- call site: ConstantCallSite
```

The two call sites are a `ConstantCallSite`: no one can change its target. Other languages on the JVM sometimes need a target that changes. For them, the JDK has `MutableCallSite`. "Go deeper" changes one.

When do you need this in real work? When a framework gets the name of a method only as the program runs, and must give you an object of an interface. In all other code, write the lambda.

Next action: run the box below, and then break the recipe."""
# ------------------------------------------------------------------ the record
L = {
 "id": "cls-03", "format": 2,
 "title": "invokedynamic: how lambdas and string concatenation compile",
 "minutes": 75,
 "goal": "By the end, you can read an `invokedynamic` and its bootstrap method in `javap`. You can say what a lambda captures and when it makes an object. You can also make a lambda and a text by hand, with the methods that the JVM calls.",
 "before": [{"id": "cls-02", "idea": "`javap` shows instructions that work on an operand stack, and a descriptor such as `(I)I` gives the types."},
            {"id": "fp-02", "idea": "A lambda can keep a value from the code around it."},
            {"id": "gen-08", "idea": "In the bytecode, a type argument is gone, and `Object` is in its place."}],
 "warmup": {
  "q": "`static IntUnaryOperator delay(int extra) { return s -> s + extra; }`. A program calls `delay` 1,000 times with different values. How many classes and objects does the lambda make?",
  "options": ["1,000 classes and 1,000 objects", "1 class and 1,000 objects", "1 class and 1 object", "No class, and 1,000 objects"],
  "answer": 1,
  "why": "One line of source is one `invokedynamic`, and it links one time. So the JDK makes one class. The lambda keeps `extra`, so each run of the line makes a new object of 16 bytes, as `CaptureCostDemo` measured. A lambda that captures nothing gives one object for all runs."
 },
 "sections": [
  {"h": "`invokedynamic` asks for its target one time", "body": S0, "figure": FIG0,
   "refs": [{"title": "Package java.lang.invoke (Java SE 25 API)", "url": PKG, "kind": "docs"}],
   "try": {"title": "Count the classes", "minutes": 5,
    "steps": [f"From the `labs` folder, run `{run('FirstUseDemo')}`.",
              "Find the two `load` lines. Say which line of source made each of them.",
              "In the demo, change `run <= 3` to `run <= 6`. Before you run it again, write the number of `load` lines that you expect.",
              f"Change it back. Then run the Kotlin twin: `{run('FirstUseDemoKt')}`."],
    "code": demo("FirstUseDemo"),
    "expect": "With six runs, there are still two `load` lines, both in run 1. The first `delay` takes much more time than the others: 770 to 930 microseconds on the test Mac, and 1,470 to 1,690 in Kotlin. The later ones take about one microsecond or less."}},
  {"h": "A lambda becomes a private method and one instruction", "body": S1, "figure": FIG1,
   "refs": [{"title": "LambdaMetafactory (Java SE 25 API)", "url": LMF, "kind": "docs"}, {"title": "What's new in Kotlin 2.0.0", "url": KT20, "kind": "docs"}],
   "try": {"title": "Find each lambda", "minutes": 5,
    "steps": [f"Run `{run('IndyTour')}`, and then `{run('IndyTourKt')}`. Read the names of the classes.",
              "Run the two commands of the box.",
              "For each `invokedynamic` with `LambdaMetafactory` behind it, find the line in the source.",
              "Run `ls` on the folder of `IndyTourKt.class`. Find the Kotlin line that got its own class file."],
    "code": bash("javap -c -p " + CLS("IndyTour") + " | grep -E 'invokedynamic|lambda'", "javap -c -p " + CLS("IndyTourKt", "kotlin") + " | grep -E 'invokedynamic|lambda'"),
    "expect": "Java has three lambda sites: `get:()...Supplier` for `greeter`, `applyAsInt:(I)...` for `delay`, and `applyAsInt:()...` for `IndyTour::add`. The method `add` is its own body, so it gets no `lambda$` method. The other sites are `makeConcatWithConstants`. In the Kotlin folder, `IndyTourKt$main$ref$1.class` is for `::addSeconds`, and the demo printed `hidden: false` for it."}},
  {"h": "A captured value costs one object for each run of the line", "body": S2, "figure": FIG2,
   "try": {"title": "Count the bytes", "minutes": 5,
    "steps": [f"Run `{run('CaptureCostDemo')}`. Read the three numbers.",
              "Change the body of `plusFive` to two lines: `int five = TIMES > 0 ? 5 : 6;` and `return s -> s + five;`.",
              "Write the number of bytes that you expect for it now. Run the demo again.",
              "Change the method back."],
    "code": demo("CaptureCostDemo"),
    "expect": "First 0, 16 and 0 bytes. After the change, `plusFive` also gives 16 bytes. `five` always has the value 5, but for the compiler it is a local variable, and the lambda must keep it. On another JVM the size can be different."}},
  {"h": "A text with `+` becomes a recipe with slots", "body": S3, "figure": FIG3,
   "refs": [{"title": "JEP 280: Indify String Concatenation", "url": JEP, "kind": "docs"}],
   "try": {"title": "One file for two Java versions", "minutes": 4,
    "steps": ["Run the three commands of the box. The first one compiles `StackDemo` for Java 8, and gives three warnings.",
              "Find `describe` in each output. Count its instructions before `areturn`.",
              "Run the last command with `-v` and not `-c -p`. Find the recipe at the end."],
    "code": bash("javac --release 8 -d /tmp/release8 bytecode/src/demo/java/workbench/bytecode/l02/StackDemo.java", "javap -c -p /tmp/release8/workbench/bytecode/l02/StackDemo.class", "javap -c -p bytecode/build/classes/java/demo/workbench/bytecode/l02/StackDemo.class"),
    "expect": "For Java 8, `describe` has ten instructions before `areturn`: `new StringBuilder`, three calls of `append`, and `toString` are among them. For Java 21 it has three: `lload_1`, `aload_0` and `invokedynamic`. The recipe is two slots with a space between them."}},
  {"h": "Records and type switches ask the JDK too", "body": S4, "figure": FIG4,
   "refs": [{"title": "ObjectMethods (Java SE 25 API)", "url": OBM, "kind": "docs"}],
   "try": {"title": "A record and a data class", "minutes": 4,
    "steps": ["Run the two commands of the box.",
              "In the record, find the arguments of `ObjectMethods.bootstrap`.",
              "In the data class, find the one recipe at the end.",
              "Look at `hashCode` in each output. Say which one has no `invokedynamic`."],
    "code": bash("javap -v '" + CLS("IndyTour$Cue") + "'", "javap -v " + CLS("KCue", "kotlin")),
    "expect": "The record has one bootstrap entry, with `IndyTour$Cue`, `name;seconds` and two `REF_getField`. `toString`, `hashCode` and `equals` all use it. `KCue` has one entry, `makeConcatWithConstants`, and only its `toString` uses it. Its `hashCode` has no `invokedynamic`."}},
  {"h": "Call a bootstrap method with your own code", "body": S5,
   "no_figure": "The six arguments are facts in rows, so they are a table. The order of the calls is in the figure of part 1, and the parts of a lambda are in the figure of part 2.",
   "try": {"title": "Break the recipe", "minutes": 4,
    "steps": [f"Run `{run('ByHandDemo')}`. Read the name of the class and the two call sites.",
              "In the demo, remove the second slot and the space before it. The recipe is now `row \\u0001 has seats`.",
              "Say at which moment you expect an error: when it compiles, when it links, or when it calls the handle.",
              "Run it again, and then change it back."],
    "code": demo("ByHandDemo"),
    "expect": "The lambda still works. Then the demo stops with `StringConcatException: Mismatched number of concat arguments: recipe wants 1 arguments, but signature provides 2`. The line in the trace is the call of `makeConcatWithConstants`. So the error comes when it links, before the first text."}}
 ],
 "analogy": "Picture the stage manager of a theatre with a prompt book: the list of cues for the light and the sound. Most cues are complete, such as \"LX 14 GO\". A few say only \"ask the director\". On the first night, the stage manager asks. The director decides, and the answer goes on the edge of the page. From then on, the stage manager reads the edge, and the director can go home.\n\nThe cue with a question is an `invokedynamic`. The director is the bootstrap method. The note on the edge is the call site, and what it says is the target. Each cue with a question needs its own note. That is why two lambda lines ask two times.\n\nThe picture breaks in one place. A note in pencil can change. A `ConstantCallSite` cannot: the stage manager writes it in ink.",
 "in_your_world": "You meet `$$Lambda` and `lambda$` names in stack traces, in a profile and in a heap dump. `OrderService$$Lambda/0x...` in a heap dump is a lambda that someone still holds. When its field is an `OrderService`, the lambda captured `this`.\n\nYou also meet the cost of the first run. A service that starts with many lambdas links each of them at the first request. The lessons on the start of a JVM measure this and make it smaller.",
 "mistake": "The usual mistake is to replace lambdas with classes written by hand, because \"a lambda is slow\". Only the first run of the line asks the JDK. A lambda that captures nothing then costs no memory.\n\nThe mistake that does harm is a lambda in a long list that captures `this`. An object adds `event -> lights.fire(...)` to a shared list of listeners and never removes it. The list then holds the lambda, and the lambda holds the object. To fix it, read the field into a local variable first, or remove the listener at the end.",
 "compare": {
  "title": "The same lines from the two compilers",
  "java": {"title": "Cues.java", "src": "static int add(int a, int b) { return a + b; }\n\n// LambdaMetafactory, no captured value\nIntBinaryOperator ref = Cues::add;\n\n// LambdaMetafactory, type (I)IntUnaryOperator\nint extra = 10;\nIntUnaryOperator later = s -> s + extra;\n\n// StringConcatFactory\nString line = \"delay \" + extra + \" s\";"},
  "kotlin": {"title": "Cues.kt", "src": "fun add(a: Int, b: Int) = a + b\n\n// a normal class in its own class file\nval ref: (Int, Int) -> Int = ::add\n\n// LambdaMetafactory, type (I)Function1\nval extra = 10\nval later: (Int) -> Int = { s -> s + extra }\n\n// StringConcatFactory\nval line = \"delay $extra s\""},
  "note": "The lambdas and the texts are the same instruction with the same bootstrap methods. Three things are different.\n\nA function reference in Kotlin gave a class file, and in Java it gave a hidden class.\n\n`Function1` has type arguments, so its method is `(Object)Object` in the bytecode. An `(Int) -> Int` must put each `Int` into an object when you call it through the interface. The interface `IntUnaryOperator` of Java keeps the plain `int`.\n\nAnd a lambda for an `inline` function of Kotlin is not an object at all. Java has no such functions."
 },
 "worked": {
  "title": "Find what a lambda holds",
  "steps": [
   {"say": "The theatre starts a list of light cues, and shifts each one by an offset. `lights` is a field. Before you read on, say what the lambda captures, and how many objects one call of `run` makes.",
    "code": jv("CueRunnerDemo", "static class CueRunner", "cues.forEach(c") + "\n    }\n}", "lang": "java",
    "alt_code": kt("CueRunnerDemo", "class KCueRunner", "cues.forEach { c") + "\n    }\n}", "alt_lang": "kotlin"},
   {"say": "Ask `javap -c -p`. The type of the instruction names the captured values: a `CueRunner` and an `int`. The `CueRunner` is `this`, because the body reads `lights` through it. So the body is also not `static`. One call of `run` makes one object, and not one for each cue.",
    "code": "// Java, the method run (package names removed)\ninvokedynamic #16,  0   // InvokeDynamic #0:accept:(LCueRunnerDemo$CueRunner;I)Ljava/util/function/Consumer;\nprivate void lambda$run$0(int, CueRunnerDemo$Cue);", "lang": "text"},
   {"say": "The Kotlin `run` has no `invokedynamic`. `forEach` is `inline`, so the body is in the loop. When you store the lambda in a `val` first, as in `runStored`, it is as in Java: the type is `(LKCueRunner;I)Function1`.",
    "code": "// Kotlin, the method run (package names removed)\ninvokeinterface #34,  1   // InterfaceMethod java/lang/Iterable.iterator:()Ljava/util/Iterator;\ninvokeinterface #40,  1   // InterfaceMethod java/util/Iterator.hasNext:()Z\ninvokeinterface #44,  1   // InterfaceMethod java/util/Iterator.next:()Ljava/lang/Object;\ninvokevirtual   #60       // Method KLights.fire:(Ljava/lang/String;I)V", "lang": "text"},
   {"say": "When the lambda lives longer than the `CueRunner`, copy the field into a local variable. In `runDesk`, the type is `(LCueRunnerDemo$Lights;I)Consumer`. The lambda holds the desk, and no longer the full `CueRunner`. For a lambda that ends with the method, leave the code as it is.",
    "code": jv("CueRunnerDemo", "void runDesk", "cues.forEach(fire)") + "\n}", "lang": "java",
    "alt_code": kt("CueRunnerDemo", "fun runDesk", "cues.forEach(fire)") + "\n}", "alt_lang": "kotlin"}
  ]
 },
 "lab": {
  "title": "Make three lambdas and one text by hand",
  "minutes": 18,
  "files": ["labs/bytecode/src/main/java/workbench/bytecode/l03/HandMadeLambdas.java"],
  "run": "./gradlew :bytecode:test --tests 'workbench.bytecode.l03.*'",
  "steps": [
   "Run the tests from the `labs` folder. All 6 fail. The two bodies, `addSeconds` and `addDelay`, are in the file.",
   "Write `adder()` with `LambdaMetafactory.metafactory`. The name is `applyAsInt`, and the factory type is `()IntBinaryOperator`. Keep one object in a static field, and return it each time.",
   "Write `plusDelay(int)`. The factory type takes the `int` and gives an `IntUnaryOperator`. Keep the factory in a static field, and call it with each delay.",
   "Write `lengthOf()`. The body is `lookup.findVirtual(String.class, \"length\", methodType(int.class))`. The interface method is `(Object)Object`, and this lambda is `(String)Integer`.",
   "Write `countdown()` with `StringConcatFactory` and the recipe `\\u0001 seconds to \\u0001`. Return the target of the call site. Run the tests until all 6 pass."
  ],
  "hints": [
   "A bootstrap method throws checked exceptions. Catch them in one small method, and throw an `IllegalStateException`. Put the field with the `Lookup` above the fields that use it.",
   "`LambdaConversionException: Incorrect number of parameters` means that the last type has the captured value in it. For `plusDelay`, the body is `(int, int)int`, and the last type is `(int)int`.",
   "`invokeExact` needs the exact types: pass an `int`, and cast the result to `IntUnaryOperator`. `invoke` accepts more."
  ],
  "done_when": "All 6 tests in `HandMadeLambdasTest` pass, and no lambda and no `::` is in the file."
 },
 "drill": {
  "title": "The six arguments from memory",
  "minutes": 5,
  "prompt": "Close this page. Write the code that makes a `Supplier<String>` from the static method `String banner()`, with `LambdaMetafactory.metafactory`. Say for each of the six arguments if the JVM gives it or if it is in the bootstrap table.",
  "answer": {
   "lang": "java",
   "src": "MethodHandles.Lookup lookup = MethodHandles.lookup();\nCallSite site = LambdaMetafactory.metafactory(\n        lookup,                        // 1. the JVM: the access rights\n        \"get\",                         // 2. the JVM: the name in the instruction\n        methodType(Supplier.class),    // 3. the JVM: the type in the instruction\n        methodType(Object.class),      // 4. the table: get() in the interface\n        lookup.findStatic(ByHandDemo.class, \"banner\", methodType(String.class)),   // 5. the table: the body\n        methodType(String.class));     // 6. the table: get() in this lambda\nSupplier<String> s = (Supplier<String>) site.getTarget().invoke();",
   "alt": {"lang": "kotlin", "src": "val lookup = MethodHandles.lookup()\nval site = LambdaMetafactory.metafactory(\n    lookup,                            // 1. the JVM: the access rights\n    \"get\",                             // 2. the JVM: the name in the instruction\n    methodType(Supplier::class.java),  // 3. the JVM: the type in the instruction\n    methodType(Any::class.java),       // 4. the table: get() in the interface\n    lookup.findStatic(Banners::class.java, \"banner\", methodType(String::class.java)),  // 5. the table: the body\n    methodType(String::class.java),    // 6. the table: get() in this lambda\n)\nval s = site.target.invoke() as Supplier<String>"}
  }
 },
 "recap": [
  "`invokedynamic` asks a bootstrap method for its target at the first run. Each later run calls the target directly.",
  "A lambda is a private method with the body, and one `invokedynamic`. The JDK makes a hidden class for it at the first run.",
  "The type in the instruction shows the captured values. `(I)IntUnaryOperator` means that the lambda keeps one `int`.",
  "A lambda that captures nothing is one shared object. With a captured value, each run of the line makes an object. A body that reads a field captures `this`.",
  "A text with `+` or a template is a recipe, and `\\u0001` is a slot for a value. Class files for Java 8 use a `StringBuilder`.",
  "Records and type switches in Java use the same instruction. A Kotlin data class and `when` mostly use normal bytecode."
 ],
 "quiz": [
  {"q": "`javap` shows `invokedynamic #0:apply:(Ltheatre/Lights;)Ljava/util/function/Function;` in a method of the class `Lights`. What does it tell you?",
   "options": ["The lambda has one parameter of the type `Lights`", "The lambda is a reference to a static method of `Lights`", "The lambda holds a `Lights`, almost always `this`", "The JDK made a class for each `Lights` object"], "answer": 2,
   "why": "The type of the instruction has the captured values before the `)`, and the interface after it. The parameters of the lambda are in the bootstrap table. In a method of `Lights`, a captured `Lights` is `this` in most cases."},
  {"q": "A loop runs the line `list.add(s -> s + i)` 10,000 times, where `i` is a new value in each turn. What occurs on the JVM?",
   "options": ["The bootstrap method runs 10,000 times", "The line links one time and makes 10,000 objects", "The JDK makes 10,000 hidden classes of 16 bytes", "The line gives one object that all turns share"], "answer": 1,
   "why": "The link belongs to the instruction, and not to the turn of the loop. The captured value belongs to the object, so each turn needs its own object. `FirstUseDemo` and `CaptureCostDemo` show the two."},
  {"q": "A Kotlin library, compiled with `kotlinc` and no `-jvm-target`, has many string templates. What does `javap -c` show for them?",
   "options": ["`invokedynamic` with `LambdaMetafactory`", "`invokedynamic` with `StringConcatFactory`", "Calls of `String.format`", "A `StringBuilder` with `append` and `toString`"], "answer": 3,
   "why": "The default target of `kotlinc` 2.4.21 is Java 8, and `StringConcatFactory` is in the JDK only since version 9. With `-jvm-target 21`, as in the labs, a template is one `invokedynamic`."},
  {"q": "You update the JVM of a server from JDK 21 to JDK 25, and do not compile the application again. Which code can change in its work inside the JVM?",
   "options": ["`toString` of a Java record", "`hashCode` of a Kotlin data class", "The body method `lambda$run$0`", "The `count++` of a static field"], "answer": 0,
   "why": "The class file of a record has only a description, and `ObjectMethods` of the JDK that runs makes the method. The other three are finished instructions in your class file. The result of `toString` stays the same text."},
  {"q": "The bootstrap table of a `Function<String, Integer>` lambda has the types `(Object)Object` and `(String)Integer`. Why are there two?",
   "options": ["One is for Java callers, and one is for Kotlin callers", "One is before the JIT compiler, and one is after it", "The interface has only `Object`, and the second type gives the casts", "The second one is only for the debugger"], "answer": 2,
   "why": "The type arguments are gone in the bytecode, so the method of the interface is `apply(Object)`. The hidden class must have exactly that method. The second type tells the JDK to cast the argument to `String` before it calls the body.",
   "from": "gen-08"}
 ],
 "flashcards": [
  {"front": "When does the bootstrap method of an `invokedynamic` run?", "back": "At the first run of that instruction. Later runs call the target directly."},
  {"front": "What does the type `(I)IntUnaryOperator` of a lambda line mean?", "back": "The lambda captures one `int`. The instruction takes it and gives the operator."},
  {"front": "A lambda reads a field of its class. What does it capture?", "back": "`this`, the full object. It lives as long as the lambda."},
  {"front": "What is `Foo$$Lambda/0x...`?", "back": "A hidden class that the JDK made for a lambda in `Foo`. `Class.forName` does not find it."},
  {"front": "What is `\\u0001` in a recipe?", "back": "A slot for the next value of the text."},
  {"front": "Which JDK class makes `toString` of a record?", "back": "`java.lang.runtime.ObjectMethods`, from the list of the fields."},
  {"front": "Does `list.forEach { ... }` in Kotlin make a lambda object?", "back": "No. `forEach` is `inline`, so the body is in the loop."}
 ],
 "terms": [
  {"term": "invokedynamic", "plain": "A call instruction that asks for its target at the first run, and then keeps it."},
  {"term": "Bootstrap method", "plain": "The method that the JVM calls to find the target of an `invokedynamic`."},
  {"term": "Call site", "plain": "The object that holds the target of one `invokedynamic`."},
  {"term": "Method handle", "plain": "A reference to a method, with its exact types, that code can call."},
  {"term": "Capture", "plain": "To store a value from the code around a lambda inside the lambda."},
  {"term": "Hidden class", "plain": "A class that the program makes as it runs, and that no class loader can find by name."},
  {"term": "Recipe", "plain": "The fixed parts of a text, with a slot for each value."},
  {"term": "Lookup", "plain": "An object that carries the access rights of the class that made it."}
 ],
 "explain_back": {
  "prompt": "A person on your team says: \"I do not use lambdas in this class. Each call makes a new class and a new object.\" Explain what is true in this, and what is not.",
  "answer": "One lambda line makes one class, and only at its first run. The compiler writes the body as a private method, and puts an `invokedynamic` in the place of the lambda. At the first run, the JVM calls `LambdaMetafactory`, which makes a hidden class and gives back a call site. Each later run uses this link. The object is a different question. When the lambda captures nothing, all runs share one object. When it captures a value, each run of the line makes one small object, 16 bytes on the test Mac. Calls of the finished lambda make no object. I look at the type in `javap` to see what the lambda holds, and I am careful when it holds `this`."
 },
 "deeper": {
  "minutes": 8,
  "body": "Can a call site change its target? Run `CallSiteDemo` (or `CallSiteDemoKt`) from the `labs` folder:\n\n```bash\n" + run("CallSiteDemo") + "\n```\n\nOn the test Mac:\n\n```text\nlinked to inSeconds: 120 seconds\nrelinked to inMinutes: 2 minutes\nConstantCallSite.setTarget -> UnsupportedOperationException: linked for good\n```\n\nThe demo makes a `MutableCallSite` and calls through it with 120. Then it changes the target, and calls the same handle again. Languages with types that change use this. The lambdas and the texts of this lesson got the other kind.\n\nThe same idea exists for a value, and not only for a call. It is a constant that a bootstrap method makes at its first use, `Dynamic` in the constant pool. `SwitchDemo` has two of them, because one of its cases is the enum constant `House.OPEN`:\n\n```bash\njavap -v " + CLS("SwitchDemo") + " | grep '= Dynamic'\n```\n\nIt prints two entries: an `Enum$EnumDesc` and a `ClassDesc`. They describe the enum constant, and `typeSwitch` gets the description as an argument. `SwitchDemoKt` has no such entry."
 },
 "sources": [
  {"title": "Package java.lang.invoke (Java SE 25 API)", "url": PKG},
  {"title": "LambdaMetafactory (Java SE 25 API)", "url": LMF},
  {"title": "JEP 280: Indify String Concatenation", "url": JEP},
  {"title": "ObjectMethods (Java SE 25 API)", "url": OBM},
  {"title": "What's new in Kotlin 2.0.0", "url": KT20}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/cls03_stage.py)
from cls03_stage import STAGE
L["stage"] = STAGE
save(L, 5.9)
