"""Lesson cls-06, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cls-06.py

Each output in this lesson comes from a run of a lab demo, or of javap on its class file, on the test Mac
(Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21). The runs, the sources and the choice of each figure are in
brief/retrofit/cls-06.md.
The programs for the ClassFile API are single files in labs/bytecode/preview, because the labs compile for Java 21.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, flow, sequence, tw

UNIT = "l06"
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

PV = "labs/bytecode/preview"
def pcut(name, first, last):
    """As cut(), for a single-file program in labs/bytecode/preview."""
    rows = read(f"{PV}/{name}").splitlines()
    a = next(i for i, r in enumerate(rows) if first in r)
    b = next(i for i, r in enumerate(rows) if i >= a and last in r)
    return textwrap.dedent("\n".join(rows[a:b + 1]))
def krun(name):
    jar = "bytecode/build/cf" + name.replace("ClassFile", "").lower() + ".jar"
    return f"kotlinc bytecode/preview/{name}.kt -jvm-target 21 -include-runtime -d {jar} && java -jar {jar}"
def preview(name):
    d = {"lang": "java", "title": f"{name}.java (JDK 24 or later)", "src": read(f"{PV}/{name}.java"), "run": f"java bytecode/preview/{name}.java", "file": f"{PV}/{name}.java"}
    d["alt"] = {"lang": "kotlin", "title": f"{name}.kt (JDK 24 or later)", "src": read(f"{PV}/{name}.kt"), "run": krun(name), "file": f"{PV}/{name}.kt"}
    return d
FADE = "bytecode/build/classes/java/demo/workbench/bytecode/l06/FadeStep.class"
PKG = "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/classfile/package-summary.html"
JEP = "https://openjdk.org/jeps/484"
JVMS = "https://docs.oracle.com/javase/specs/jvms/se25/html/jvms-4.html"
BBR = "https://github.com/raphw/byte-buddy"
LMF = "https://raw.githubusercontent.com/openjdk/jdk/jdk-24-ga/src/java.base/share/classes/java/lang/invoke/InnerClassLambdaMetafactory.java"

# ------------------------------------------------------------------ part 1 (the video is at this index)
S0 = """To find the Java version of a class file, read its first eight bytes. You need no library.

A class file is an array of bytes with a fixed order. `ClassFileHeader` prints the start of three class files. This is `java.lang.Object` from JDK 25:

```text
ca fe ba be   00 00   00 45   00 73
```

- `ca fe ba be` is the magic number. Each class file starts with it.
- `00 00` is the minor version. It is nearly always 0.
- `00 45` is the major version. It is 69 in decimal.
- `00 73` is the size of the constant pool. It is 115.

From Java 5 on, the Java version is the major version minus 44. So 69 is Java 25. The classes of this lab have `00 41`, which is 65. That is Java 21, because the build compiles for Java 21.

A JVM accepts its own version and each older one. For a newer class file, it throws `UnsupportedClassVersionError`. The worked example below starts with this error.

The large byte of each number comes first. `DataInputStream` reads numbers in this order, so the four fields are four calls:

""" + pair(jv("ClassFileHeader", "int magic", "int poolCount"), kt("ClassFileHeader", "val magic", "val poolCount")) + """

`readInt` reads four bytes, and `readUnsignedShort` reads two.

After these ten bytes comes the constant pool: the table of names and constants from the lesson on bytecode. Then come the flags, the name of the class, its parent, its interfaces, its fields, its methods and its attributes. An attribute is a block of extra data, such as the line numbers.

Next action: run the box below, and change each major version to a Java version."""
CELLS = [("ca fe ba be", "magic number", "stone", 4), ("00 00", "minor: 0", "stone", 2), ("00 45", "major: 69", "acc", 2), ("00 73", "pool size: 115", "sky", 2)]
L0 = ("The first ten bytes of java.lang.Object from JDK 25. Four bytes, ca fe ba be, are the magic number. Two bytes, 00 00, are the minor version. Two bytes, 00 45, are the major version 69. Two bytes, 00 73, are the size of the constant pool, 115.")
def header(wide):
    if wide:
        s = Svg(700, 78, L0); x = 18
        for (b, t, hue, n) in CELLS:
            w = 244 if n == 4 else 132
            s.card(x, 10, w, 36, b, hue); s.text(x + w / 2, 66, t, "cap"); x += w + 8
        return s.svg()
    s = Svg(340, 184, L0)
    for i, (b, t, hue, n) in enumerate(CELLS):
        s.card(50, 8 + i * 43, 130, 34, b, hue); s.text(198, 30 + i * 43, t, "cap", "start")
    return s.svg()
FIG0 = figure("Bytes 7 and 8 give the Java version: 69 minus 44 is 25",
              "The first ten bytes of `java.lang.Object`, as hexadecimal numbers.",
              header(True), header(False),
              "From `ClassFileHeader` with JDK 25.0.5 on the test Mac. With JDK 21, the major version is `00 41`.")

# ------------------------------------------------------------------ part 2
S1 = """To go through the constant pool, read one tag at a time. The tag is the first byte of an entry, and it tells you how many bytes follow.

There is no separator between two entries. To find entry 9, you must first read all the entries before it. Some of the tags are:

| Tag | Entry | Bytes after the tag |
|---|---|---|
| 1 | `Utf8`, a text | 2 for the length, and then the text |
| 7 | `Class` | 2: the number of the entry with its name |
| 9, 10 | `Fieldref`, `Methodref` | 4: two numbers of entries |
| 5, 6 | `Long`, `Double` | 8, and the entry takes two numbers |

`FadeStep` is a small class with the constant `1_000L`. `javap -v` shows this part of its pool:

```text
   #6 = Utf8               ()V
   #7 = Long               1000l
   #9 = Fieldref           #10.#11        // java/lang/System.out:Ljava/io/PrintStream;
```

There is no entry 8. A `Long` and a `Double` take two numbers, and nobody can use the second one. The specification of the JVM calls this rule a poor choice, but it cannot change now.

Do not forget it in your own reader. We removed this rule from the solution of the lab, and gave it `FadeStep`. On the test Mac, it stopped with `unknown constant pool tag 0 at index 56`.

The class has 57 as its pool size, so the last number is 56. The reader counted each later entry one too low. At the end, it looked for one more entry, and it read the flags of the class as a tag. So the message comes far from the bug.

Next action: find entry 7 with your own eyes in the box below."""
ROWS = [("#6", "01", "00 03 28 29 56", "Utf8, 3 letters: ()V", "Utf8: ()V"), ("#7", "05", "00 00 00 00 00 00 03 e8", "Long: 1000", "Long: 1000"),
        ("#8", None, "no bytes", "the second number of the Long", "second number"), ("#9", "09", "00 0a 00 0b", "Fieldref: #10 and #11", "Fieldref: 10, 11")]
L1 = ("Entries 6 to 9 of the constant pool of FadeStep. Entry 6 has the tag 01 and five bytes. Entry 7 has the tag 05 and eight bytes, the long 1000. Entry 8 has no bytes: it is the second number of the Long. Entry 9 has the tag 09 and four bytes.")
def pool(wide):
    if wide:
        s = Svg(700, 190, L1)
        s.text(143, 16, "tag", "cap"); s.text(293, 16, "bytes after the tag", "cap")
        for i, (n, t, b, d, _) in enumerate(ROWS):
            y = 26 + i * 41
            s.text(78, y + 21, n, "lbl")
            if t: s.card(118, y, 50, 32, t, "butter"); s.card(176, y, 234, 32, b, "sky")
            else: s.card(118, y, 292, 32, b, "acc")
            s.text(430, y + 21, d, "cap", "start")
        return s.svg()
    s = Svg(340, 262, L1)
    for i, (n, t, b, _, d) in enumerate(ROWS):
        y = 24 + i * 60
        s.text(24, y + 21, n, "lbl"); s.text(48, y - 6, d, "cap", "start")
        if t: s.card(48, y, 44, 32, t, "butter"); s.card(98, y, 226, 32, b, "sky")
        else: s.card(48, y, 276, 32, b, "acc")
    return s.svg()
FIG1 = figure("A `Long` has nine bytes and takes two numbers",
              "Four entries of the constant pool of `FadeStep`. The first byte of an entry is its tag.",
              pool(True), pool(False),
              "From `xxd` and `javap -v` on the test Mac, with the class file that `javac` wrote.")

# ------------------------------------------------------------------ part 3
S2 = """On JDK 24 or later, let the JDK read the class file for you. The package `java.lang.classfile` is its own library for class files.

This ClassFile API is final since JDK 24, so JDK 25 needs no flag. The labs compile for JDK 21, which does not have it. So the programs are single files in `labs/bytecode/preview`, and `java` runs them directly. On JDK 21, they stop with `package java.lang.classfile does not exist`.

You give `parse` the bytes, and you get a `ClassModel`:

""" + pair(pcut("ClassFileTour.java", "ClassModel cm =", "ClassModel cm =") + "\n\n" + pcut("ClassFileTour.java", "for (MethodModel m", "+ invokes);") + "\n}",
           pcut("ClassFileTour.kt", "val cm =", "val cm =") + "\n\n" + pcut("ClassFileTour.kt", "for (m in cm", "invokes=$invokes") + "\n}") + """

A model describes one thing: a class, a field, a method, or the code of a method. It cannot change. You can also go through a model as a list of **elements**. The elements of a class are its fields, its methods and its attributes. The elements of a code model are the instructions, and also labels and line numbers.

Each instruction is an object with a type, such as `InvokeInstruction` or `ConstantInstruction`. So you ask for the type, and not for a number.

`ClassFileTour` counts the calls in each method of `StackDemo`. On the test Mac:

```text
workbench/bytecode/l02/StackDemo extends java/lang/Object, major 65
  <init>()V  invokes=1
  seconds(JI)J  invokes=0
  describe(Ljava/lang/String;J)Ljava/lang/String;  invokes=0
  main([Ljava/lang/String;)V  invokes=3
  nextCue()V  invokes=0
```

Look at `describe`. It makes a text with `+`, and its count is 0. The box asks you why.

The names come back as entries of the constant pool. So you write `methodName().stringValue()` to get a text.

Next action: run the box below, and explain the 0 of `describe`."""
L2 = ("A tree with three levels. The class model StackDemo has elements: the field cues, the method seconds, the method main, and an attribute. The method seconds has a code model. Its elements are the instructions lload_0, iload_2, i2l, lmul and more.")
def tree(wide):
    if wide:
        s = Svg(700, 214, L2)
        s.card(260, 6, 180, 44, "ClassModel", "stone", sub="StackDemo")
        top = [(20, 150, "field", "cues", "sky"), (190, 170, "MethodModel", "seconds", "acc"), (380, 150, "MethodModel", "main", "sky"), (550, 130, "Attribute", "SourceFile", "sky")]
        s.line(350, 50, 350, 64, "axis"); s.line(95, 64, 615, 64, "axis")
        for x, w, t, b, h in top:
            s.line(x + w / 2, 64, x + w / 2, 78, "axis"); s.card(x, 78, w, 46, t, h, sub=b)
        s.line(275, 124, 275, 146, "axis"); s.line(75, 146, 625, 146, "axis")
        for i, t in enumerate(["lload_0", "iload_2", "i2l", "lmul", "and 8 more"]):
            x = 20 + i * 135
            s.line(x + 60, 146, x + 60, 160, "axis"); s.card(x, 160, 120, 34, t, "mint")
        return s.svg()
    s = Svg(340, 292, L2)
    s.card(29, 6, 150, 44, "ClassModel", "stone", sub="StackDemo")
    s.line(47, 50, 47, 184, "axis")
    for i, (t, b, h) in enumerate([("field", "cues", "sky"), ("MethodModel", "main", "sky"), ("MethodModel", "seconds", "acc")]):
        y = 58 + i * 52
        s.line(47, y + 22, 65, y + 22, "axis"); s.card(65, y, 150, 44, t, h, sub=b)
    s.line(83, 206, 83, 270, "axis")
    for i, (a, b) in enumerate([("lload_0", "iload_2"), ("i2l", "lmul")]):
        y = 214 + i * 38
        s.line(83, y + 15, 101, y + 15, "axis"); s.card(101, y, 100, 30, a, "mint"); s.card(211, y, 100, 30, b, "mint")
    return s.svg()
FIG2 = figure("A model is a list of elements, and an element can be a model",
              "A part of `StackDemo`, as the ClassFile API gives it to you.",
              tree(True), tree(False),
              "The elements are from a run on the test Mac. The code of `seconds` has 12: seven instructions, and labels, variables and a line number.")

# ------------------------------------------------------------------ part 4
S3 = """To make a class, give `build` a name and a lambda. The library gives your lambda a builder, and you add the parts.

A `ClassBuilder` makes the class, and a `CodeBuilder` makes the body of one method. A `CodeBuilder` has one method for each instruction. So the body looks like the output of `javap -c`. This class has the method of the light fade:

""" + pair(pcut("ClassFileForge.java", "byte[] fade =", ".lreturn())"), pcut("ClassFileForge.kt", "val fade =", ".lreturn()") + "\n    }\n    // ...") + """

Read it with the pile of the lesson on bytecode. `lload(0)` puts the number of steps on the pile. The next line puts 32 on it, the milliseconds of one step. `lmul` takes the two, and puts the product back. Then `ldiv` divides by 1,000, and `lreturn` gives the result to the caller.

`build` gives you an array of bytes, and not a class. You can write it to a file, or load it:

""" + pair(pcut("ClassFileForge.java", "Class<?> c1", "Class<?> c1"), pcut("ClassFileForge.kt", "val c1", "val c1")) + """

`defineClass` loads the bytes in the package and the class loader of your own class. On the test Mac, the demo printed:

```text
built Fade: 198 bytes, major 69, verify errors []
Fade.seconds(12500) = 400
```

The major version is 69, because the API uses the version of the JDK that runs it. To write a class for Java 21, call `withVersion(65, 0)` on the class builder.

You describe types with `ClassDesc` and `MethodTypeDesc`. These are names and not loaded classes, so the class `Fade` can use a type that does not exist yet.

Kotlin has one difference. `ldc(32L)` does not compile, because a Kotlin `Long` is not a `ConstantDesc` for the compiler. Use `loadConstant(32L)`.

Next action: run the box below, and make the method give back minutes."""
L3 = ("Five stages. Your lambdas give the instructions. build makes 198 bytes. verify finds no error. defineClass makes the class Fade. The call seconds(12500) gives 400.")
F3 = [("lambdas", "6 lines", "sky"), ("bytes", "198", "acc"), ("verify", "no error", "butter"), ("a class", "defineClass", "mint"), ("a result", "400", "stone")]
FIG3 = figure("`build` gives you bytes, and not a class",
              "The way from your lambdas to the result of `Fade.seconds(12500)`.",
              flow(L3, F3), flow(L3, F3, wide=False),
              "From `ClassFileForge` with JDK 25.0.5 on the test Mac.")

# ------------------------------------------------------------------ part 5
S4 = """Call `verify` on each class that you generate, before you load it. Then test what the class computes, because `verify` cannot do that.

`build` writes what you tell it, also when it makes no sense. The demo makes a method that promises an `int` and gives back a text:

""" + pair(pcut("ClassFileForge.java", "byte[] broken", "ireturn()));"), pcut("ClassFileForge.kt", "val broken", "val broken") + "\n" + textwrap.indent(pcut("ClassFileForge.kt", '"answer"', '"answer"'), "    ") + "\n        cob.ldc(cob.constantPool().stringEntry(\"forty-two\")).ireturn()\n    }\n}") + """

There is no exception here. The error comes from the next two calls:

```text
verify(Broken): [java.lang.VerifyError: Bad type on operand stack in Broken::answer() @2 (integer_type is not assignable from java/lang/String)]
the JVM refuses Broken: Bad type on operand stack
```

The first line is the list from `verify`. It names the class, the method and the instruction: `@2` is the byte at index 2 of the code. The second line is from the JVM, when the demo loads the class. With `verify`, you find the error in a test of your tool. Without it, your user finds it.

Now remove `ldiv` from `seconds`. The class is 197 bytes, and `verify` still gives an empty list. But `seconds(12500)` gives 1000.

At `lreturn`, there are two numbers on the pile: 400,000 and 1,000. `lreturn` takes the top one, and the JVM drops the other. That is correct for the verifier. It checks that the top of the pile is a `long`, and it is.

So an empty list means that the types are correct. It does not mean that the number is correct.

Next action: remove `ldiv` in the box below, and see the two results."""
L4 = ("The pile at lreturn in two versions of seconds. With ldiv there is one number, 400, and the method gives 400. Without ldiv there are two numbers, 400000 and on top of it 1000, and the method gives 1000.")
def pile(bad):
    def draw(s, x, y):
        x += 13
        s.text(x + 225, y + 12, "pile at lreturn", "cap")
        ins = ["lmul", "push 1,000", "(no ldiv)" if bad else "ldiv", "lreturn"]
        for i, t in enumerate(ins):
            if bad and i == 2:
                s.rect(x + 10, y + i * 36, 120, 29, "ghost"); s.text(x + 70, y + i * 36 + 19, t, "cap")
            else:
                s.card(x + 10, y + i * 36, 120, 29, t, "sky")
        s.line(x + 134, y + 122, x + 160, y + 122, "ln", True)
        s.line(x + 166, y + 137, x + 284, y + 137, "axis")
        if bad:
            s.card(x + 170, y + 103, 110, 30, "400,000", "stone"); s.card(x + 170, y + 69, 110, 30, "1,000", "acc")
        else:
            s.card(x + 170, y + 103, 110, 30, "400", "mint")
    return draw
P4 = (("with ldiv: the result is 400", pile(False)), ("without ldiv: the result is 1000", pile(True)))
FIG4 = figure("The two versions have correct types, and only one is correct",
              "The last instructions of `seconds(12500)`, and what is on the pile at the end.",
              compare(L4, 140, *P4), compare(L4, 140, *P4, wide=False),
              "The results are from `ClassFileForge` on the test Mac. `verify` gives an empty list for the two.")

# ------------------------------------------------------------------ part 6
S5 = """To change a class, copy it element by element. For each element, you keep it, drop it or replace it.

A `ClassTransform` gets the elements of a class. A `CodeTransform` gets the elements of one method body. This transform makes each step of the fade 40 milliseconds in place of 32, and removes each method with a name that starts with `debug`:

""" + pair(pcut("ClassFileForge.java", "CodeTransform slower", "};") + "\n" + pcut("ClassFileForge.java", "ClassTransform transform", "byte[] v2"),
           pcut("ClassFileForge.kt", "val slower", "val v2")) .replace("\n```\n\n```kotlin", "\n```\n\n```kotlin", 1) + """

`cob.with(element)` keeps an element. If you call another method of the builder, you replace it. If you call nothing, you drop it. So a transform with an empty body removes each method of the class.

On the test Mac, the demo printed:

```text
FadeV2 methods [seconds], seconds(12500) = 500
```

`debugTrace` is gone. The fade takes 500 seconds in place of 400.

Always write the `else` branch first. Without it, the elements that you did not think of are gone.

Is a copy with no change the same file? No. `ClassFileLimits` copies `StackDemo` with a transform that keeps all. The copy has the same 1,453 bytes in number, but not the same bytes. `javap -v` shows why: two attributes changed places. So do not compare a fingerprint of the file to find out if a transform changed something.

There is one limit. The demo gives the result a new name, `FadeV2`. A class loader does not define a second class with the name `Fade`. To change a class that the JVM already loaded, you need an agent. The lesson on agents does it.

Next action: run the box below, and remove one of the two changes."""
L5 = ("The elements of Fade, and what the transform writes in FadeV2. lload 0 stays. The constant 32 becomes 40. lmul stays. The method debugTrace has no copy.")
E5 = [("lload 0", "lload 0", "keep"), ("constant 32", "constant 40", "replace"), ("lmul", "lmul", "keep"), ("debugTrace", None, "drop")]
def trans(wide):
    W = 700 if wide else 340
    w = 170 if wide else 118
    xa, xb = (90, 440) if wide else (10, 212)
    s = Svg(W, 200, L5)
    s.text(xa + w / 2, 16, "Fade", "cap"); s.text(xb + w / 2, 16, "FadeV2", "cap")
    for i, (a, b, what) in enumerate(E5):
        y = 28 + i * 43
        s.card(xa, y, w, 33, a, "sky")
        mid = (xa + w + xb) / 2
        s.text(mid, y + 10, what, "cap sm")
        if b:
            s.line(xa + w + 5, y + 19, xb - 6, y + 19, "ln", True); s.card(xb, y, w, 33, b, "acc" if what == "replace" else "sky")
        else:
            s.rect(xb, y, w, 33, "ghost"); s.text(xb + w / 2, y + 21, "nothing", "cap")
    return s.svg()
FIG5 = figure("For each element: keep it, replace it, or write nothing",
              "Four elements of `Fade`, and what the transform writes for each of them.",
              trans(True), trans(False),
              "From `ClassFileForge` on the test Mac.")

# ------------------------------------------------------------------ part 7
S6 = """Use the ClassFile API when your tool runs only on JDK 24 or later. For an older JDK, use ASM or Byte Buddy.

ASM is a library that reads and writes class files. Most frameworks have a copy of it. The format of class files gets a new major version with each JDK, two times each year. So with each new JDK, a framework needs a new ASM. The ClassFile API comes with the JDK, so it always knows the format of that JDK.

The JDK uses it for its own classes. `JdkWriterDemo` makes one proxy and one lambda. With the flag `-Xlog:class+load`, the JVM prints each class that it loads. We counted the classes of the two libraries on the test Mac:

| | Classes of ASM | Classes of the ClassFile API |
|---|---|---|
| JDK 21.0.13 | 20 | 0 |
| JDK 25.0.5 | 0 | 138 |

On JDK 25, the API writes the classes `$Proxy0` and `$$Lambda` of the lessons before this one. Between these two versions, the JDK changed in steps. The class for proxies changed in JDK 23, and the class for lambdas in JDK 24. This is from the source code, and not from a run.

Which library do you choose?

| Your task | Choose |
|---|---|
| Read or change class files, on JDK 24 or later only | the ClassFile API |
| The same, also on JDK 21 or older | ASM |
| Make a subclass or an interceptor | Byte Buddy |
| Change a class that the JVM already loaded | an agent, with one of the three |

Byte Buddy works with types and methods, and you write no instructions. It has its own copy of ASM. Its README says that it can also use the ClassFile API, to work on Java versions that are newer than the library.

Next action: run the box below, and count the classes on your JDK."""
L6 = ("Who writes the proxy class and the lambda class. On JDK 21 it is a copy of ASM in the JDK, with 20 loaded classes. On JDK 25 it is the ClassFile API, with 138 loaded classes.")
def writer(new):
    def draw(s, x, y):
        s.card(x + 65, y, 190, 48, "ClassFile API" if new else "ASM", "acc" if new else "stone", sub="138 classes" if new else "20 classes")
        s.line(x + 120, y + 52, x + 85, y + 81, "ln", True); s.line(x + 200, y + 52, x + 235, y + 81, "ln", True)
        s.card(x + 10, y + 86, 140, 34, "$Proxy0", "sky"); s.card(x + 170, y + 86, 140, 34, "$$Lambda", "sky")
    return draw
P6 = (("JDK 21", writer(False)), ("JDK 25", writer(True)))
FIG6 = figure("On JDK 25, the JDK writes its own classes with the ClassFile API",
              "The library that writes the proxy class and the lambda class, and how many of its classes load.",
              compare(L6, 124, *P6), compare(L6, 124, *P6, wide=False),
              "From `JdkWriterDemo` with `-Xlog:class+load` on the test Mac, with JDK 21.0.13 and JDK 25.0.5.")

# ------------------------------------------------------------------ the record
JW = "java -Xlog:class+load -cp bytecode/build/classes/java/demo workbench.bytecode.l06.JdkWriterDemo"
L = {
 "id": "cls-06", "format": 2,
 "title": "Generating and transforming classes with the ClassFile API",
 "minutes": 75,
 "goal": "By the end, you can read the version and the constant pool of a class file by hand. With the ClassFile API of the JDK, you can read a class, make a new one, check it, and change it with a transform.",
 "before": [{"id": "cls-02", "idea": "Instructions work on a pile, and the constant pool has the names."},
            {"id": "cls-03", "idea": "The JDK makes a class for a lambda as the program runs."},
            {"id": "cls-05", "idea": "Byte Buddy makes a subclass, and you write no instructions."}],
 "warmup": {
  "q": "The first eight bytes of `java/lang/Object.class` in your JDK are `ca fe ba be 00 00 00 45`. Which JDK is it?",
  "options": ["JDK 21", "JDK 25", "JDK 45", "The bytes do not tell you"],
  "answer": 1,
  "why": "The last two bytes are the major version. `00 45` is a hexadecimal number, and it is 69 in decimal. From Java 5 on, the Java version is the major version minus 44. So it is Java 25. JDK 21 has `00 41`, which is 65."
 },
 "sections": [
  {"h": "The first ten bytes of a class file", "body": S0, "figure": FIG0,
   "refs": [{"title": "JVM Specification SE 25, chapter 4: The class File Format", "url": JVMS, "kind": "docs"}],
   "try": {"title": "Read the version of five classes", "minutes": 3,
    "steps": [f"From the `labs` folder, run `{run('ClassFileHeader')}`.",
              f"Run `{run('ClassFileHeaderKt')}`. It also reads `kotlin.Unit` from the Kotlin library.",
              "Write each major version as a hexadecimal number and as a Java version."],
    "code": demo("ClassFileHeader"),
    "expect": "Each line starts with `ca fe ba be`. The classes of the lab are 65, Java 21. `java.lang.Object` has the version of your JDK: 69 on JDK 25. `kotlin.Unit` is 52, Java 8, so the Kotlin library works on each JDK from 8 on."}},
  {"h": "The constant pool: the tag gives the size", "body": S1, "figure": FIG1,
   "refs": [{"title": "JVM Specification SE 25, chapter 4: The class File Format", "url": JVMS, "kind": "docs"}],
   "try": {"title": "Find entry 7 by hand", "minutes": 5,
    "steps": [f"Run `{run('FadeStep')}`, so that Gradle compiles the class.",
              "Run the two commands of the box. `xxd` prints the bytes, and `javap -v` prints the names.",
              "Find the bytes `05 00 00 00 00 00 00 03 e8`. Then read the next tag, and say which entry it starts."],
    "code": bash("xxd -l 112 " + FADE, "javap -v " + FADE),
    "expect": "The bytes `05 0000 0000 0000` end the line `00000030`, and `03e8` starts the next line. `03e8` is 1,000. After it comes `09`, the tag of a `Fieldref`. In the list of `javap`, this is entry 9, and there is no entry 8. The Kotlin class `FadeStepKt` has a `Long` as its entry 7 too."}},
  {"h": "Read a class with the ClassFile API", "body": S2, "figure": FIG2,
   "refs": [{"title": "Package java.lang.classfile (Java SE 25 API)", "url": PKG, "kind": "docs"}],
   "try": {"title": "Why does `describe` have no call?", "minutes": 5,
    "steps": ["Run `./gradlew -q :bytecode:demo -Pmain=workbench.bytecode.l02.StackDemo --offline`, so that the class file is there.",
              "With JDK 24 or later, run `java bytecode/preview/ClassFileTour.java`.",
              "In the line `constant pool`, find the kind of entry that explains the 0 of `describe`."],
    "code": preview("ClassFileTour"),
    "expect": "The constant pool has `InvokeDynamicEntry=1`. The `+` in `describe` is an `invokedynamic`. The API gives it the type `InvokeDynamicInstruction`, and the filter asks for `InvokeInstruction`. `LongEntry=2` is the 1000 of `seconds` and the 32 of `main`."}},
  {"h": "Make a new class with builders", "body": S3, "figure": FIG3,
   "refs": [{"title": "Package java.lang.classfile (Java SE 25 API)", "url": PKG, "kind": "docs"}],
   "try": {"title": "Change the number in the new class", "minutes": 4,
    "steps": ["Run `java bytecode/preview/ClassFileForge.java`. Read the first two lines.",
              "In the body of `seconds`, change `.ldc(1_000L)` to `.ldc(60_000L)`. Write the new result of `seconds(12500)` before you run it.",
              "Change it back."],
    "code": preview("ClassFileForge"),
    "expect": "First 198 bytes and 400. After the change, the class has 198 bytes again, and the result is 6. The fade takes 6 minutes and 40 seconds, and `ldiv` on two `long` values drops the rest. The last line changes from 500 to 8."}},
  {"h": "`verify` checks the types, and not the result", "body": S4, "figure": FIG4,
   "refs": [{"title": "JEP 484: Class-File API", "url": JEP, "kind": "docs"}],
   "try": {"title": "A class that is correct for the verifier", "minutes": 4,
    "steps": ["In `ClassFileForge.java`, remove the line `.ldiv()`.",
              "Write what you expect for `verify errors` and for `seconds(12500)`. Then run `java bytecode/preview/ClassFileForge.java`.",
              "Put the line back."],
    "code": preview("ClassFileForge"),
    "expect": "The class has 197 bytes, and `verify errors []` does not change. `seconds(12500)` is 1000: the top number of the pile. `FadeV2` gives 1000 too. A test with one known result finds this error, and no check of the bytes does."}},
  {"h": "Change a class with a transform", "body": S5, "figure": FIG5,
   "refs": [{"title": "Package java.lang.classfile (Java SE 25 API)", "url": PKG, "kind": "docs"}],
   "try": {"title": "Drop without the change of the code", "minutes": 5,
    "steps": ["Run `java bytecode/preview/ClassFileForge.java`, and read the last line.",
              "Remove the line that starts with `.andThen`, and put a `;` at the end of the line before it. Write what the last line becomes.",
              "Run it, and then change the file back. Then run `java bytecode/preview/ClassFileLimits.java`."],
    "code": preview("ClassFileForge"),
    "expect": "First `FadeV2 methods [seconds], seconds(12500) = 500`. With only `dropping`, the method `debugTrace` is still gone, and the result is 400. `ClassFileLimits` prints `copy: 1453 and 1453 bytes, the same bytes: false`."}},
  {"h": "When to use it, and who uses it already", "body": S6, "figure": FIG6,
   "refs": [{"title": "JEP 484: Class-File API", "url": JEP, "kind": "docs"}, {"title": "InnerClassLambdaMetafactory.java at jdk-24-ga", "url": LMF, "kind": "docs"}, {"title": "Byte Buddy README", "url": BBR, "kind": "docs"}],
   "try": {"title": "Count the classes of the library", "minutes": 4,
    "steps": [f"Run `{run('JdkWriterDemo')}`, so that Gradle compiles it.",
              "Run the first command of the box. Then run the second one, for ASM.",
              "If you have JDK 21, run the two commands with the `java` of JDK 21."],
    "code": bash(JW + " | grep -c '[.]classfile[.]'", JW + " | grep -c objectweb"),
    "expect": "On JDK 25, the first number is 138 and the second one is 0. On JDK 21, they are 0 and 20. Your number can be different with another build of the JDK. The demo `FadeStep` has no proxy and no lambda, and it loads 109 classes of the API, because a text with `+` needs them too."}}
 ],
 "analogy": "Picture the prompt book of the theatre: the book with each cue of the show. On its first page is a stamp with the edition. Then comes a list of names with numbers. Then come the cues, and they use only the numbers.\n\nThe stamp is the magic number and the version. The list of names is the constant pool, and the cues are the methods. Reading by hand means that you count the lines of the list. The ClassFile API is a printer who knows the book. It reads a page into cards, prints new pages, and copies a page with a change.\n\nThe picture breaks in one place. A list in a book has a new line for each name. The bytes have nothing between two entries, so one wrong count breaks each entry after it.",
 "in_your_world": "You need this when something goes wrong with a version. `UnsupportedClassVersionError` gives you two numbers, and now you can read them. A tool that says `Unsupported class file major version 69` has an ASM that is too old for Java 25. The repair is a newer version of the tool, and not a change in your code.\n\nYou can also write small checks for your build. One example is a check that no class uses `java.util.Random` for the seat lottery. The constant pool has the name of each class that your code uses, so you read the files and load nothing.\n\nIf you only want work around a method, do not write instructions. Use Byte Buddy or the interceptors of your framework.",
 "mistake": "The usual mistake is to trust a generated class because it loads. The JVM accepted it, `verify` gives an empty list, and the method gives a number. But nobody compared the number with a known result.\n\nIt occurs with generated code more than with normal code, because you think about the instructions and not about the result. To find it, write the same method in Java, and compare the two for some values. Then read the generated class with `javap -c -p`, next to the output of `javac` for the Java method.",
 "compare": {
  "title": "The same class with the two languages",
  "java": {"title": "Fade.java", "src": "ClassFile cf = ClassFile.of();\n\nbyte[] fade = cf.build(ClassDesc.of(\"Fade\"), clb -> clb\n        .withMethodBody(\"seconds\",\n                MethodTypeDesc.of(CD_long, CD_long),\n                ClassFile.ACC_PUBLIC | ClassFile.ACC_STATIC,\n                cob -> cob\n                        .lload(0)\n                        .ldc(32L)          // a Java long becomes a Long, and this is a ConstantDesc\n                        .lmul()\n                        .ldc(1_000L)\n                        .ldiv()\n                        .lreturn()));"},
  "kotlin": {"title": "Fade.kt", "src": "val cf = ClassFile.of()\nval flags = ClassFile.ACC_PUBLIC or ClassFile.ACC_STATIC\n\nval fade = cf.build(ClassDesc.of(\"Fade\")) { clb ->\n    clb.withMethodBody(\"seconds\",\n            MethodTypeDesc.of(CD_long, CD_long), flags) { cob ->\n        cob.lload(0)\n            .loadConstant(32L)             // ldc(32L) does not compile\n            .lmul()\n            .loadConstant(1_000L)\n            .ldiv()\n            .lreturn()\n    }\n}"},
  "note": "The API is the same, and the generated class is the same.\n\nOne method is different. `ldc` wants a `ConstantDesc`. The Java types `Long` and `String` implement this interface. For the Kotlin compiler, `kotlin.Long` and `kotlin.String` do not, so it stops with `Argument type mismatch`.\n\nFor a number, use `loadConstant`. For a text, use `cob.ldc(cob.constantPool().stringEntry(\"LX-14\"))`.\n\nKotlin is shorter when you read: the constant pool is an `Iterable`, so `filterIsInstance<ClassEntry>()` works on it directly."
 },
 "worked": {
  "title": "Find the class that is too new",
  "steps": [
   {"say": "A program stops when it starts. This is the message of JDK 17 on the test Mac for a class of this lab. Two numbers are important. Say what each of them means before you read on.",
    "code": "java.lang.UnsupportedClassVersionError: workbench/bytecode/l06/ClassFileHeader has been compiled by a more recent version of the Java Runtime (class file version 65.0), this version of the Java Runtime only recognizes class file versions up to 61.0", "lang": "text"},
   {"say": "65 minus 44 is 21, and 61 minus 44 is 17. So the class is for Java 21, and the JVM is Java 17. The message names one class only: the first one that failed. A jar is a zip file with many classes. Read the version of each of them.",
    "code": jv("JarVersionsDemo", "try (JarFile jar", "needs Java") + "\n        }\n    }\n}", "lang": "java", "alt_lang": "kotlin",
    "alt_code": kt("JarVersionsDemo", "private fun report", "needs Java") + "\n        }\n    }\n}"},
   {"say": "Run `JarVersionsDemo`. It writes a small test jar, and asks for two Java versions. The jar also has a class in `META-INF/versions/25`. A JVM uses this folder only on JDK 25 or later, so the program does not report it.",
    "code": "for Java 21:\n  theatre/SeatMap.class needs Java 25\nfor Java 17:\n  theatre/Desk.class needs Java 21\n  theatre/SeatMap.class needs Java 25", "lang": "text"},
   {"say": "Now you know the class, so you know the library. If it is not yours, use a version of the library for your Java. If it is yours, set the version in the build. `release` also stops you when you use a method that the older JDK does not have.",
    "code": "tasks.withType<JavaCompile>().configureEach { options.release.set(21) }\nkotlin { compilerOptions { jvmTarget.set(JvmTarget.JVM_21) } }", "lang": "kotlin", "solo": True}
  ]
 },
 "lab": {
  "title": "Read the constant pool by hand",
  "minutes": 20,
  "files": ["labs/bytecode/src/main/java/workbench/bytecode/l06/ClassFileFacts.java"],
  "run": "./gradlew :bytecode:test --tests 'workbench.bytecode.l06.*'",
  "steps": [
   "Run the tests from the `labs` folder. All 7 fail. Then read the table of tags in the comment of `ClassFileFacts`.",
   "Write `header` and `javaVersion`. Throw `IllegalArgumentException` for a wrong magic number and for a major version below 49.",
   "Write a private method that goes through the pool, from 1 to the size minus 1. Keep the texts of tag 1 and the numbers of tag 7, and skip the others.",
   "Write `referencedClasses` and `thisClass` with it. After the pool come the flags, and then the number of the class.",
   "Run the tests until all 7 pass. Then remove your extra step for `Long` and `Double`, and read the message of the failed tests. Put it back."
  ],
  "hints": [
   "A message about an unknown tag comes far from the bug. Look at the size for the last tag that your reader read correctly.",
   "`DataInputStream.readUTF()` reads the two bytes of the length and then the text. This is the form of a `Utf8` entry, so you do not need to decode it.",
   "The expected results come from ASM. It is inside Byte Buddy, as `net.bytebuddy.jar.asm`."
  ],
  "done_when": "All 7 tests in `ClassFileFactsTest` pass."
 },
 "drill": {
  "title": "A transform from memory",
  "minutes": 5,
  "prompt": "Close this page. Write a transform that removes each method with a name that starts with `debug`, and keeps all the other parts of the class. Then write the two lines that read the bytes and give back the new bytes. Do it with `dropping`, and then without it.",
  "answer": {"lang": "java",
   "src": "ClassFile cf = ClassFile.of();\n\nClassTransform noDebug = ClassTransform.dropping(\n        e -> e instanceof MethodModel m && m.methodName().stringValue().startsWith(\"debug\"));\n\n// the same without dropping\nClassTransform noDebug2 = (clb, e) -> {\n    if (e instanceof MethodModel m && m.methodName().stringValue().startsWith(\"debug\")) return;   // drop\n    clb.with(e);                                                                                  // keep\n};\n\nbyte[] result = cf.transformClass(cf.parse(bytes), noDebug);",
   "alt": {"lang": "kotlin", "src": "val cf = ClassFile.of()\n\nval noDebug = ClassTransform.dropping {\n    it is MethodModel && it.methodName().stringValue().startsWith(\"debug\")\n}\n\n// the same without dropping\nval noDebug2 = ClassTransform { clb, e ->\n    val debug = e is MethodModel && e.methodName().stringValue().startsWith(\"debug\")\n    if (!debug) clb.with(e)                  // keep; a debug method is dropped\n}\n\nval result = cf.transformClass(cf.parse(bytes), noDebug)"}}
 },
 "recap": [
  "A class file starts with `ca fe ba be` and the version. The major version minus 44 is the Java version.",
  "In the constant pool, the tag gives the size of each entry. A `Long` and a `Double` take two numbers.",
  "The ClassFile API is final since JDK 24. It reads a class into models, and a model is a list of elements.",
  "`build` gives you bytes from your lambdas. `verify` checks the types in them, and only a test checks the result.",
  "A transform keeps, drops or replaces each element. An element that you do not pass on is gone.",
  "JDK 25 writes its own proxies and lambdas with this API. For a tool that also runs on an older JDK, use ASM or Byte Buddy."
 ],
 "quiz": [
  {"q": "The major version of a class file is 61. What is the oldest JDK that can load it?",
   "options": ["JDK 11", "JDK 16", "JDK 17", "JDK 21"], "answer": 2,
   "why": "61 minus 44 is 17. JDK 17 and each later JDK can load it. JDK 16 knows versions up to 60, so it throws `UnsupportedClassVersionError`."},
  {"q": "Your reader of the constant pool skips the correct bytes for each tag. It counts a `Long` as one entry, and not as two. What occurs with a class that has a `Long`?",
   "options": ["Nothing, because it skips the correct bytes", "`readUTF` fails at the `Long`", "Later entries get a wrong number, and it reads past the pool", "Only the value of the `Long` is wrong"], "answer": 2,
   "why": "The position in the bytes is correct, and the numbers are one too low. So the loop looks for one more entry after the end, and it reads the flags as a tag. On the test Mac, the message was `unknown constant pool tag 0 at index 56`."},
  {"q": "`verify` gives an empty list for your generated class. What do you know?",
   "options": ["The types are correct, and the result can still be wrong", "The class computes the correct result for each value", "The JVM loaded the class and ran its methods", "The class works on each JDK from version 8 on"], "answer": 0,
   "why": "The verifier looks at the types on the pile. `seconds` without `ldiv` gives an empty list too, and it gives 1000 in place of 400. The version is a different question: the API writes the version of the JDK that runs it."},
  {"q": "A build runs on JDK 25. It must fail when a class of the ticket application uses `java.util.Random`. What is the best tool?",
   "options": ["`Class.forName` on each class", "`parse` on each class file, and a look at the class entries", "A JDK proxy in front of each class", "An agent that changes each class as it loads"], "answer": 1,
   "why": "The constant pool has an entry for each class that the code uses. You read the files, and no code of the application runs. `Class.forName` runs the static initializers, and that is not what a check must do."},
  {"q": "`javap -v` shows `#7 = Long 1000l`, and the next line is `#9 = Fieldref`. Where is entry 8?",
   "options": ["`javap` hides entries that nobody uses", "It is the second number of the `Long`", "The JIT compiler removed it", "It is the name of the class, and `javap` prints it last"], "answer": 1,
   "why": "A `Long` and a `Double` take two numbers in the table. The same rule is true for local slots: a `long` takes two of them.",
   "from": "cls-02"}
 ],
 "flashcards": [
  {"front": "How do you get the Java version from the major version of a class file?", "back": "Subtract 44. 52 is Java 8, 65 is Java 21, and 69 is Java 25."},
  {"front": "What tells you the size of an entry in the constant pool?", "back": "Its tag: the first byte of the entry."},
  {"front": "Which entries take two numbers in the constant pool?", "back": "`Long` and `Double`."},
  {"front": "Since which JDK is the ClassFile API final?", "back": "JDK 24, with JEP 484."},
  {"front": "What does `ClassFile.of().build(...)` give you?", "back": "An array of bytes. `MethodHandles.lookup().defineClass` makes a class from it."},
  {"front": "How does a transform drop an element?", "back": "It does nothing with it. `builder.with(element)` keeps it."},
  {"front": "What does `verify` not tell you?", "back": "If the method computes the correct result."}
 ],
 "terms": [
  {"term": "Magic number", "plain": "The first four bytes of each class file: `ca fe ba be`."},
  {"term": "Major version", "plain": "The version of the class file format. Minus 44, it is the Java version."},
  {"term": "Tag", "plain": "The first byte of an entry in the constant pool. It gives the kind and the size."},
  {"term": "ClassFile API", "plain": "The library of the JDK to read, write and change class files. Its package is `java.lang.classfile`."},
  {"term": "Model", "plain": "An object that describes a class, a field, a method or the code of a method."},
  {"term": "Element", "plain": "One part in the list of a model, such as a method or an instruction."},
  {"term": "Transform", "plain": "A function that gets each element, and keeps, drops or replaces it."},
  {"term": "ASM", "plain": "A library for class files that many frameworks use. It also works on old JDKs."}
 ],
 "explain_back": {
  "prompt": "Your build tool fails with `Unsupported class file major version 69`. Explain the message to a person on your team. Then explain why the JDK now has its own library for class files.",
  "answer": "69 minus 44 is 25, so the tool found a class file for Java 25. The tool has its own copy of a library such as ASM, and this copy is older than Java 25. Each JDK has a new major version, so such a library needs an update two times each year. We need a newer version of the tool. Our code is correct. The JDK had the same problem with its own copy of ASM. Since JDK 24, it has the ClassFile API, which always knows the format of its own JDK. A tool that runs only on JDK 24 or later can use it, and JDK 25 uses it for proxies and lambdas."
 },
 "deeper": {
  "minutes": 6,
  "body": "A model reads the bytes late. `ClassFileLimits` changes one instruction of `StackDemo` to a number that is no instruction, and then reads the class:\n\n```bash\njava bytecode/preview/ClassFileLimits.java\n```\n\nOn the test Mac, the second half of the output was:\n\n```text\nparse: no error, 5 methods\n  <init>: 7 elements\n  seconds: unknown instruction: 208\n  describe: 9 elements\n  main: 18 elements\n  nextCue: 6 elements\n```\n\n`parse` accepts the damaged class, and the error comes when you read the code of `seconds`. So a `try` around `parse` is not enough. For bytes that you do not trust, call `verify` first. It gives a list with the same message.\n\nThe documentation adds a second effect: because models read late, they are not always safe for more than one thread. We did not test this.\n\nThe format has one more part that is hard to write by hand. At each jump, the class file must have a small table with the types on the pile, for the verifier. The builder makes this table for you. It is the reason why a method with `if` is as easy to build as `seconds`. Not measured on the test Mac. Source: [the documentation of the package](" + PKG + ")."
 },
 "sources": [
  {"title": "Package java.lang.classfile (Java SE 25 API)", "url": PKG},
  {"title": "JEP 484: Class-File API", "url": JEP},
  {"title": "JVM Specification SE 25, chapter 4: The class File Format", "url": JVMS},
  {"title": "InnerClassLambdaMetafactory.java at jdk-24-ga (OpenJDK source)", "url": LMF},
  {"title": "Byte Buddy README", "url": BBR}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/cls06_stage.py)
from cls06_stage import STAGE
L["stage"] = STAGE
save(L, 5.8)
