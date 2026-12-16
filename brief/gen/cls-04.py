"""Lesson cls-04, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cls-04.py

Each output in this lesson comes from a run of a lab demo, or of javap on its class file, on the test Mac
(Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21). The runs, the sources and the choice of each figure are in
brief/retrofit/cls-04.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, flow, sequence, tw

UNIT = "l04"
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

API = "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/reflect/"
PRX, IH = API + "Proxy.html", API + "InvocationHandler.html"
JEP = "https://openjdk.org/jeps/416"
GEN = "https://raw.githubusercontent.com/openjdk/jdk/jdk-25-ga/src/java.base/share/classes/java/lang/reflect/ProxyGenerator.java"

# ------------------------------------------------------------------ part 1 (the video is at this index)
S0 = """Think of a dynamic proxy as a class that you can write by hand, and that the JDK writes for you. The JVM has no secret hook for calls.

The show program of the theatre asks the wardrobe for the number of costumes of a role. It uses the interface `Wardrobe`, with one method. You want to see each call, and you do not want to change the wardrobe. So you put an object in front of it.

This is that object, written by hand:

""" + pair(jv("HandProxyDemo", "static final class HandProxy", "throw new UndeclaredThrowableException") + "\n        }\n    }\n}", kt("HandProxyDemo", "class KHandProxy", "// 1. one time") + "\n    }\n}") + """

It knows nothing about costumes. It sends each call to an `InvocationHandler`: an object with one method, `invoke(proxy, method, args)`. The `Method` object says which method the caller used. The arguments are in an `Object[]`, so an `int` becomes an `Integer` on this way. This change is called boxing.

Three names help you in this lesson. The proxy is the object in front. The handler is your rule for each call. The target is the real object behind it.

By hand, this is the same work for each method of each interface. `Proxy.newProxyInstance` does it as your program runs. It takes a class loader, a list of interfaces and a handler. `HandProxyDemo` gives one handler to both. On the test Mac:

```text
workbench.bytecode.l04.HandProxyDemo$HandProxy
  handler: costumes[Hamlet]
  answer: 3
jdk.proxy1.$Proxy0
  handler: costumes[Hamlet]
  answer: 3
```

The handler cannot see a difference. The second class has no source file and no class file in your build folder.

The limit is hard: the list accepts interfaces only. For a class, you get `IllegalArgumentException: ... is not an interface`. The lesson on generated proxies shows what tools do then.

Next action: run the box below, and then let the handler return `null`."""
L0 = ("One call of the proxy. The caller calls costumes with Hamlet. The proxy puts the argument in an array, and calls invoke on the handler with the Method object. "
      "The handler gives the Integer 3. The proxy takes the int out, and the caller gets 3.")
PA0 = [("Caller", "sky"), ("$Proxy0", "stone"), ("Handler", "mint")]
R0 = [("call", 0, 1, ("costumes(\"Hamlet\")", "costumes(…)")), ("note", 1, ("packs the arguments", "packs"), "stone"),
      ("call*", 1, 2, ("invoke(proxy, m3, args)", "invoke(…)")),
      ("reply", 2, 1, ("an Integer: 3", "Integer 3")), ("note", 1, ("takes the int out", "unpacks"), "stone"), ("reply", 1, 0, "3")]
FIG0 = figure("Each call of the proxy becomes one `invoke` of your handler",
              "One call of `costumes`, from the top to the bottom.",
              sequence(L0, PA0, R0), sequence(L0, PA0, R0, wide=False),
              "The steps are from `HandProxy` and from the bytecode of `$Proxy0`: JDK 25.0.5 on the test Mac.")

# ------------------------------------------------------------------ part 2
S1 = """Ask the class of the proxy what it is, and you find a normal class. `ProxyAnatomy` prints it. On the test Mac, with JDK 25 and with JDK 21:

```text
class      public final jdk.proxy1.$Proxy0
extends    java.lang.reflect.Proxy, implements [interface ...ProxyAnatomy$Wardrobe]
module     jdk.proxy1, hidden: false
fields     [m0, m1, m2, m3, m4]
methods    [costumes, dressed, equals, hashCode, proxyClassLookup, toString]
```

The documentation of `Proxy` promises four of these facts. The class is final. It extends `java.lang.reflect.Proxy`. It implements your interfaces, in your order. And names that start with `$Proxy` are for such classes. The module and the number are details of this JDK, so do not write code that needs them.

The five fields hold `Method` objects. The static initializer looks them up one time. `m0` to `m2` are `hashCode`, `equals` and `toString`. `m3` and `m4` are the methods of your interface.

This is the generated `costumes`, with short names:

```text
 0: aload_0
 1: getfield       h                      the handler
 4: aload_0                               argument 1: the proxy
 5: getstatic      m3                     argument 2: the Method
 8: iconst_1
 9: anewarray      Object                 argument 3: an array with the role
   ...
16: invokeinterface InvocationHandler.invoke
21: checkcast      Integer
24: invokevirtual  Integer.intValue
27: ireturn
28: athrow                                Error and RuntimeException: no change
29: new            UndeclaredThrowableException   the others: in a wrapper
```

You wrote the same four jobs in `HandProxy`. Two of them explain errors that you can meet. When the handler gives `null` for an `int`, instruction 24 throws a `NullPointerException`. When it gives a `String`, instruction 21 throws a `ClassCastException`. The stack trace names `$Proxy0`, and the mistake is in your handler.

A Kotlin interface gets the same class. Proxies are a part of the JDK, and not of a language.

Next action: write the class to a file with the box below, and find `m3` in it."""
L1 = ("The class $Proxy0 in three rows. The first row is one field, h, the handler, from the class Proxy. The second row is five fields with Method objects: hashCode, equals, toString, costumes and dressed. "
      "The third row is five methods. Each method sends its own Method object to the one handler.")
M1 = [("m0", "hashCode"), ("m1", "equals"), ("m2", "toString"), ("m3", "costumes"), ("m4", "dressed")]
def anatomy(wide):
    if wide:
        s = Svg(700, 232, L1)
        w, g = 118, 12
        x0 = (700 - 5 * w - 4 * g) / 2
        s.text(x0, 18, "5 methods, all the same", "cap", "start"); s.text(x0 + 3 * (w + g), 18, "from your interface", "cap", "start")
        for i, (m, n) in enumerate(M1):
            x = x0 + i * (w + g)
            s.card(x, 28, w, 34, n + "()", "sky" if i > 2 else "stone")
            s.line(x + w / 2, 66, x + w / 2, 91, "ln", True)
            s.card(x, 96, w, 34, m, "lilac")
            s.line(x + w / 2, 134, 350 + (i - 2) * 34, 179, "ln", True)
        s.card(230, 184, 240, 40, "h: your handler", "acc")
        return s.svg()
    s = Svg(340, 276, L1)
    s.text(10, 16, "method", "cap", "start"); s.text(168, 16, "field", "cap")
    for i, (m, n) in enumerate(M1):
        y = 26 + i * 48
        s.card(10, y, 104, 34, n + "()", "sky" if i > 2 else "stone")
        s.line(118, y + 17, 139, y + 17, "ln", True)
        s.card(144, y, 48, 34, m, "lilac")
        s.line(196, y + 17, 219, 139 + (i - 2) * 12, "ln", True)
    s.card(224, 112, 108, 54, "h", "acc", sub="your handler")
    return s.svg()
FIG1 = figure("The class has one `Method` field for each method, and one handler for all",
              "The parts of `$Proxy0` for the interface `Wardrobe`.",
              anatomy(True), anatomy(False),
              "From `ProxyAnatomy` and `javap -c -p` on the test Mac: JDK 25.0.5. `h` comes from the parent class `Proxy`.")

# ------------------------------------------------------------------ part 3
S2 = """Answer `equals`, `hashCode` and `toString` in your handler before you do anything else. They reach it too, and for a proxy the target gives the wrong answer.

`ProxyAnatomy` makes five calls on the proxy: `costumes`, `toString`, `hashCode`, `equals` and `getClass`. The handler saw four:

```text
handler saw [Wardrobe.costumes, Object.toString, Object.hashCode, Object.equals]
```

`getClass` is missing. It is a `final` method of `Object`, so no generated class can replace it.

Now look at the short handler that everybody writes first: `m.invoke(target, args)` for each call. `ObjectMethodsDemo` has it in front of a prop store. It puts the proxy in a list, and then removes it:

```text
p.equals(p): false   (target.equals(p) was asked)
listeners.remove(p) after listeners.add(p): false, size still 1
HashSet.contains(p): true   (HashMap checks == before equals)
```

The proxy is not equal to itself. The handler sent the question to the prop store, and the store compared itself with the proxy. So the list never finds the proxy, and it stays there. The `HashSet` works only because `HashMap` compares the references first.

The repair is the first case of the handler. For a method of `Object`, the proxy answers for itself:

""" + pair(jv("FakeDeskDemo", "if (m.getDeclaringClass() == Object.class)", "};") + "\n}", kt("FakeDeskDemo", "m.declaringClass == Any::class.java ->", "            }")) + """

`getDeclaringClass() == Object.class` is a safe test for the three. The documentation of `Proxy` says it: even when your interface declares `equals` again, the `Method` object belongs to `Object`.

In some designs, two proxies with one target must be equal. Then take the handler out of the other proxy with `Proxy.getInvocationHandler`, and compare the two targets. Decide this, and do not get it by accident.

One more trap is in `args`. For a method with no parameters, it is `null` and not an empty array. In Kotlin, `*args` then throws a `NullPointerException`, so write `args ?: emptyArray()`.

Next action: run the box below, and repair `equals`."""
L2 = ("The question p.equals(p) with two handlers. On the left, the handler sends it to the prop store, and the store answers false. On the right, the handler answers it, and the answer is true. The prop store hears nothing.")
def eq(own):
    def draw(s, x, y):
        s.card(x + 20, y, 150, 34, "p.equals(p)", "sky")
        s.line(x + 95, y + 38, x + 95, y + 59, "ln", True)
        s.card(x + 20, y + 64, 150, 34, "handler", "mint")
        if not own: s.line(x + 95, y + 102, x + 95, y + 123, "ln", True)
        s.card(x + 20, y + 128, 150, 34, "prop store", "lilac")
        yy = y + (64 if own else 128)
        s.line(x + 174, yy + 17, x + 213, yy + 17, "ln-r", True)
        s.card(x + 218, yy, 84, 34, "true" if own else "false", "stone" if own else "acc")
    return draw
P2 = (("the handler forwards equals", eq(False)), ("the handler answers equals", eq(True)))
FIG2 = figure("A handler that forwards `equals` gets the answer of the wrong object",
              "The question \"are you equal to yourself?\", and who answers it.",
              compare(L2, 166, *P2), compare(L2, 166, *P2, wide=False),
              "The answers are from `ObjectMethodsDemo` on the test Mac, before and after the repair of the box.")

# ------------------------------------------------------------------ part 4
S3 = """Unwrap the exception of the target in your handler, and throw the original. If you do not, the caller gets a type that it does not expect.

An exception goes through two places that can put it in a wrapper:

1. `Method.invoke` puts each exception of the target in an `InvocationTargetException`.
2. The generated method of the proxy looks at what comes out of your handler. An unchecked exception passes. A checked exception passes only when the interface method declares it. Each other one goes into an `UndeclaredThrowableException`.

`WrapperDemo` has a prop store that is late: its `fetch` throws an `IOException`, and the interface declares it. The demo prints the exception that the caller gets, and then each cause. On the test Mac:

```text
1. no unwrapping, fetch
  UndeclaredThrowableException
  InvocationTargetException
  IOException
2. getCause, fetch
  IOException
3. IOException from count, which declares nothing
  UndeclaredThrowableException
  IOException
```

In case 1, a `catch (IOException e)` around the call does not see the failure. `InvocationTargetException` is also a checked exception, and `fetch` does not declare it. So one mistake gives two wrappers. Case 2 has the repair:

```java
try {
    return m.invoke(target, args);
} catch (InvocationTargetException e) {
    throw e.getCause();               // the exception of the target
}
```

```kotlin
try {
    m.invoke(target, *(args ?: emptyArray()))
} catch (e: InvocationTargetException) {
    throw e.cause!!                   // the exception of the target
}
```

Case 3 is the trap for Kotlin. Kotlin has no checked exceptions, so `fun search(prop: String): String` declares none in the class file. But the Java library behind it can throw an `IOException`. `WrapperDemoKt` calls such a `search` through the careful handler, and the caller still gets an `UndeclaredThrowableException`.

Put `@Throws(IOException::class)` on each method of a Kotlin interface that can throw a checked exception. Then the class file has the declaration, and the exception passes.

Next action: run the Kotlin twin with the box below, and remove `@Throws`."""
L3 = ("One exception goes through four places. The target throws an IOException. Method.invoke puts it in a wrapper. Your handler takes it out with getCause. The proxy compares it with the throws list of the method, and then the caller gets it.")
F3 = [("the target", "IOException", "lilac"), ("Method.invoke", "adds a wrapper", "stone"), ("your handler", "getCause()", "acc"), ("$Proxy0", ("reads throws", "reads the throws list"), "stone")]
FIG3 = figure("Only your handler can take the wrapper off again",
              "The way of one `IOException` from the target to the caller.",
              flow(L3, F3), flow(L3, F3, wide=False),
              "Measured with `WrapperDemo` on the test Mac. An exception that is not in the throws list gets a second wrapper at `$Proxy0`.")

# ------------------------------------------------------------------ part 5
S4 = """Decide what `this` is in a default method. Your handler has the choice, and the choice decides which calls it sees.

A default method is an interface method with a body. `Scenes` has `minutes(scene)` with no body, and `total(a, b)` with one:

""" + pair(jv("DefaultMethodsDemo", "public interface Scenes", "return minutes(a)") + "\n    }\n}", kt("DefaultMethodsDemo", "interface KScenes", "minutes(a) + minutes(b)") + "\n}") + """

`total` calls `minutes` two times, on `this`. When your handler forwards `total` with `m.invoke(target, args)`, the body runs on the target. Then `this` is the target, and the two calls of `minutes` go past the proxy. The lesson on Decorator and Proxy calls this self-invocation.

For default methods, there is a second way. `InvocationHandler.invokeDefault` runs the body of the interface with `this` as the proxy. It came with JDK 16.

""" + pair("if (m.isDefault()) {\n    return InvocationHandler.invokeDefault(proxy, m, args);   // this = proxy\n}", "if (m.isDefault) {\n    return@InvocationHandler InvocationHandler.invokeDefault(proxy, m, *(args ?: emptyArray()))\n}") + """

`DefaultMethodsDemo` uses the two ways. On the test Mac:

```text
forward to target: total=120, handler saw [total]
invokeDefault:     total=120, handler saw [total, minutes, minutes]
override:          forward=7, invokeDefault=120
no target:         total=10
```

The total is the same in the first two lines. The log of the handler is not. The last line has no target at all: the handler answers 5 for `minutes`, and the interface itself gives `total`. The worked example uses this for a test.

`invokeDefault` has one limit that surprises people. It runs the body in the interface, and not an override in the class of the target. In the third line, the target has its own `total`, which gives 7, and `invokeDefault` ignores it. For such a target, forward the call.

Kotlin gives the same log. With the JVM target 21 of the labs, `kotlinc` 2.4.21 writes an interface function with a body as a real default method.

Next action: run the box below, and write the list that you expect for each line."""
L4 = ("The body of total with two handlers. On the left, the handler forwards the call, the body runs with this as the target, and its two calls of minutes go directly to the target. "
      "On the right, the body runs with this as the proxy, its two calls go back to the handler, and the handler calls the target.")
def dm(own):
    def draw(s, x, y):
        s.card(x + 20, y, 130, 36, "handler", "mint")
        s.card(x + 20, y + 78, 130, 50, "body of total", "acc" if own else "stone", sub="this = proxy" if own else "this = target")
        s.card(x + 192, y + 78, 118, 50, "target", "lilac", sub="minutes")
        if own:
            s.line(x + 46, y + 40, x + 46, y + 73, "ln", True)
            s.line(x + 94, y + 74, x + 94, y + 41, "ln", True); s.line(x + 124, y + 74, x + 124, y + 41, "ln", True)
            s.line(x + 154, y + 12, x + 272, y + 73, "ln", True); s.line(x + 154, y + 26, x + 236, y + 73, "ln", True)
        else:
            s.line(x + 85, y + 40, x + 85, y + 73, "ln", True)
            s.line(x + 154, y + 94, x + 187, y + 94, "ln", True); s.line(x + 154, y + 112, x + 187, y + 112, "ln", True)
    return draw
P4 = (("forward: the log is [total]", dm(False)), ("invokeDefault: the log has 3 calls", dm(True)))
FIG4 = figure("With `invokeDefault`, the calls inside the body go through your handler",
              "One call of `total`, and the way of its two calls of `minutes`.",
              compare(L4, 132, *P4), compare(L4, 132, *P4, wide=False),
              "The logs are from `DefaultMethodsDemo` on the test Mac. Each line is one call.")

# ------------------------------------------------------------------ part 6
S5 = """Never retry a default method as a whole. Retry only the calls inside it. If you do not, the work that succeeded occurs again.

The seat desk of the theatre is a service on another computer. `hold` keeps a seat for a guest, and `confirm` confirms it. A default method does the two:

""" + pair(jv("RetryDemo", "default String holdAndConfirm", "default String holdAndConfirm"), kt("RetryDemo", "fun holdAndConfirm", "fun holdAndConfirm")) + """

The network fails now and then, so your proxy tries each call two times. In `RetryDemo`, the first `confirm` fails. The demo runs one handler that retries each method, and one that gives default methods to `invokeDefault`. On the test Mac:

```text
the full method again: confirmed H3
  the desk saw [hold, confirm H1, hold, confirm H3]
invokeDefault: confirmed H1
  the desk saw [hold, confirm H1, confirm H1]
```

The caller is happy in both cases. But in the first one, the desk holds two seats for ana, and nobody uses seat H1. The failure came out of `holdAndConfirm`, so the handler repeated all of it. This bug gives no error, and you find it when the theatre is "full" with empty seats.

In the second one, the handler runs the body one time and does not retry it. The calls of `hold` and `confirm` come back to the handler one by one. Each of them has its own two attempts.

So a handler has four cases, in this order:

1. A method of `Object`: the proxy answers for itself.
2. A default method: `invokeDefault`, with no retry, no timer and no log of its own.
3. Each other method: your work, and the call of the target.
4. An exception: unwrap it, and throw the original.

The retry of `confirm` itself is safe only when the desk can get the same confirmation two times. A proxy does not know that. The interface or a list of methods must say it.

Next action: run the box below, and then let `hold` fail in place of `confirm`."""
L5 = ("The calls of holdAndConfirm with two retry rules. On the left, the frame of the retry is around hold and confirm, so hold runs again and the desk has the seats H1 and H3. "
      "On the right, the frame is only around confirm, and the desk has the seat H1.")
def rt(inner):
    def draw(s, x, y):
        if inner: s.rect(x + 172, y, 140, 58, "ghost", rx=8)
        else: s.rect(x + 8, y, 304, 58, "ghost", rx=8)
        s.card(x + 20, y + 11, 116, 36, "hold", "sky"); s.card(x + 184, y + 11, 116, 36, "confirm", "sky")
        s.line(x + 140, y + 29, x + (166 if inner else 179), y + 29, "ln", True)
        s.text(x + 242, y + 76, "this runs again", "cap sm")
        s.line(x + 46, y + (51 if inner else 62), x + 46, y + 91, "ln", True)
        s.card(x + 8, y + 96, 80, 32, "seat H1", "lilac")
        if not inner:
            s.line(x + 108, y + 62, x + 136, y + 91, "ln", True)
            s.card(x + 98, y + 96, 80, 32, "seat H3", "acc")
    return draw
P5 = (("retry the full method", rt(False)), ("retry each call inside it", rt(True)))
FIG5 = figure("A retry of the full method holds a second seat",
              "The dashed frame shows what the proxy repeats when `confirm` fails.",
              compare(L5, 132, *P5), compare(L5, 132, *P5, wide=False),
              "The seats are from `RetryDemo` on the test Mac: the first `confirm` fails, and the second one works.")

# ------------------------------------------------------------------ part 7
S6 = """Do not avoid a proxy because of its price. The class costs about 1 millisecond, one time. A call costs a few nanoseconds.

The JDK keeps each class that it made. The key is the class loader with the list of interfaces, in order. So 50,000 proxies of one interface have one class. `{Wardrobe, Audited}` and `{Audited, Wardrobe}` are two lists, so `ProxyAnatomy` got `$Proxy1` and `$Proxy2` for them.

`ProxyCostDemo` measures the time of `newProxyInstance`. These are three runs on the test Mac:

| Call of `newProxyInstance` | Microseconds |
|---|---|
| the first proxy of the program | 12,400 to 14,500 |
| the same interface again | 14 to 27 |
| the first proxy for a second interface | 950 to 1,870 |
| that interface again | 6 to 7 |

The first one also loads and starts the proxy code of the JDK. The third one is the real price of one new class. A service with 200 such interfaces pays it at its start.

Then the demo calls `add(i, 4)` 20,000,000 times in four ways. The chart shows the fastest of five rounds. The direct call has almost no time, because the JIT compiler puts the body of `add` into the loop.

Why is the proxy faster than `Method.invoke` with a local variable? The generated class keeps its `Method` objects in `static final` fields. The JIT compiler can then treat the `Method` as a constant. JEP 416 gives this advice for your own code too. With a `static final` field in the demo, `Method.invoke` took about half the time.

The proxy also asked for 0 bytes for each call, after the JIT compiler did its work. It removed the array and the boxes, because no other code sees them. A handler that keeps `args` in a list changes that.

This is a loop by hand on a computer with other work. Trust the order, and not the decimals. The lesson on JMH shows the correct way. And compare the numbers with the call behind the proxy: 5 nanoseconds are nothing next to a network call of 1 millisecond.

Next action: run the box below, and compare your order with the chart."""
L6 = "Nanoseconds for each call: direct call 0.4, through the proxy 5.0, Method.invoke with a static final Method 6.4, Method.invoke with a local variable 12.8."
R6 = [("direct call", 0.4, "0.4 ns", "sky"), ("through the proxy", 5.0, "5.0 ns", "stone"), ("invoke, static final", 6.4, "6.4 ns", "stone"), ("invoke, local variable", 12.8, "12.8 ns", "stone")]
FIG6 = figure("A call through a proxy costs about 5 nanoseconds",
              "Nanoseconds for one call of `add`. A shorter bar is faster.",
              bars(R6, 12.8, L6, 1), bars(R6, 12.8, L6, 1, wide=False),
              "The middle one of three runs of `ProxyCostDemo` on the test Mac (Apple M2 Max, JDK 25.0.5), with other work on the Mac.")

# ------------------------------------------------------------------ the record
CASES_J = """InvocationHandler h = (proxy, m, args) -> {
    if (m.getDeclaringClass() == Object.class) {                    // 1. a method of Object
        return switch (m.getName()) {
            case "equals" -> proxy == args[0];
            case "hashCode" -> System.identityHashCode(proxy);
            default -> "Timed[" + target + "]";
        };
    }
    if (m.isDefault()) {                                            // 2. a default method
        return InvocationHandler.invokeDefault(proxy, m, args);
    }
    long start = System.nanoTime();
    try {
        return m.invoke(target, args);                              // 3. the work, and the target
    } catch (InvocationTargetException e) {
        throw e.getCause();                                         // 4. the original exception
    } finally {
        timings.record(m.getName(), System.nanoTime() - start);
    }
};"""
CASES_K = """val h = InvocationHandler { proxy, m, args ->
    val a = args ?: emptyArray()
    if (m.declaringClass == Any::class.java) {                      // 1. a method of Object
        return@InvocationHandler when (m.name) {
            "equals" -> proxy === a[0]
            "hashCode" -> System.identityHashCode(proxy)
            else -> "Timed[$target]"
        }
    }
    if (m.isDefault) {                                              // 2. a default method
        return@InvocationHandler InvocationHandler.invokeDefault(proxy, m, *a)
    }
    val start = System.nanoTime()
    try {
        m.invoke(target, *a)                                        // 3. the work, and the target
    } catch (e: InvocationTargetException) {
        throw e.cause!!                                             // 4. the original exception
    } finally {
        timings.record(m.name, System.nanoTime() - start)
    }
}"""
L = {
 "id": "cls-04", "format": 2,
 "title": "Dynamic proxies with java.lang.reflect.Proxy",
 "minutes": 75,
 "goal": "By the end, you can read the class that `Proxy.newProxyInstance` makes. You can write a handler that is correct for `equals`, for exceptions and for default methods. You can also say what a proxy costs.",
 "before": [{"id": "pat-05", "idea": "A proxy stands in front of an object, and it does not see the calls that the object makes on `this`."},
            {"id": "cls-02", "idea": "`javap -c -p` prints the instructions of a class file."},
            {"id": "cls-03", "idea": "The JDK can make a class as the program runs: it makes one for each lambda line."}],
 "warmup": {
  "q": "An interface has `minutes(scene)` and a default method `total(a, b)`, which calls `minutes` two times. A proxy logs each call, and then runs `method.invoke(target, args)`. A caller runs `proxy.total(\"prologue\", \"duel\")`. How many calls are in the log?",
  "options": ["1: only `total`", "3: `total` and two times `minutes`", "2: two times `minutes`", "0: a default method goes past the proxy"],
  "answer": 0,
  "why": "`DefaultMethodsDemo` logged `[total]`. The handler runs the body on the target, so `this` is the target, and the two calls of `minutes` do not go through the proxy. With `InvocationHandler.invokeDefault`, `this` is the proxy, and the log has 3 calls."
 },
 "sections": [
  {"h": "`Proxy` writes a class that you can write by hand", "body": S0, "figure": FIG0,
   "refs": [{"title": "InvocationHandler (Java SE 25 API)", "url": IH, "kind": "docs"}],
   "try": {"title": "One handler for two stand-ins", "minutes": 4,
    "steps": [f"From the `labs` folder, run `{run('HandProxyDemo')}`.",
              "Read the two class names. Say which one has a class file in the build folder.",
              "In the handler, change `return 3;` to `return null;`. Say which line fails, and then run the demo again.",
              "Change it back."],
    "code": demo("HandProxyDemo"),
    "expect": "First, the two classes give the same two lines. With `null`, the demo stops at the first class with `NullPointerException: Cannot invoke \"java.lang.Integer.intValue()\" because the return value of \"java.lang.reflect.InvocationHandler.invoke(...)\" is null`. The line in the trace is in `HandProxy.costumes`, and not in the handler."}},
  {"h": "The generated class has one field for each method", "body": S1, "figure": FIG1,
   "refs": [{"title": "Proxy (Java SE 25 API)", "url": PRX, "kind": "docs"}],
   "try": {"title": "Read the class that the JDK wrote", "minutes": 5,
    "steps": [f"Run `{run('ProxyAnatomy')}`. Compare its first five lines with the text.",
              "Run the commands of the box. The flag writes each generated class into the current folder.",
              "In the output of `javap`, find `costumes`. Then find the line in `static {}` that fills `m3`."],
    "code": bash("CP=\"$PWD/bytecode/build/classes/java/demo\"", "mkdir -p /tmp/proxy && cd /tmp/proxy", "java -Djdk.proxy.ProxyGenerator.saveGeneratedFiles=true -cp \"$CP\" workbench.bytecode.l04.ProxyAnatomy", "javap -c -p 'jdk/proxy1/$Proxy0.class'", "cd -"),
    "expect": "With JDK 25.0.5, the program writes `$Proxy0.class` and then stops with `NullPointerException: Cannot read the array length because \"b\" is null`. This is a mistake in the JDK, and \"Go deeper\" shows its line. The file is complete, so `javap` works. With JDK 21.0.13, the program does not stop, and it writes three files. `m3` gets its value from `Class.getMethod` with the name `costumes`."}},
  {"h": "`equals`, `hashCode` and `toString` reach your handler too", "body": S2, "figure": FIG2,
   "refs": [{"title": "Proxy (Java SE 25 API)", "url": PRX, "kind": "docs"}],
   "try": {"title": "Repair `equals`", "minutes": 5,
    "steps": [f"Run `{run('ObjectMethodsDemo')}`. Read the first three lines.",
              "In `forwardingEverything`, add a line before the `try`: `if (m.getName().equals(\"equals\")) return proxy == args[0];`.",
              "Before you run it again, write the three answers that you expect.",
              "Remove the line again."],
    "code": demo("ObjectMethodsDemo"),
    "expect": "Before the change: `false`, `false` with the size 1, and `true`. After the change, `p.equals(p)` is `true`, and `remove` gives `true` with the size 0. The last line is now `false`, because the set is a copy of the empty list."}},
  {"h": "An exception can get two wrappers on its way to the caller", "body": S3, "figure": FIG3,
   "refs": [{"title": "InvocationHandler (Java SE 25 API)", "url": IH, "kind": "docs"}],
   "try": {"title": "Remove one declaration", "minutes": 4,
    "steps": [f"Run `{run('WrapperDemo')}`, and then `{run('WrapperDemoKt')}`.",
              "In `WrapperDemo.kt`, remove the line `@Throws(IOException::class)`. Say what case 2 gives now.",
              "Run the Kotlin demo again. Then put the line back."],
    "code": demo("WrapperDemo"),
    "expect": "Cases 1 to 3 are in the text. Cases 4 and 5 give `NullPointerException` and `ClassCastException`. With no `@Throws`, case 2 gives two lines: `UndeclaredThrowableException`, and `IOException` as its cause. A `catch (e: IOException)` at the caller no longer sees it."}},
  {"h": "In a default method, your handler decides what `this` is", "body": S4, "figure": FIG4,
   "refs": [{"title": "InvocationHandler.invokeDefault (Java SE 25 API)", "url": IH, "kind": "docs"}],
   "try": {"title": "Count the calls that the handler sees", "minutes": 4,
    "steps": [f"Run `{run('DefaultMethodsDemo')}`. Compare the two logs with your list.",
              "In `RealScenes.minutes`, throw an `IllegalStateException` when the scene is `\"duel\"`.",
              "Run it again. In the stack trace, find the line that calls `minutes`.",
              "Change the method back."],
    "code": demo("DefaultMethodsDemo"),
    "expect": "The logs are `[total]` and `[total, minutes, minutes]`. After the change, the demo stops in its first line. In the trace, `RealScenes.minutes` comes directly from `Scenes.total`, with no `$Proxy0` between them. So this handler cannot see, time or retry the call that failed."}},
  {"h": "Retry the calls inside a default method, and not the method", "body": S5, "figure": FIG5,
   "try": {"title": "Let the other call fail", "minutes": 5,
    "steps": [f"Run `{run('RetryDemo')}`. Count the seats that the desk holds in each case.",
              "In `retrying`, remove `&& m.isDefault()` from the first `if`. Say what the handler does now with `hold`.",
              "Run it again, and read the message of the exception.",
              "Put the condition back."],
    "code": demo("RetryDemo"),
    "expect": "Two seats in the first case, and one in the second. After the change, the first case is the same. The second case stops with `IllegalArgumentException: \"public abstract java.lang.String ...hold(java.lang.String)\" is not a default method`. `invokeDefault` needs a body in the interface, so the test with `isDefault` is necessary."}},
  {"h": "One class for each list of interfaces, and 5 nanoseconds a call", "body": S6, "figure": FIG6,
   "refs": [{"title": "JEP 416: Reimplement Core Reflection with Method Handles", "url": JEP, "kind": "docs"}],
   "try": {"title": "Measure it on your computer", "minutes": 4,
    "steps": [f"Run `{run('ProxyCostDemo')}` three times.",
              "Write the lowest and the highest time of each line.",
              "Divide 1 millisecond by the time of one proxy call. This is the number of proxy calls in one network call."],
    "code": demo("ProxyCostDemo"),
    "expect": "On the test Mac, the calls took 0.4, then 4.9 to 5.1, then 5.9 to 6.9, then 12.3 to 13.2 nanoseconds. The last two also asked for 16 and 32 bytes each. The proxy of the Kotlin twin took 3.1 to 4.5. About 200,000 proxy calls fit in 1 millisecond. Your numbers will be different."}}
 ],
 "analogy": "Picture an actor with a stand-in at the stage door. Each request for the actor goes to the stand-in first: a photo, a costume, a note from the director. The stand-in writes the request down, and then passes it on. The actor does the same work as before.\n\nThe actor is the target. The stand-in is the proxy. The rule that the stand-in follows for each request is the handler.\n\nThe picture breaks in two places. Ask a person at the door \"are you the one who took my note?\", and the person answers for himself. A careless handler passes also this question on to the actor. And a stand-in hears when the actor talks to himself. A proxy does not: calls on `this` inside the target never pass the door.",
 "in_your_world": "You meet these classes as `$Proxy` and a number in stack traces. They come from a framework that takes an interface from you and gives you an object. Examples are an HTTP client from an annotated interface, a mapper for SQL, and a transaction around a service. When a proxy is in the trace, look at the next line. It names the handler.\n\nWhen a wrapper such as `UndeclaredThrowableException` is in your log, read its causes to the end. The last one is the failure, and the first one says that an interface does not declare it.",
 "mistake": "The usual mistake is a handler with one line: `return method.invoke(target, args);`. It passes the first test, because the test calls a normal method that works. Then three things are wrong. `equals` asks the target, so a list cannot remove the proxy. An exception comes with two wrappers, so the `catch` of the caller does not see it. And a retry around it repeats a full default method.\n\nThe fix is to write the four cases at the start, in the order of this lesson. Then write one test for `proxy.equals(proxy)` and one for an exception.",
 "compare": {
  "title": "The four cases of a handler",
  "java": {"title": "Timed.java", "src": CASES_J},
  "kotlin": {"title": "Timed.kt", "src": CASES_K},
  "note": "The JVM does the same work for the two, and the four cases are the same. Two lines are different on purpose.\n\n`args` is `null` for a method with no parameters. Java gives this `null` to `m.invoke` with no problem. In Kotlin, the `*` copies the array first, so `*args` needs a real array.\n\nAnd a Java interface must declare its checked exceptions. A Kotlin interface declares none until you write `@Throws`."
 },
 "worked": {
  "title": "A fake seat desk with no class behind it",
  "steps": [
   {"say": "A test needs a `SeatDesk` that gives fixed answers and writes down the calls. A proxy with no target can do this. Before you read on, say which of the four cases it needs.",
    "code": jv("FakeDeskDemo", "static SeatDesk fakeDesk", "return (SeatDesk)") + "\n}", "lang": "java",
    "alt_code": kt("FakeDeskDemo", "fun fakeDesk", "} as KBookingDesk"), "alt_lang": "kotlin"},
   {"say": "It needs the first three. With no target, no `InvocationTargetException` can come. Now call the default method. The fake has no answer for `holdAndConfirm`, and it does not need one. The body of the interface runs, and its two calls come to the handler.",
    "code": "confirmed hold-hamlet\n[hold[Hamlet, ana], confirm[hold-hamlet]]", "lang": "text"},
   {"say": "Give the fake a wrong answer: the number 12 for `hold`, which returns a `String`. The handler returns it with no error. Then `checkcast` in the generated method fails, so the trace starts in the proxy. Look for the mistake in the answers, and not in the JDK.",
    "code": "ClassCastException in jdk.proxy1.$Proxy0", "lang": "text"},
   {"say": "Ask for a method with no answer. `answers.get` gives `null`, and for a method with an `int` result this is a `NullPointerException` far from its cause. So the handler checks first, and names the method. `FakeDeskDemo` prints each output of these steps.",
    "code": "no answer for: confirm", "lang": "text"}
  ]
 },
 "lab": {
  "title": "A proxy that retries and measures the seat desk",
  "minutes": 18,
  "files": ["labs/bytecode/src/main/java/workbench/bytecode/l04/ResilientProxy.java",
            "labs/bytecode/src/main/java/workbench/bytecode/l04/RetryPolicy.java",
            "labs/bytecode/src/main/java/workbench/bytecode/l04/CallRecorder.java"],
  "run": "./gradlew :bytecode:test --tests 'workbench.bytecode.l04.*'",
  "steps": [
   "Run the tests from the `labs` folder. All 7 fail, and only `ResilientProxy` needs your code. Read `SeatDesk`, and `FakeDesk` in the test.",
   "In `wrap`, make the proxy with `Proxy.newProxyInstance` and the class loader of `iface`. Return `iface.cast(proxy)`.",
   "Write the first two cases: the methods of `Object`, and then the default methods. `toString` gives `\"Resilient[\" + target + \"]\"`.",
   "Write the retry loop. Read the clock one time before it, and one time when the call ends. Then call `recorder.record` one time.",
   "Run the tests until all 7 pass. Then read `defaultMethodShellIsNotRetried`, and say why the desk saw one `hold`."
  ],
  "hints": [
   "The clock of the test moves 5 ms at each read. When the recorded time is not `5ms`, you read the clock more than two times.",
   "A new attempt needs two things: attempts are left, and `policy.retries(cause)` is true. The cause is `e.getCause()` of the `InvocationTargetException`.",
   "`throw cause;` compiles, because `InvocationHandler.invoke` has `throws Throwable`. The proxy lets `DeskUnavailableException` pass, because `hold` declares it."
  ],
  "done_when": "All 7 tests in `ResilientProxyTest` pass."
 },
 "drill": {
  "title": "The four cases from memory",
  "minutes": 5,
  "prompt": "Close this page. Write an `InvocationHandler` that measures the time of each call and records it with the name of the method. Put the four cases in the correct order. Then compare it with the answer, and say which case you forgot.",
  "answer": {"lang": "java", "src": CASES_J, "alt": {"lang": "kotlin", "src": CASES_K}}
 },
 "recap": [
  "`Proxy.newProxyInstance` makes a normal final class for your interfaces. Each of its methods packs the arguments and calls `invoke` on your handler.",
  "`equals`, `hashCode` and `toString` reach the handler. Answer them for the proxy itself, or a list cannot find the proxy.",
  "`Method.invoke` puts an exception in a wrapper, so throw its cause. A checked exception passes only when the interface declares it, so Kotlin needs `@Throws`.",
  "`invokeDefault` runs a default method with `this` as the proxy. Then the handler sees each call inside it.",
  "Retry the calls inside a default method, and never the method. A retry of the full method repeats work that succeeded.",
  "The JDK makes one class for each loader and list of interfaces. On the test Mac, a class cost about 1 millisecond, and a call about 5 nanoseconds."
 ],
 "quiz": [
  {"q": "A handler runs `method.invoke(target, args)` for each method, and unwraps exceptions. A program adds the proxy to an `ArrayList`, and later calls `listeners.remove(proxy)`. What occurs?",
   "options": ["The list removes it, because it compares references", "`remove` gives `false`, and the proxy stays in the list", "`remove` throws an `UndeclaredThrowableException`", "The list removes the target, and the proxy stays"], "answer": 1,
   "why": "`ArrayList.remove` uses `equals`. The handler sends `equals` to the target, and the target is not equal to the proxy. `ObjectMethodsDemo` shows it. A `HashSet` works, but only because `HashMap` compares the references first."},
  {"q": "A Kotlin interface has `fun fetch(): Prop`, and the class behind it calls a Java library that throws an `IOException`. The handler of the proxy unwraps exceptions correctly. What does the Kotlin caller get?",
   "options": ["An `IOException`, as in a direct call", "An `InvocationTargetException` with the cause", "A compiler error, because `fetch` declares nothing", "An `UndeclaredThrowableException` with the cause"], "answer": 3,
   "why": "The generated method lets a checked exception pass only when the interface method declares it. A Kotlin function declares none until you write `@Throws(IOException::class)`. Case 3 of `WrapperDemoKt` shows it."},
  {"q": "A service makes a new proxy of `SeatDesk` for each booking: 50,000 in one hour, with one class loader and one interface. How many proxy classes does the JDK make?",
   "options": ["One, and 50,000 small objects of it", "50,000, and the collector removes them", "One for each thread that makes a proxy", "None, because the proxy is a lambda"], "answer": 0,
   "why": "The JDK keeps the class under its loader and its ordered list of interfaces. Each later call makes only an object, in 6 to 27 microseconds on the test Mac. A list in a different order gives a second class."},
  {"q": "Your proxy retries each method that fails, and it forwards default methods with `method.invoke(target, args)`. The default method `holdAndConfirm` calls `hold` and then `confirm`. The first `confirm` fails. What does the seat desk get?",
   "options": ["One `hold` and one `confirm`", "One `hold` and two times `confirm`", "Two times `hold` and two times `confirm`", "Two times `hold` and one `confirm`"], "answer": 2,
   "why": "The body runs on the target, so the proxy sees only `holdAndConfirm`. When it fails, the handler repeats all of it. `RetryDemo` printed `[hold, confirm H1, hold, confirm H3]`. With `invokeDefault`, the desk gets one `hold`."},
  {"q": "`RealStockroom.pickBoth` is a normal method that calls `pick` two times on `this`. A proxy in front of it logs each call and forwards it. A caller runs `proxy.pickBoth(\"tea\", \"jam\")`. How many calls of `pick` are in the log?",
   "options": ["None", "One", "Two", "Two, but only after the JIT compiler ran"], "answer": 0,
   "why": "The body of `pickBoth` is in the class of the target, so `this` is the target, and its calls do not pass the proxy. `invokeDefault` cannot help here. It runs only bodies that are in an interface.",
   "from": "pat-05"}
 ],
 "flashcards": [
  {"front": "What does `Proxy.newProxyInstance` make for one interface?", "back": "A final class such as `jdk.proxy1.$Proxy0`. It extends `Proxy` and implements your interface."},
  {"front": "Which methods of `Object` reach an `InvocationHandler`?", "back": "`equals`, `hashCode` and `toString`. `getClass` is final, so it does not."},
  {"front": "What is `args` for a method with no parameters?", "back": "`null`. In Kotlin, use `args ?: emptyArray()` before the `*`."},
  {"front": "When does a caller get an `UndeclaredThrowableException`?", "back": "When the handler throws a checked exception that the interface method does not declare."},
  {"front": "What does `InvocationHandler.invokeDefault` do?", "back": "It runs the body of a default method with `this` as the proxy. So the calls inside it come to the handler."},
  {"front": "When does `Proxy` make a new class?", "back": "One time for each class loader with an ordered list of interfaces."},
  {"front": "Why must a proxy not retry a default method?", "back": "The calls inside it that succeeded occur again. Retry each inner call."}
 ],
 "terms": [
  {"term": "Dynamic proxy", "plain": "An object of a class that the JDK makes as the program runs. It implements interfaces, and sends each call to one handler."},
  {"term": "InvocationHandler", "plain": "The object with the method `invoke(proxy, method, args)`, which gets each call of a proxy."},
  {"term": "Target", "plain": "The real object behind a proxy."},
  {"term": "Boxing", "plain": "To put a value such as an `int` into an object such as an `Integer`."},
  {"term": "InvocationTargetException", "plain": "The wrapper that `Method.invoke` puts around an exception of the method."},
  {"term": "UndeclaredThrowableException", "plain": "The wrapper that a proxy puts around a checked exception that the method does not declare."},
  {"term": "invokeDefault", "plain": "A method of the JDK that runs a default method with `this` as the proxy."},
  {"term": "Self-invocation", "plain": "A call from an object to its own method through `this`. It does not go through a proxy."}
 ],
 "explain_back": {
  "prompt": "A person on your team wants one proxy that retries each call to a remote service. Explain the four cases of its handler, and the rule that keeps `holdAndConfirm` from a hold of two seats.",
  "answer": "The JDK makes one class for the interface, and each method of it calls our handler. First, the handler answers `equals`, `hashCode` and `toString` for the proxy, or a list cannot find the proxy. Second, it gives a default method to `invokeDefault`, so `this` is the proxy, and the calls inside come back to the handler. Third, it calls the target, and tries again only for the failures that we name, such as a timeout. Fourth, it throws the cause of an `InvocationTargetException`, so the caller gets the real exception. The retry is only in the third case. If `confirm` fails, we send `confirm` again, and the `hold` that succeeded stays one hold."
 },
 "deeper": {
  "minutes": 8,
  "body": "Where does the class go, and what does `Proxy` refuse? Run `ProxyRulesDemo` (or `ProxyRulesDemoKt`) from the `labs` folder:\n\n```bash\n" + run("ProxyRulesDemo") + "\n```\n\nOn the test Mac, with short names:\n\n```text\npublic interface: public final jdk.proxy1.$Proxy0, module jdk.proxy1\nnot public: final workbench.bytecode.l04.$Proxy1, module null\nRunnable, bootstrap loader: public final jdk.proxy2.$Proxy2, module jdk.proxy2\none method in two interfaces: ((Stand) both).name() gives the Method of Desk\na class: IllegalArgumentException: ...$Actor is not an interface\nthe wrong loader: IllegalArgumentException: ...$Desk referenced from a method is not visible from class loader: null\nthe constructor: jdk.proxy1.$Proxy3\n```\n\nAn interface that is not public pulls the class into its own package. Each class loader gets its own module for proxies. When two interfaces have the same method, the handler gets the `Method` of the first one in your list. The rule about the loader is the one that you meet with plugins: give the loader of the interface, `iface.getClassLoader()`.\n\nThe last line does not agree with the documentation. It says that `Constructor.newInstance` on such a class throws an `IllegalAccessException`. JDK 25.0.5 made the object. Follow the documentation, and use `newProxyInstance`.\n\nThe `NullPointerException` of the flag `saveGeneratedFiles` has its cause in `ProxyGenerator.java`. After the file is written, the method runs `return null;`, and the caller needs the bytes. In the source of JDK 21, this line was in a small inner class, so it did no harm. The source of JDK 24 and JDK 25 has the mistake."
 },
 "sources": [
  {"title": "Proxy (Java SE 25 API)", "url": PRX},
  {"title": "InvocationHandler (Java SE 25 API)", "url": IH},
  {"title": "JEP 416: Reimplement Core Reflection with Method Handles", "url": JEP},
  {"title": "ProxyGenerator.java of JDK 25 (OpenJDK source)", "url": GEN}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/cls04_stage.py)
from cls04_stage import STAGE
L["stage"] = STAGE
save(L, 5.8)
