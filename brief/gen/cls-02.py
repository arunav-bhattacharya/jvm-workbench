"""Lesson cls-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cls-02.py

Each output in this lesson comes from a run of a lab demo, or of javap on its class file, on the test Mac (Apple M2 Max,
macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21). The runs, the sources and the choice of each figure are in
brief/retrofit/cls-02.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure, tw

UNIT = "l02"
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
CLS = lambda name, lang="java": f"bytecode/build/classes/{lang}/demo/workbench/bytecode/l02/{name}.class"

JAVAP = "https://docs.oracle.com/en/java/javase/25/docs/specs/man/javap.html"
JVMS4 = "https://docs.oracle.com/javase/specs/jvms/se25/html/jvms-4.html"
JVMS6 = "https://docs.oracle.com/javase/specs/jvms/se25/html/jvms-6.html"
INTEROP = "https://kotlinlang.org/docs/java-to-kotlin-interop.html"

# ------------------------------------------------------------------ part 1
S0 = """To see what your compiler wrote, run `javap -c -p` on a class file. `javap` is in each JDK. It reads a class file and prints its methods as bytecode: short instructions for the JVM (Java Virtual Machine).

The example of this lesson is the light desk of a theatre. A fade is a slow change of the light in many small steps. How long does a fade of 12,500 steps run, when each step takes 32 ms?

""" + pair(jv("StackDemo", "static long seconds", "}"), kt("StackDemo", "fun seconds", "fun seconds")) + """

`javap` takes a file, and not a source. So compile first, and then give it the class file of the build. This is its output for the Java method:

```text
static long seconds(long, int);
  Code:
     0: lload_0
     1: iload_2
     2: i2l
     3: lmul
     4: ldc2_w        #7                  // long 1000l
     7: ldiv
     8: lreturn
```

One line of source became seven instructions. The number at the start of a line is its place, in bytes. The text after `//` is a help from `javap`, and it is not in the instruction.

Three flags are sufficient for most questions:

- `-c` prints the instructions.
- `-p` also prints the private members.
- `-v` prints all the rest: the version of the file, the sizes of each method, and the table of names.

The Kotlin method is almost the same. The figure shows the one difference. The Java compiler, `javac`, takes the 1,000 as a ready `long`. The Kotlin compiler, `kotlinc`, takes a small `int` and makes a `long` from it. The result is equal.

Bytecode is the contract between a compiler and the JVM. The JVM checks it, and its JIT compiler makes machine code from it. Tools that generate classes write it too. You read it when the source does not explain what occurs.

`javap -v` also shows which version of Java the file is for. The labs compile for Java 21, and it prints `major version: 65`. On the test Mac, `javac` 25 with no flag wrote 69. `kotlinc` 2.4.21 with no flag wrote 52, and that is Java 8.

Next action: run the two commands of the box, and find the instruction that only one of them has."""
JC = ["lload_0", "iload_2", "i2l", "lmul", "ldc2_w 1000", None, "ldiv", "lreturn"]
KC = ["lload_0", "iload_2", "i2l", "lmul", "sipush 1000", "i2l", "ldiv", "lreturn"]
L0 = ("The instructions of seconds from two compilers. Both have lload_0, iload_2, i2l and lmul. Then javac has one instruction, ldc2_w with the long 1000. "
      "kotlinc has two instructions in that place: sipush with the int 1000, and i2l, which makes a long. Then both have ldiv and lreturn.")
def listing(rows):
    def draw(s, x, y):
        for i, t in enumerate(rows):
            yy = y + i * 30
            if t is None:
                s.line(x + 160, yy - 3, x + 160, yy + 26, "ln-b")
            else:
                s.card(x + 80, yy, 160, 25, t, "acc" if i == 5 else "lilac" if i == 4 else "stone")
    return draw
FIG0 = figure("The two compilers differ in one place: how they load the number 1,000",
              "The instructions of `seconds`, from the top to the bottom.",
              compare(L0, 242, ("javac: 7 instructions", listing(JC)), ("kotlinc: 8 instructions", listing(KC))),
              compare(L0, 242, ("javac: 7 instructions", listing(JC)), ("kotlinc: 8 instructions", listing(KC)), wide=False),
              "From `javap -c` on the test Mac: javac 25.0.5 with release 21, and kotlinc 2.4.21 with JVM target 21.")

# ------------------------------------------------------------------ part 2 (the video is at this index)
S1 = """To read bytecode, follow a small pile of values. Each instruction takes values from the top of the pile, does one job, and puts the result back on the top.

Each call of a method gets a frame with two areas:

- The local variable slots: places with numbers, for the parameters and the local variables.
- The operand stack: the pile. Instructions take their values from it.

This is `seconds(32, 12_500)`. A `long` or a `double` takes two slots. So `stepMillis` is in the slots 0 and 1, and `steps` is in slot 2.

| Instruction | What it does | Pile after it |
|---|---|---|
| `lload_0` | copies the `long` from slot 0 | 32 |
| `iload_2` | copies the `int` from slot 2 | 32, 12,500 |
| `i2l` | makes a `long` from the `int` | 32, 12,500 |
| `lmul` | multiplies the two | 400,000 |
| `ldc2_w` | puts the constant 1,000 on the pile | 400,000, 1,000 |
| `ldiv` | divides | 400 |
| `lreturn` | gives 400 to the caller | empty |

The first letter of an instruction gives its type. `i` is `int`, `l` is `long`, `f` is `float` and `d` is `double`. An `a` is a reference to an object. `lmul` accepts only two `long` values. That is why `i2l` is there.

The JVM uses these letters to check a class before it runs it. The lesson on class loading changed one letter: a method put an `int` on the pile, and then returned it as a reference. The JVM refused it with `VerifyError: Bad type on operand stack`.

How large is the pile? `javap -v` prints `stack=4, locals=3` for this method. At its highest point, the pile has only two values. But a `long` takes two slots on the pile too, and that gives four.

Now look at a line that you know. `cues++` on a static field is four instructions from `javac`:

```text
0: getstatic     #38   // Field cues:I
3: iconst_1
4: iadd
5: putstatic     #38   // Field cues:I
```

`getstatic` copies the field to the pile of this thread. Another thread can change the field before `putstatic` writes. The bytecode shows the lost update of the lesson on `count++`. `kotlinc` even used six instructions, because it put the old value into a local slot first.

Next action: write the two instructions that `+ 30` adds, and then do the box."""
L1 = ("The operand stack of seconds(32, 12500) in five states, with four slots. After the two loads: the long 32 in two slots, and the int 12500 in one slot. "
      "After i2l: two longs, and all four slots are full. After lmul: one long, 400000. After ldc2_w: 400000 and 1000, four slots. After ldiv: one long, 400.")
STATES = [("2 loads", [("32", 2, "lilac"), ("12,500", 1, "peach")]), ("i2l", [("32", 2, "lilac"), ("12,500", 2, "acc")]), ("lmul", [("400,000", 2, "lilac")]),
          ("ldc2_w", [("400,000", 2, "lilac"), ("1,000", 2, "lilac")]), ("ldiv", [("400", 2, "lilac")])]
def piles(wide):
    h, w = 26, 100 if wide else 84
    s = Svg(700, 144, L1) if wide else Svg(340, 304, L1)
    for i, (name, vals) in enumerate(STATES):
        if wide:
            x, y0 = 26 + i * 137, 10
        else:
            x, y0 = (20 + i * 108, 6) if i < 3 else (74 + (i - 3) * 108, 170)
        used = 0
        for t, n, hue in vals:
            s.card(x, y0 + (4 - used - n) * h, w, n * h - 3, t, hue, "lbl" if wide else "lbl sm")
            used += n
        for k in range(used, 4):
            s.rect(x, y0 + (3 - k) * h, w, h - 3, "card ghost")
        s.text(x + w / 2, y0 + 4 * h + 18, name, "lbl")
        if i and (wide or i != 3):
            gap = 37 if wide else 24
            s.line(x - gap + 4, y0 + 2 * h, x - 5, y0 + 2 * h, "ln", True)
    return s.svg()
FIG1 = figure("Two values of type `long` fill four slots of the pile",
              "The pile after each step of `seconds(32, 12_500)`. A dashed box is a free slot.",
              piles(True), piles(False),
              "The instructions and the size, `stack=4`, are from `javap -v` on the test Mac. The values are the calculation by hand, and the demo printed 400.")

# ------------------------------------------------------------------ part 3
S2 = """When an instruction has a number such as `#15`, look for that number in the constant pool. The constant pool is a table in the class file. It holds each name, each text and each large number that the code uses.

An instruction has no room for a name. `invokestatic #15` means "call the method of entry 15". `javap -c` prints the name for you after the `//`. `javap -v` prints the full table. These are the entries for the call of `seconds`:

```text
 #7 = Long               1000l
#15 = Methodref          #16.#17        // .../StackDemo.seconds:(JI)J
#16 = Class              #18            // .../StackDemo
#17 = NameAndType        #19:#20        // seconds:(JI)J
#18 = Utf8               workbench/bytecode/l02/StackDemo
#19 = Utf8               seconds
#20 = Utf8               (JI)J
#27 = String             #19            // seconds
```

Follow the numbers, as in the figure. Entry 15 is a `Methodref`, and it points to a class and to a name with a type. These two point to `Utf8` entries, and only a `Utf8` entry holds text. At the end you have three texts: the class, the name and the type.

Look at entry 27. It is the text `"seconds"` that `main` prints. It points to entry 19, the name of the method. The compiler writes each text one time, also when the two uses have no relation.

There is no entry 8. A `Long` or a `Double` takes two numbers of the table. Its own specification says that this was a poor choice. A program that reads class files must know it.

The table explains three errors that you can meet:

- `NoSuchMethodError` means that the class is there, and no method in it has this name with this type.
- `NoClassDefFoundError` means that the JVM did not find the class of a `Class` entry.
- A library with a changed return type breaks old callers, because the type is in their entry.

The JVM connects an entry with the real method only at the first use. The lesson on class loading calls this resolution.

Next action: run the command of the box, and follow the entry of `describe` by hand."""
L2 = ("Entry 15 of the constant pool is a Methodref. It points to entry 16, a Class, and to entry 17, a NameAndType. Entry 16 points to entry 18, the text StackDemo. "
      "Entry 17 points to entry 19, the text seconds, and to entry 20, the text (JI)J.")
def pool(wide):
    if wide:
        s = Svg(700, 236, L2)
        C = {15: (350, 8, 190), 16: (130, 92, 190), 17: (460, 92, 190), 18: (130, 176, 190), 19: (350, 176, 190), 20: (570, 176, 190)}
        T = {15: ("#15 Methodref", "a call", "acc"), 16: ("#16 Class", None, "stone"), 17: ("#17 NameAndType", None, "stone"),
             18: ("#18 StackDemo", "the class", "lilac"), 19: ("#19 seconds", "the name", "lilac"), 20: ("#20 (JI)J", "the types", "lilac")}
        h = 50
    else:
        s = Svg(340, 228, L2)
        C = {15: (170, 6, 150), 16: (58, 88, 104), 17: (227, 88, 160), 18: (58, 170, 106), 19: (170, 170, 106), 20: (282, 170, 106)}
        T = {15: ("#15 Methodref", "a call", "acc"), 16: ("#16 Class", None, "stone"), 17: ("#17 NameAndType", None, "stone"),
             18: ("StackDemo", "the class", "lilac"), 19: ("seconds", "the name", "lilac"), 20: ("(JI)J", "the types", "lilac")}
        h = 50
    for a, b in ((15, 16), (15, 17), (16, 18), (17, 19), (17, 20)):
        (xa, ya, wa), (xb, yb, wb) = C[a], C[b]
        x0 = xa if a == 16 else xa + max(-wa / 2 + 24, min(wa / 2 - 24, (xb - xa) * 0.5))
        s.line(x0, ya + h + 3, xb if a != 15 or b != 17 else xb, yb - 5, "ln", True)
    for n, (x, y, w) in C.items():
        t, sub, hue = T[n]
        s.card(x - w / 2, y, w, h, t, hue, "lbl" if wide or n in (15, 17) else "lbl sm", sub=sub)
    return s.svg()
FIG2 = figure("Entry 15 leads to three texts: the class, the name and the types",
              "The entries of the constant pool for the call of `seconds`.",
              pool(True), pool(False),
              "From `javap -v` on the test Mac: javac 25.0.5. The numbers can be different after a change of the source.")

# ------------------------------------------------------------------ part 4
S3 = """Read a text such as `(JI)J` from the left: the parameters in the parentheses, and then the type of the result. The name of this text is a method descriptor.

| Letters | Type |
|---|---|
| `I`, `J`, `D`, `F` | `int`, `long`, `double`, `float` |
| `Z`, `B`, `C`, `S` | `boolean`, `byte`, `char`, `short` |
| `Lpkg/Name;` | a class, with `/` in place of the dot |
| `[` before a type | an array of it: `[J` is `long[]` |
| `V` | `void`, only as a result |

So `(JI)J` is a method that takes a `long` and an `int`, and returns a `long`. Two letters are easy to get wrong. `J` is `long`, because `L` already starts a class. `Z` is `boolean`, because `B` is `byte`.

The method `describe` has the types in the figure. Between the parentheses there is no comma and no space. The `;` ends the name of a class, so the `J` after it is a new parameter.

What is not in a descriptor?

- The names of the parameters. `javap` prints `describe(java.lang.String, long)`, and not `unit` and `amount`.
- The type arguments. A `List<String>` and a `List<Integer>` are both `Ljava/util/List;`. The lesson on type erasure shows why.
- The `null` rule of Kotlin. A `String` and a `String?` are both `Ljava/lang/String;`.

This explains a compiler error that surprises people. Two methods with the parameters `List<String>` and `List<Integer>` cannot have the same name in one class. They have one descriptor, and the JVM cannot tell them apart.

You meet descriptors in stack traces of `NoSuchMethodError`, in the configuration of tools that change bytecode, and in the code that generates classes.

Next action: cover the right side of the table, and say `([Ljava/lang/String;)V` as a Java method."""
L3 = ("The descriptor of describe in its parts. An opening parenthesis. Ljava/lang/String; is the first parameter, a String. J is the second parameter, a long. "
      "A closing parenthesis. Ljava/lang/String; is the result, a String.")
def descr(wide):
    parts = [("(", 34, "stone", None), ("Ljava/lang/String;", 180, "lilac", "parameter 1: String"), ("J", 60, "acc", "2: long"), (")", 34, "stone", None), ("Ljava/lang/String;", 180, "lilac", "result: String")]
    if wide:
        s = Svg(700, 92, L3)
        x = (700 - sum(p[1] for p in parts) - 4 * 12) / 2
        for t, w, hue, sub in parts:
            s.card(x, 10, w, 36, t, hue)
            if sub:
                s.line(x + w / 2, 49, x + w / 2, 62, "ln-b")
                s.text(x + w / 2, 80, sub, "cap")
            x += w + 12
        return s.svg()
    s = Svg(340, 214, L3)
    words = ["list starts", "a String", "a long", "list ends", "gives a String"]
    for i, (t, w, hue, sub) in enumerate(parts):
        y = 6 + i * 42
        w = 180 if len(t) > 3 else 40
        s.card(22, y, w, 32, t, hue)
        if w < 180:
            s.line(22 + w + 4, y + 16, 207, y + 16, "ln-b")
        s.text(213, y + 20.5, words[i], "cap", "start")
    return s.svg()
FIG3 = figure("The letter `J` alone is the second parameter, and no name is there",
              "The descriptor of `describe(String unit, long amount)`.",
              descr(True), descr(False),
              "From `javap -v` on the test Mac. The gaps between the parts are only in the figure.")

# ------------------------------------------------------------------ part 5
S4 = """Before a Java program calls your Kotlin class, run `javap -p` on it. Java sees the members that `kotlinc` wrote, and not the source that you wrote.

The theatre has a Kotlin class for an actor:

""" + pair(jv("KotlinShapesJava", "Actor ana = ", "ana.dressingRoom") + "\nint lines = ana.getLines();                           // private set: a getter, no setter\nint max = Actor.MAX_ROLES;                            // const val: a constant\nString stage = Actor.Companion.getHOME_STAGE();       // a plain val: a getter on the Companion",
           kt("KotlinShapes", "class Actor", "fun guest") + "\n    }\n}") + """

A companion object becomes a second class, `Actor$Companion`. The static field `Actor.Companion` holds its one object. The figure shows where each member goes. A plain `val` is the one that surprises people. Its field is private in `Actor`, and its getter is in the other class. `const val` gives Java the field itself.

These are the other shapes, from the output of `KotlinShapes` on the test Mac:

- A property becomes a private field with a getter. `private set` gives no setter at all.
- `isSpeaking` keeps its name: `isSpeaking()`, and not `getIsSpeaking()`.
- `lateinit var` becomes a public field, and also a getter and a setter.
- An `object` becomes a final class with the static field `INSTANCE`.
- A function outside a class becomes a static method of a class with the name of the file: `KotlinShapesKt.greet`.

A `data class` gets more methods: `component1()`, `component2()`, `copy`, `equals`, `hashCode` and `toString`. And each class is `final`, when you do not write `open`.

One name looks strange: `access$getHOME_STAGE$cp()`. It is a synthetic method: the compiler made it, and it has no line in your source. The companion uses it to reach the private field of `Actor`.

`kotlinc` also adds a check. Each public function starts with a test for `null` on each parameter that cannot be `null`. So a Java caller that passes `null` gets an exception at once, with the name of the parameter.

Next action: run the box below, and find the member of `Actor` that your source does not have."""
ROWS4 = [("const val MAX_ROLES", "MAX_ROLES", None, "const val", "constant", None), ("val HOME_STAGE", "private field", "getHOME_STAGE()", "val", "private", "getter"),
         ("@JvmStatic fun hire", "static hire()", "hire()", "@JvmStatic", "static", "method"), ("fun guest", None, "guest()", "fun", None, "method")]
L4 = ("Four members of a companion object, and where Java finds them. A const val goes to Actor. A plain val gives a private field in Actor, and a getter in Actor.Companion. "
      "A function with @JvmStatic goes to the two classes. A plain function goes only to Actor.Companion.")
def places(wide):
    s = Svg(700, 218, L4) if wide else Svg(340, 222, L4)
    X = (10, 250, 490) if wide else (8, 124, 240)
    w = 200 if wide else 92
    for x, t in zip(X, ("in Actor", "in your Kotlin", "in Actor.Companion") if wide else ("Actor", "Kotlin", "Companion")):
        s.text(x + w / 2, 18, t, "cap")
    for i, r in enumerate(ROWS4):
        mid, left, right = r[:3] if wide else r[3:]
        y, c = 32 + i * 46, "lbl" if wide else "lbl sm"
        s.card(X[1], y, w, 34, mid, "sky", c)
        if left:
            s.card(X[0], y, w, 34, left, "ghost" if left.startswith("private") else "mint", c)
            s.line(X[1] - 3, y + 17, X[0] + w + 5, y + 17, "ln", True)
        if right:
            s.card(X[2], y, w, 34, right, "acc" if right in ("getHOME_STAGE()", "getter") else "mint", c)
            s.line(X[1] + w + 3, y + 17, X[2] - 5, y + 17, "ln", True)
    return s.svg()
FIG4 = figure("The getter of a plain `val` is in the other class, where Java does not look",
              "Four members of one companion object, and the classes that hold them.",
              places(True), places(False),
              "From `KotlinShapes` and `javap -p` on the test Mac: kotlinc 2.4.21. The private field has a dashed line.")

# ------------------------------------------------------------------ part 6
S5 = """Add `@JvmOverloads` when Java must use your default arguments. Without it, Java sees only the method with all parameters.

`greet` has two default arguments:

""" + pair(jv("DefaultArgsJava", "System.out.println(KotlinShapesKt.greet", "Java must give each argument"), kt("KotlinShapes", "fun greet", "fun greet") + "\n\n" + kt("DefaultArgs", "fun greetBo", "fun greetBo")) + """

`kotlinc` writes two methods for it: `greet`, and a synthetic one with the name `greet$default`. A Kotlin call with a missing argument goes to the second one. This is the bytecode of `greetBo`:

```text
0: ldc           #16                 // String Bo
2: iconst_0
3: iconst_2
4: aconst_null
5: invokestatic  #13                 // Method .../KotlinShapesKt.greet$default:(Ljava/lang/String;CILjava/lang/Object;)...
```

Read the pile: `"Bo"`, 0, 2, `null`. The first two are the arguments, and the 0 only fills the place of the missing one. The 2 is a mask. Each bit of it answers one question: is this argument missing? Bit 0 is for `name`, and bit 1 is for `punct`. The number 2 has bit 1 set, so `punct` is missing.

At its start, `greet$default` looks at each bit. Where a bit is 1, it takes the default from your source. Then it calls `greet`.

`DefaultArgsJava` calls this method with each mask, and always with the arguments `"Bo"` and `'?'`. On the test Mac:

```text
mask 00: Hello Bo?
mask 01: Hello Ana?
mask 10: Hello Bo!
mask 11: Hello Ana!
```

Normal Java code cannot do this. `javac` does not show synthetic methods to your code, so the demo uses reflection.

The defaults are in the library, and not in the caller. When you change a default in the library, a compiled Kotlin caller gets the new value. A `const val` is the opposite: its value is in the class of each caller.

`@JvmOverloads` gives Java one more method for each missing argument, from the right: `greet(String)` and `greet()`. You use it in the lab.

Next action: run the box below, and say the mask of `greet()` before you look."""
L5 = ("The compiled call of greet with only Bo. Four values: Bo for name, 0 for punct, the mask 2, and null. The mask 2 is the bits one zero. "
      "Bit 0 is 0: the name is there, so Bo stays. Bit 1 is 1: punct is missing, so the method takes the exclamation mark.")
def mask(wide):
    vals = [('"Bo"', "name", "peach"), ("0", "punct", "ghost"), ("2", "mask", "butter"), ("null", "not used", "ghost")]
    if wide:
        s = Svg(700, 176, L5)
        for i, (v, n, hue) in enumerate(vals):
            x = 80 + i * 138
            s.text(x + 63, 18, n, "cap")
            s.card(x, 28, 126, 38, v, hue)
        mx = 80 + 2 * 138 + 63
        s.line(mx - 20, 70, 220, 118, "ln", True); s.line(mx + 10, 70, 480, 118, "ln", True)
        s.card(80, 122, 250, 44, "bit 0 is 0", "stone", sub="name is there: keep \"Bo\"")
        s.card(370, 122, 250, 44, "bit 1 is 1", "acc", sub="punct is missing: take '!'")
        return s.svg()
    s = Svg(340, 158, L5)
    for i, (v, n, hue) in enumerate(vals):
        x = 10 + i * 81
        s.text(x + 38, 18, n, "cap sm")
        s.card(x, 28, 76, 36, v, hue)
    mx = 10 + 2 * 81 + 38
    s.line(mx - 14, 68, 96, 94, "ln", True); s.line(mx + 8, 68, 246, 94, "ln", True)
    s.card(10, 99, 154, 48, "bit 0 is 0", "stone", sub="name: keep \"Bo\"")
    s.card(176, 99, 154, 48, "bit 1 is 1", "acc", sub="punct: take '!'")
    return s.svg()
FIG5 = figure("The mask 2 says that only the second argument is missing",
              "The four values that Kotlin passes for `greet(\"Bo\")`.",
              mask(True), mask(False),
              "From `javap -c` of `DefaultArgsKt` on the test Mac: kotlinc 2.4.21.")

# ------------------------------------------------------------------ the record
L = {
 "id": "cls-02", "format": 2,
 "title": "Reading bytecode: javap, the operand stack and Kotlin's output",
 "minutes": 70,
 "goal": "By the end, you can read a class file with `javap`, and follow the operand stack of a method by hand. You can also read a descriptor, and find the members that the Kotlin compiler wrote for Java callers.",
 "before": [{"id": "cls-01", "idea": "The JVM loads a class, checks its instructions, and connects its names at the first use."},
            {"id": "conc-03", "idea": "`count++` is a read, an add and a write, so two threads can lose an update."},
            {"id": "gen-08", "idea": "The compiler checks a type argument, and then the JVM does not see it."}],
 "warmup": {
  "q": "A Kotlin class has `class Actor { companion object { val HOME_STAGE = \"Main Stage\" } }`. How does Java code read the value?",
  "options": ["`Actor.HOME_STAGE`", "`Actor.Companion.getHOME_STAGE()`", "`Actor.getHOME_STAGE()`", "`new Actor().getHOME_STAGE()`"],
  "answer": 1,
  "why": "`KotlinShapes` printed a private field in `Actor`, and a public getter in `Actor$Companion`. So Java must go through the companion. With `const val` or `@JvmField`, the field itself is public, and `Actor.HOME_STAGE` works. `@JvmStatic` gives a static getter in `Actor`."
 },
 "sections": [
  {"h": "`javap` prints the instructions of a class file", "body": S0, "figure": FIG0,
   "refs": [{"title": "The javap command (JDK 25)", "url": JAVAP, "kind": "docs"}],
   "try": {"title": "One method from two compilers", "minutes": 5,
    "steps": [f"From the `labs` folder, run `{run('StackDemo')}`. Gradle compiles the two classes.",
              "Run the two commands of the box. Find `seconds` in each output.",
              "Find `describe` in each output. Write the instruction that only Kotlin has at the start.",
              "Run the first command with `-v` and not `-c`. Find `major version`."],
    "code": bash("javap -c -p " + CLS("StackDemo"), "javap -c -p " + CLS("StackDemoKt", "kotlin")),
    "expect": "The demo prints `400 seconds`. In the Kotlin `describe`, the first lines load `unit` and call `Intrinsics.checkNotNullParameter`: the check for `null`. The class has two `main` methods, yours and one with `String[]` that calls it. `-v` prints `major version: 65`."}},
  {"h": "The operand stack: each instruction works on a pile", "body": S1, "figure": FIG1,
   "refs": [{"title": "JVM Specification SE 25, chapter 6: the instructions", "url": JVMS6, "kind": "docs"}],
   "try": {"title": "Predict two instructions", "minutes": 5,
    "steps": ["In `StackDemo.java` and `StackDemo.kt`, change the end of `seconds` to `/ 1_000 + 30`.",
              "Before you compile, write the instructions that you expect between `ldiv` and `lreturn`, for each compiler.",
              f"Run `{run('StackDemo')}`, and then the two commands of the box. Compare.",
              "Find `nextCue` in the two outputs, and count its instructions. Then change `seconds` back."],
    "code": bash("javap -c -p " + CLS("StackDemo"), "javap -c -p " + CLS("StackDemoKt", "kotlin")),
    "expect": "`javac` adds `ldc2_w // long 30l` and `ladd`. `kotlinc` adds `bipush 30`, `i2l` and `ladd`. The demo prints `430 seconds`. `nextCue` has four instructions before `return` from `javac`, and six from `kotlinc`."}},
  {"h": "The constant pool: the names behind the numbers", "body": S2, "figure": FIG2,
   "refs": [{"title": "JVM Specification SE 25, chapter 4: The class File Format", "url": JVMS4, "kind": "docs"}],
   "try": {"title": "Follow a call by hand", "minutes": 4,
    "steps": ["Run the command of the box. The table starts at `Constant pool:`.",
              "Find the `Methodref` with `describe`. Write the two numbers that it points to.",
              "Follow each number until you get to a `Utf8` entry.",
              "Find `stack=` and `locals=` for `main`. Say which value takes two slots."],
    "code": bash("javap -v " + CLS("StackDemo")),
    "expect": "Entry 28 is the `Methodref`, and it points to 16 and 29. You get to `describe` (30) and to `(Ljava/lang/String;J)Ljava/lang/String;` (31). `main` has `stack=4, locals=3`: the `long` with the name `fade` takes two slots. Your numbers can be different after a change of the source."}},
  {"h": "Descriptors: the types of a method in a few letters", "body": S3, "figure": FIG3,
   "try": {"title": "From letters to a method", "minutes": 3,
    "steps": ["Write `([Ljava/lang/String;)V` as a Java method with the name `main`.",
              "Write the descriptor of `static int count(String name, long[] times, boolean loud)`.",
              "Run the command of the box. It prints the descriptor of each method.",
              "Find the descriptor of `greet$default`, and name its four parameters."],
    "code": bash("javap -s -p " + CLS("KotlinShapesKt", "kotlin")),
    "expect": "The first one is `void main(String[] args)`. The second one is `(Ljava/lang/String;[JZ)I`. The box prints `descriptor: (Ljava/lang/String;CILjava/lang/Object;)Ljava/lang/String;` for `greet$default`: a `String`, a `char`, an `int` and an `Object`."}},
  {"h": "What Kotlin wrote for you: getters and the Companion", "body": S4, "figure": FIG4,
   "refs": [{"title": "Calling Kotlin from Java", "url": INTEROP, "kind": "docs"}],
   "try": {"title": "The Kotlin class, as Java sees it", "minutes": 5,
    "steps": ["Read the class `Actor` in the code of the box. Write the members that you expect in `Actor` and in `Actor$Companion`.",
              "Run the command of the box, and compare.",
              f"Run `{run('KotlinShapesJava')}`. It calls the same classes from Java.",
              "In `KotlinShapesJava.java`, remove the `//` before `ana.setLines(5);`, and run it again. Then put it back."],
    "code": {"lang": "kotlin", "title": "KotlinShapes.kt", "src": read(f"{SRC}/demo/{K}/KotlinShapes.kt"), "run": run("KotlinShapesKt"), "file": f"{SRC}/demo/{K}/KotlinShapes.kt",
             "alt": {"lang": "java", "title": "KotlinShapesJava.java", "src": read(f"{SRC}/demo/{P}/KotlinShapesJava.java"), "run": run("KotlinShapesJava"), "file": f"{SRC}/demo/{P}/KotlinShapesJava.java"}},
    "expect": "`Actor` has `MAX_ROLES`, a private `HOME_STAGE`, a public `dressingRoom`, `getLines()` with no setter, a static `hire`, and `access$getHOME_STAGE$cp()`. `Actor$Companion` has `getHOME_STAGE`, `guest` and `hire`. With the setter line, the compiler stops: `cannot find symbol`, `method setLines(int)`."}},
  {"h": "Default arguments: a second method with a mask", "body": S5, "figure": FIG5,
   "try": {"title": "Say the mask", "minutes": 4,
    "steps": ["Write the mask for `greet()`, for `greet(\"Bo\")`, and for `greet(punct = '?')`.",
              f"Run `{run('DefaultArgsKt')}`, and then run the command of the box.",
              "Find the number before the last `aconst_null` in `greetNobody`, `greetBo` and `greetMark`.",
              "Look at `greetAll`. Say which method it calls, and why it has no mask."],
    "code": bash("javap -c -p " + CLS("DefaultArgsKt", "kotlin")),
    "expect": "The masks are 3, 2 and 1. `greetNobody` has `iconst_3`, `greetBo` has `iconst_2`, and `greetMark` has `iconst_1`. `greetAll` calls `greet` directly, because each argument is there. The demo prints `Hello Ana!`, `Hello Bo!`, `Hello Ana?` and `Hello Bo?`."}}
 ],
 "analogy": "Picture the stage manager of a theatre with a prompt book. It is a copy of the script in a short code, such as \"LX 14 GO\" for a change of the light. The audience never sees it. But when a light comes too late, the prompt book tells you why, and the script does not. A class file is the prompt book of your source.\n\nA stagehand works from it at a small desk. On the wall are hooks with numbers: the local variable slots. On the desk is a pile of cards: the operand stack. Each line of the book says to take one or two cards from the top, do one job, and put a card back.\n\nThe picture breaks in one place. A person can look at each card of the pile. An instruction sees only the top ones. And no real card takes two places because its number is large.",
 "in_your_world": "You meet this when a Java service uses a Kotlin library, and the method that you see in its source does not exist for Java. `javap -p` on the class of the library gives the answer in one minute.\n\nYou also meet it after an update. A service compiles, starts, and then stops with `NoSuchMethodError` and a text such as `book(Ljava/lang/String;)V`. Read the descriptor, run `javap -s` on the new version, and compare the two.",
 "mistake": "The usual mistake is to test a Kotlin API only from Kotlin. Each call works there, because `kotlinc` knows the companion, the defaults and the masks. The first Java caller then finds no static method and no constant.\n\nTo fix it, run `javap -p` on each public class. Then add what is missing. Use `const val` for a constant, and `@JvmStatic` for a function. Use `@JvmOverloads` for default arguments, and `@Throws` for an exception that Java must catch.",
 "compare": {
  "title": "One API, written in Java and made by Kotlin",
  "java": {"title": "Performer.java (by hand)", "src": "public final class Performer {\n    public static final int MAX_SHOWS = 8;\n\n    private final String name;\n    private int shows;\n\n    public Performer(String name) { this.name = name; }\n\n    public static Performer sign(String name) { return new Performer(name); }\n\n    public int getShows() { return shows; }\n\n    public int book(int count) { return book(count, \"Main Stage\"); }\n    public int book(int count, String stage) {\n        shows += count;\n        return shows;\n    }\n}"},
  "kotlin": {"title": "Performer.kt", "src": "class Performer(val name: String) {\n    var shows: Int = 0\n        private set\n\n    @JvmOverloads\n    fun book(count: Int, stage: String = \"Main Stage\"): Int {\n        shows += count\n        return shows\n    }\n\n    companion object {\n        const val MAX_SHOWS = 8\n        @JvmStatic fun sign(name: String) = Performer(name)\n    }\n}"},
  "note": "A Java caller writes the same code for the two classes: `Performer.sign(\"ana\").book(2)`.\n\nThe Kotlin class has more members: the field `Companion`, the class `Performer$Companion` with its own `sign`, and the synthetic `book$default`. It also checks each parameter for `null`. `new Performer(null)` gives an exception in Kotlin, and the Java class accepts it.\n\nThe Java class is `final` because the source says so. The Kotlin class is `final` because the source does not say `open`."
 },
 "worked": {
  "title": "Read the strange names in a stack trace",
  "steps": [
   {"say": "The theatre reads a list of actors in Java, and hires each one through the Kotlin class `Actor`. `ImportCast` stops with this trace on the test Mac. Say what each line is, from the bottom to the top, before you read on.",
    "code": "Exception in thread \"main\" java.lang.NullPointerException: Parameter specified as non-null is null:\n        method workbench.bytecode.l02.Actor$Companion.hire, parameter name\n\tat workbench.bytecode.l02.Actor$Companion.hire(KotlinShapes.kt)\n\tat workbench.bytecode.l02.Actor.hire(KotlinShapes.kt)\n\tat workbench.bytecode.l02.ImportCast.lambda$main$0(ImportCast.java:13)\n\tat java.base/java.util.Arrays$ArrayList.forEach(Arrays.java:4264)\n\tat workbench.bytecode.l02.ImportCast.main(ImportCast.java:12)", "lang": "text"},
   {"say": "`lambda$main$0` is the body of the lambda: `javac` made a private method from it. It calls `Actor.hire`, the static method that `@JvmStatic` gives. That method only calls `Actor$Companion.hire`, where your Kotlin code is.",
    "code": jv("ImportCast", "rows.forEach", "});"), "lang": "java", "alt_code": kt("ImportCast", "for (row in", "println") + "\n}", "alt_lang": "kotlin"},
   {"say": "The two Kotlin lines have no line number. The code that stopped there is not from your source: it is the `null` check and the bridge to the companion. The message gives the rest: the parameter `name` was `null`. The second row of the list has no name.",
    "code": "0: aload_1\n1: ldc           #17     // String name\n3: invokestatic  #23     // Method kotlin/jvm/internal/Intrinsics.checkNotNullParameter:(Ljava/lang/Object;Ljava/lang/String;)V", "lang": "text"},
   {"say": "Repair it where the `null` comes in. The Kotlin twin stops one step before: `kotlinc` also checks a value from Java code in the caller. Its message is `getProperty(...) must not be null`.",
    "code": "for (Row r : rows) {\n    if (r.name() == null) {\n        System.out.println(\"row with no name, not hired\");\n        continue;\n    }\n    Actor a = Actor.hire(r.name());\n    System.out.println(\"hired \" + a.getName());\n}", "lang": "java",
    "alt_code": "for (row in listOf(\"row.1\", \"row.2\")) {\n    val name: String? = file.getProperty(row)\n    if (name == null) {\n        println(\"row with no name, not hired\")\n        continue\n    }\n    println(\"hired ${Actor.hire(name).name}\")\n}", "alt_lang": "kotlin"}
  ]
 },
 "lab": {
  "title": "Give Java callers the API that they need",
  "minutes": 15,
  "files": ["labs/bytecode/src/main/kotlin/workbench/bytecode/l02/Performer.kt"],
  "run": "./gradlew :bytecode:test --tests 'workbench.bytecode.l02.*'",
  "steps": [
   "Run the tests from the `labs` folder. Of 7 tests, 6 fail. Each test looks for one member of `Performer` that Java needs.",
   "Run `javap -p bytecode/build/classes/kotlin/main/workbench/bytecode/l02/Performer.class`. Write where `MAX_SHOWS` and `sign` are now.",
   "Do the points 1 to 3 in `Performer.kt`: the constant, the static `sign`, and `book` with one argument.",
   "Do the points 4 to 6: no public setter for `shows`, `isResting()`, and the `IOException` that Java can catch.",
   "Run the tests again, until all 7 pass. Then run `javap -p` again, and compare it with your notes."
  ],
  "hints": [
   "Point 1 is `const val`. Point 2 is `@JvmStatic`. Point 3 is `@JvmOverloads`.",
   "`private set` goes on its own line, directly below the property.",
   "A property with the name `isResting` gives `isResting()` and `setResting(boolean)`. For the exception, use `@Throws(IOException::class)`."
  ],
  "done_when": "All 7 tests in `PerformerShapeTest` pass, and `javap -p` shows `public static final int MAX_SHOWS` in `Performer`."
 },
 "drill": {
  "title": "From bytecode back to the source",
  "minutes": 4,
  "prompt": "Close this page. A static method has the descriptor `(J)I` and these instructions: `lload_0`, `ldc2_w // long 1000l`, `lrem`, `l2i`, `ireturn`. Write the Java method and the Kotlin function. Then say what is on the pile after each instruction.",
  "answer": {
   "lang": "java",
   "src": "// lload_0: the long | ldc2_w: the long, 1000 | lrem: the remainder (long) | l2i: the remainder (int) | ireturn: empty\nstatic int cueNumber(long cueId) {\n    return (int) (cueId % 1_000);\n}",
   "alt": {"lang": "kotlin", "src": "// kotlinc writes the same five instructions, because of the L.\n// With % 1_000 and no L, it writes sipush 1000 and i2l in place of ldc2_w.\nfun cueNumber(cueId: Long): Int = (cueId % 1_000L).toInt()"}
  }
 },
 "recap": [
  "`javap -c -p` prints the instructions of a class file, and `-v` also prints the version, the sizes and the constant pool.",
  "Each instruction takes values from the operand stack and puts its result back. A `long` or a `double` takes two slots.",
  "A number such as `#15` is an entry of the constant pool. Follow it to three texts: the class, the name and the types.",
  "A descriptor has the types of the parameters and the result. `J` is `long`, `Z` is `boolean`, and no name is there.",
  "Java sees what `kotlinc` wrote. The getter of a plain `val` of a companion is in `Actor.Companion`, and a `const val` is a field of `Actor`.",
  "A default argument is in a second method with a mask. Java needs `@JvmOverloads` to use it."
 ],
 "quiz": [
  {"q": "`javap` shows this static method: `iload_0`, `iload_1`, `imul`, `iconst_1`, `iadd`, `ireturn`. Which source gives it, with the parameters `int a, int b`?",
   "options": ["`return a * b + 1;`", "`return a + b * 1;`", "`return (a + 1) * b;`", "`return a * (b + 1);`"], "answer": 0,
   "why": "Follow the pile: a, b, then the product, then the product and 1, then the sum. For `a * (b + 1)`, the instructions `iconst_1` and `iadd` come before `imul`."},
  {"q": "Which Java method has the descriptor `(Ljava/lang/String;[JZ)V`?",
   "options": ["`void m(String s, long j, boolean z)`", "`boolean m(String s, long[] times)`", "`void m(String[] s, int j, char z)`", "`void m(String s, long[] t, boolean z)`"], "answer": 3,
   "why": "`Ljava/lang/String;` is a `String`, `[J` is an array of `long`, and `Z` is a `boolean`. The `V` after the parenthesis is `void`."},
  {"q": "A Kotlin library has `fun book(show: String, stage: String = \"Main Stage\")`. A Java caller writes `desk.book(\"Hamlet\")`. What occurs?",
   "options": ["It compiles, and the stage is \"Main Stage\"", "It compiles, and the stage is `null` when it runs", "It does not compile, if the function has no `@JvmOverloads`", "It stops with `NoSuchMethodError` when it runs"], "answer": 2,
   "why": "`kotlinc` writes `book(String, String)` and the synthetic `book$default`. `javac` does not show the synthetic one to your code. `@JvmOverloads` adds `book(String)`."},
  {"q": "A Java annotation needs a value from Kotlin: `@Timeout(Show.DELAY_MS)`. In Kotlin, it is `companion object { val DELAY_MS = 120L }`. What do you change?",
   "options": ["Add `@JvmStatic` to the property", "Change it to `const val DELAY_MS = 120L`", "Add `@JvmField` to the property", "Move it to a `val` outside the class"], "answer": 1,
   "why": "An argument of an annotation must be a constant for the compiler. `const val` gives a `public static final long` with a constant value. `@JvmField` gives a public field, but not a constant. `@JvmStatic` gives a method."},
  {"q": "`count++` on a static field is `getstatic`, `iconst_1`, `iadd`, `putstatic`. When can another thread cause a lost update?",
   "options": ["Only between `iadd` and `putstatic`", "Never, because one line of Java is one step", "At each point after `getstatic` and before `putstatic`", "Only before `getstatic`"], "answer": 2,
   "why": "`getstatic` copies the field to the pile of this thread. The thread then works with its copy. Each write of another thread before `putstatic` is lost, because `putstatic` writes over it.",
   "from": "conc-03"}
 ],
 "flashcards": [
  {"front": "Which flags of `javap` show private members, instructions, and the constant pool?", "back": "`-p`, `-c` and `-v`."},
  {"front": "What do `J` and `Z` mean in a descriptor?", "back": "`J` is `long`, and `Z` is `boolean`."},
  {"front": "In `static long f(long a, int b)`, which instruction loads `b`?", "back": "`iload_2`. The `long` takes the slots 0 and 1."},
  {"front": "A companion has `val X = 1`. How does Java read it? And with `const val`?", "back": "`Outer.Companion.getX()`. With `const val`: `Outer.X`."},
  {"front": "What does `kotlinc` write for a function with a default argument?", "back": "The function, and a synthetic `name$default` with a mask. Each bit of the mask says that one argument is missing."},
  {"front": "How does Java see `lateinit var dressingRoom: String`?", "back": "As a public field, and also as a getter and a setter."},
  {"front": "What do `lambda$main$0` and `access$getX$cp` in a trace mean?", "back": "The compiler made them. The first is the body of a lambda in `main`. The second lets the companion reach a private field."}
 ],
 "terms": [
  {"term": "javap", "plain": "The tool of the JDK that prints the members, the instructions and the constant pool of a class file."},
  {"term": "Bytecode", "plain": "The short instructions in a class file. The JVM runs them."},
  {"term": "Operand stack", "plain": "The pile of values of one call. Instructions take their values from it and put results on it."},
  {"term": "Local variable slots", "plain": "The places with numbers for the parameters and the local variables of one call."},
  {"term": "Constant pool", "plain": "The table of a class file with each name, text and large number that the code uses."},
  {"term": "Descriptor", "plain": "The types of a method or a field in short letters, such as `(JI)J`."},
  {"term": "Synthetic", "plain": "Made by the compiler, with no line in your source."},
  {"term": "Mask", "plain": "A number whose bits each answer one yes or no question."}
 ],
 "explain_back": {
  "prompt": "A person on your team writes Java and says: \"`Performer` has a constant and a default argument, and my code can use neither.\" Explain what the Kotlin compiler wrote, and how you check and repair it.",
  "answer": "A plain `val` in a companion becomes a private field in `Performer`, and a getter in `Performer.Companion`. So Java must write `Performer.Companion.getMAX_SHOWS()`. A default argument is in a synthetic method, `book$default`, and the Java compiler does not show it. I run `javap -p` on `Performer.class` and on `Performer$Companion.class` to see the real members. Then I change the Kotlin source: `const val` for the constant, and `@JvmOverloads` for the default. I run `javap -p` again to make sure."
 },
 "deeper": {
  "minutes": 5,
  "body": "Where does Kotlin keep the facts that the JVM does not know? `String` and `String?` have the same descriptor, and a getter does not say that it belongs to a property.\n\nRun this from the `labs` folder, and look at the end of the output:\n\n```bash\njavap -v " + CLS("Actor", "kotlin") + "\n```\n\nYou find the annotation `kotlin.Metadata` with `mv=[2,4,0]` and `k=1`. On the test Mac, the first is the version of the format from kotlinc 2.4.21. The field `d2` has names that you know: `Actor`, `name`, `getName`, `lines`, `isSpeaking`. The field `d1` is the same information in a binary format. The Kotlin compiler reads this annotation when it compiles against the class. The JVM ignores it.\n\nFor a Kotlin program, this is a reason to keep the annotation when a tool makes the jar smaller. Without it, the class is only a Java class."
 },
 "sources": [
  {"title": "JVM Specification SE 25, chapter 4: The class File Format", "url": JVMS4},
  {"title": "JVM Specification SE 25, chapter 6: The Java Virtual Machine Instruction Set", "url": JVMS6},
  {"title": "The javap command (JDK 25)", "url": JAVAP},
  {"title": "Calling Kotlin from Java", "url": INTEROP},
  {"title": "kotlin.Metadata (Kotlin standard library)", "url": "https://kotlinlang.org/api/core/kotlin-stdlib/kotlin/-metadata/"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/cls02_stage.py)
from cls02_stage import STAGE
L["stage"] = STAGE
save(L, 5.9)
