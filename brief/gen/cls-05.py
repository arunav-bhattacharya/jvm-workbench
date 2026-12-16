"""Lesson cls-05, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cls-05.py

Each output of a demo in this lesson comes from a run of a lab demo, or of javap on its class file, on the test Mac
(Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21). The runs, the sources and the choice of each figure are in
brief/retrofit/cls-05.md.
The facts about Spring, Quarkus and Hibernate are from their documentation and source code, and the text says so.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, flow, sequence, tw

UNIT = "l05"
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

CLS = lambda name, lang="kotlin", s="main": f"bytecode/build/classes/{lang}/{s}/workbench/bytecode/l05/{name}.class"
SPR = "https://docs.spring.io/spring-framework/reference/core/aop/proxying.html"
TX = "https://docs.spring.io/spring-framework/reference/data-access/transaction/declarative/annotations.html"
BOOT = "https://raw.githubusercontent.com/spring-projects/spring-boot/v3.5.0/spring-boot-project/spring-boot-autoconfigure/src/main/java/org/springframework/boot/autoconfigure/aop/AopAutoConfiguration.java"
CDI = "https://quarkus.io/guides/cdi-reference"
CDI0 = "https://quarkus.io/guides/cdi"
ARC = "https://github.com/quarkusio/quarkus/blob/main/independent-projects/arc/processor/src/main/java/io/quarkus/arc/processor/BeanGenerator.java"
KSP = "https://kotlinlang.org/docs/kotlin-spring-plugin.html"
BB = "https://bytebuddy.net"
HIB = "https://raw.githubusercontent.com/hibernate/hibernate-orm/main/documentation/src/main/asciidoc/introduction/Interacting.adoc"
CGL = "https://github.com/cglib/cglib"

# ------------------------------------------------------------------ part 1 (the video is at this index)
S0 = """Use a subclass to stand in for a class with no interface. A subclass can replace the methods of its parent, and each caller accepts it.

The light desk of the theatre uses the class `CueRunner`. Its `run` method runs one cue, such as `LX-14`, and first calls `this.check(cue)`. There is no interface, so a JDK proxy cannot help. This is a stand-in, written by hand:

""" + pair(jv("HandSubclassDemo", "static class TimedCueRunner", "log(\"run\", start)") + "\n        }\n    }\n    // check in the same way\n}", kt("HandSubclassDemo", "class KTimedCueRunner", "log(\"run\", start)") + "\n        }\n    }\n    // check in the same way\n}") + """

`super.run(cue)` runs the original body on this same object. You can do work before it and after it.

For many classes, let a library write the subclass as the program runs. Byte Buddy does this. You give it four things:

""" + pair("""Class<? extends CueRunner> sub = new ByteBuddy()
        .subclass(CueRunner.class)                        // 1. the parent class
        .method(isDeclaredBy(CueRunner.class))            // 2. the methods to replace
        .intercept(MethodDelegation.withDefaultConfiguration()
                .filter(named("intercept"))
                .to(new InSubclass()))                    // 3. the interceptor
        .make()
        .load(CueRunner.class.getClassLoader())           // 4. the loader above the new one
        .getLoaded();""", """val sub: Class<out KCueRunner> = ByteBuddy()
    .subclass(KCueRunner::class.java)                     // 1. the parent class
    .method(isDeclaredBy(KCueRunner::class.java))         // 2. the methods to replace
    .intercept(MethodDelegation.withDefaultConfiguration()
        .filter { it.name == "intercept" }
        .to(KInSubclass()))                               // 3. the interceptor
    .make()
    .load(KCueRunner::class.java.classLoader)             // 4. the loader above the new one
    .loaded""") + """

The interceptor is an object with a method that runs in place of the original:

""" + pair(jv("TwoModelsDemo", "public Object intercept(@Origin Method m, @SuperCall", "return original.call()") + "\n}", kt("TwoModelsDemo", "fun intercept(@Origin m: Method, @SuperCall", "return original.call()") + "\n}") + """

Byte Buddy reads the annotations on its parameters. `@Origin` gives the method that the caller used. `@SuperCall` gives an object that runs the original body.

`TwoModelsDemo` prints the new class. On the test Mac:

```text
generated workbench.bytecode.l05.TwoModelsDemo$CueRunner$ByteBuddy$lHf6HYFc
declares  [check, check$accessor$YhX6DMeD, run, run$accessor$YhX6DMeD]
ran LX-14 (checked LX-14), on the main stage
```

The last part of each name is different in each run, so do not write code that needs it. Each method has an accessor: a small method that calls `super`, for the object of `@SuperCall`.

Next action: run the two demos of the box, and compare the subclass by hand with the list of methods."""
L0 = ("One call of the generated subclass. The caller calls run. The subclass calls intercept on the interceptor. The interceptor calls the original, the subclass runs super.run on itself, and the result goes back to the interceptor, to the subclass and to the caller.")
PA0 = [("Caller", "sky"), (("Generated subclass", "Subclass"), "stone"), ("Interceptor", "mint")]
R0 = [("call", 0, 1, ("run(\"LX-14\")", "run(…)")), ("call", 1, 2, ("intercept(method, original)", "intercept(…)")),
      ("note", 2, ("work before", "before"), "mint"), ("call*", 2, 1, ("original.call()", "original()")), ("note", 1, "super.run", "stone"),
      ("reply", 1, 2, "a result"), ("note", 2, ("work after", "after"), "mint"), ("reply", 2, 1, "a result"), ("reply", 1, 0, "a result")]
FIG0 = figure("The interceptor decides when the original body runs",
              "One call of `run`, from the top to the bottom.",
              sequence(L0, PA0, R0), sequence(L0, PA0, R0, wide=False),
              "From `TwoModelsDemo`, with Byte Buddy 1.18.17 and JDK 25.0.5 on the test Mac.")

# ------------------------------------------------------------------ part 2
S1 = """Look for `final` before you blame the tool. A generated subclass can take over only a method that a subclass can override.

`OverrideRulesDemo` asks Byte Buddy for each method of `LightDesk`. Then it calls `all()`, and this method calls the six others:

```java
""" + jv("OverrideRulesDemo", "public static class LightDesk", "public void all()").replace("public void all() { publicCue(); protectedCue(); packageCue(); privateCue(); finalCue(); staticCue(); }", "public void all() { publicCue(); protectedCue(); packageCue(); /* ... */ }") + """
}
```

```kotlin
""" + kt("OverrideRulesDemo", "open class KLightDesk", "fun plainCue()") + """

    open fun all() { openCue(); protectedCue(); /* ... */ }
}
```

On the test Mac, the Java demo and its Kotlin twin printed:

```text
the interceptor saw [all, publicCue, protectedCue]
the interceptor saw [all, openCue, protectedCue, internalCue$labs_bytecode_demo]
```

Four methods of the Java class are missing. `finalCue` and `privateCue` cannot have an override. A static method belongs to the class, and not to an object. The fourth one, `packageCue`, has no `private` and no `public`. The new class has a class loader of its own, so for the JVM it is in a different package. The lesson on class loading has this rule.

The important point is the silence. No error comes, and no warning. The methods run, and your interceptor does not see them.

In Kotlin, each class and each method is final until you write `open`. So `plainCue` is missing too. `internalCue` is there, because `internal` is public in the class file, with a longer name.

A final class is different: there you get an error. For a `String`, a record, a data class or a normal Kotlin class, it is:

```text
Cannot subclass primitive, array or final types: class workbench.bytecode.l05.KFinalDesk
```

You can write `open` on the class and on each method. Or the compiler plugin all-open does it for each class with an annotation that you choose. The lesson on compiler plugins shows it.

Next action: run the box below, and make one of the missing methods appear."""
L1 = ("The class LightDesk with five methods, and the generated subclass. publicCue and protectedCue have an override in the subclass. packageCue, privateCue and finalCue have none.")
M1 = [("publicCue", 1), ("protectedCue", 1), ("packageCue", 0), ("privateCue", 0), ("finalCue", 0)]
def members(wide):
    W = 700 if wide else 340
    w, gap = (180, 60) if wide else (132, 36)
    xa, xb = W / 2 - gap / 2 - w, W / 2 + gap / 2
    s = Svg(W, 222, L1)
    s.text(xa + w / 2, 16, "LightDesk", "cap"); s.text(xb + w / 2, 16, "generated subclass" if wide else "subclass", "cap")
    s.rect(xb - 10, 26, w + 20, 190, "ghost", rx=8)
    for i, (n, o) in enumerate(M1):
        y = 34 + i * 36
        s.card(xa, y, w, 29, n, "acc" if n == "finalCue" else "sky")
        if o:
            s.card(xb, y, w, 29, "override", "mint")
            s.line(xb - 4, y + 14.5, xa + w + 5, y + 14.5, "ln", True)
    return s.svg()
FIG1 = figure("A final method has no override, so the interceptor never sees it",
              "The methods of the class, and the overrides in the generated subclass. An arrow is the call of `super`.",
              members(True), members(False),
              "From `OverrideRulesDemo` on the test Mac. The static method also has no override.")

# ------------------------------------------------------------------ part 3
S2 = """For each generated proxy, ask one question: on which object does the original body run? The answer decides what occurs with a call on `this`.

There are two models. The two use a generated subclass, and only the interceptor is different.

In the first model, the proxy is the object. There is one `CueRunner`, and it is the generated one. The interceptor runs the original body on it, with `original.call()`.

In the second model, the proxy forwards. There are two objects: the proxy, and a target of the normal class. The interceptor calls the method again on the target:

""" + pair(jv("TwoModelsDemo", "public Object intercept(@Origin Method m, @AllArguments", "return m.invoke(target, args)") + "\n}", kt("TwoModelsDemo", "fun intercept(@Origin m: Method, @AllArguments", "return m.invoke(target, *args)") + "\n}") + """

`run` calls `this.check(cue)` in its body. `TwoModelsDemo` writes down what each interceptor sees. On the test Mac:

```text
subclass model:   [intercepted run, intercepted check]
forwarding model: [forwarded run], constructors run: 2
```

In the first line, `this` is the generated object. So `this.check` finds the override, and the interceptor runs again. In the second line, `this` is the target. The target is a normal `CueRunner` with no override, and the call stays inside it.

No change in the forwarding interceptor can repair this. It sees a call only when the caller uses the proxy object.

This is the same question as for default methods in the lesson on JDK proxies. A JDK proxy that forwards is the second model too.

The last number is a second difference. To make the proxy with `newInstance`, Java runs the constructor of `CueRunner` again. If the constructor opens a connection or starts a thread, this occurs two times. The next part shows what follows from the second object.

Next action: run the box below, and then make `check` final."""
L2 = ("The call run with two models. On the left there is one object. The overrides call the body of run, the body of run calls back to the overrides, and they call the body of check. "
      "On the right there are two objects. The overrides of the proxy call the body of run in the target, and the body of run calls the body of check directly.")
def model(two):
    def draw(s, x, y):
        if two:
            s.rect(x + 6, y, 134, 150, "ghost", rx=8); s.rect(x + 172, y, 142, 150, "ghost", rx=8)
            s.text(x + 73, y + 143, "the proxy", "cap sm"); s.text(x + 243, y + 143, "the target", "cap sm")
        else:
            s.rect(x + 6, y, 308, 150, "ghost", rx=8); s.text(x + 160, y + 143, "one object", "cap sm")
        s.card(x + 16, y + 12, 112, 110, "overrides", "mint", sub="interceptor")
        s.card(x + 178, y + 12, 128, 38, "body of run", "sky")
        s.card(x + 178, y + 84, 128, 38, "body of check", "acc" if two else "sky")
        s.line(x + 132, y + 22, x + 173, y + 22, "ln", True)
        if two:
            s.line(x + 243, y + 54, x + 243, y + 79, "ln", True)
        else:
            s.line(x + 174, y + 40, x + 133, y + 40, "ln", True); s.line(x + 132, y + 103, x + 173, y + 103, "ln", True)
    return draw
P2 = (("the proxy is the object: log of 2", model(False)), ("the proxy forwards: log of 1", model(True)))
FIG2 = figure("With two objects, the call of `check` does not go through the overrides",
              "One call of `run`, and the way to `check`. A dashed frame is one object.",
              compare(L2, 152, *P2), compare(L2, 152, *P2, wide=False),
              "The logs are from `TwoModelsDemo` on the test Mac.")

# ------------------------------------------------------------------ part 4
S3 = """Do not call a final method, and do not read a field, through a proxy that forwards. They use the fields of the proxy, and these are empty.

The proxy is an object of a subclass, so it has each field of the parent. But nobody fills them. The real data is in the target.

`OwnFieldsDemo` has a class with one open method and one final method. The two do the same work:

""" + pair(jv("OwnFieldsDemo", "public void book(String seat)", "public final void bookFinal"), kt("OwnFieldsDemo", "open fun book", "fun bookFinal")) + """

The demo makes the proxy with no constructor. Frameworks do this, so that the constructor does not run two times. Spring uses the library Objenesis for it, as its documentation says. The demo uses a factory class of the JDK. On the test Mac:

```text
the constructor runs
book:
  begin
  saved B12
bookFinal:
  NullPointerException: Cannot invoke "...SeatStore.save(String)" because "this.store" is null
```

`book` has an override. The interceptor printed `begin`, and forwarded the call to the target, which has a store.

`bookFinal` has no override. So the proxy runs the inherited body on itself, and `store` is `null` there. A `private final` field with a value from the constructor is `null` in the proxy. The compiler cannot see this.

There is a worse case. When the proxy gets its own store from a constructor, `bookFinal` gives no error. It saves the seat, and it skips the interceptor. The box shows this.

In Kotlin, this trap is one missing word. `open class Bookings` with a normal `fun book` gives a class that a framework can subclass, and a method that it cannot override. The worked example below has such a class.

A field has the same problem. A field has no override in Java, so `proxy.store` reads the field of the proxy. The Quarkus guide has a rule for this: do not read or write a field of such a bean from another class.

Next action: run the box below, and then use a real constructor."""
L3 = ("Two calls on one proxy that forwards. On the left, book has an override, so the call goes to the target, and its store has a value. On the right, bookFinal has no override, so the body runs on the proxy, and its store is null.")
def own(final):
    def draw(s, x, y):
        s.card(x + 10, y, 130, 34, "bookFinal()" if final else "book()", "sky")
        s.line(x + 75, y + 38, x + 75, y + 59, "ln", True)
        s.rect(x + 2, y + 64, 146, 112, "ghost", rx=8); s.rect(x + 172, y + 64, 146, 112, "ghost", rx=8)
        s.card(x + 10, y + 72, 130, 34, "parent body" if final else "override", "stone" if final else "mint")
        s.card(x + 10, y + 122, 130, 34, "store: null", "acc" if final else "butter")
        s.card(x + 180, y + 72, 130, 34, "body", "stone"); s.card(x + 180, y + 122, 130, 34, "store: filled", "butter")
        s.text(x + 75, y + 170, "the proxy", "cap sm"); s.text(x + 245, y + 170, "the target", "cap sm")
        if final:
            s.line(x + 75, y + 109, x + 75, y + 119, "ln", True)
        else:
            s.line(x + 144, y + 89, x + 175, y + 89, "ln", True); s.line(x + 245, y + 109, x + 245, y + 119, "ln", True)
    return draw
P3 = (("an open method", own(False)), ("a final method", own(True)))
FIG3 = figure("A final method runs on the proxy, and the fields of the proxy are empty",
              "Two calls on one proxy that forwards, and the store that each body finds.",
              compare(L3, 178, *P3), compare(L3, 178, *P3, wide=False),
              "From `OwnFieldsDemo` on the test Mac. The demo makes the proxy with no constructor.")

# ------------------------------------------------------------------ part 5
S4 = """In Spring, call a `@Transactional` method from another bean. A call on `this` gets no transaction, because a Spring proxy forwards.

A bean is an object that the framework makes for you. Spring AOP adds extra work around the methods of a bean, such as a transaction. `TransactionDemo` shows the model of Spring with no framework: `book` has the annotation, and `bookAll` calls `this.book(seat)` for each seat.

""" + pair(jv("TransactionDemo", "public static class TicketDesk", "public void bookAll") + "\n}", kt("TransactionDemo", "open class KTicketDesk", "open fun bookAll") + "\n}") + """

The interceptor prints `begin` and `commit` around each method with the annotation. On the test Mac, with a proxy that forwards:

```text
the proxy forwards, book:
  begin
    book A1
  commit
the proxy forwards, bookAll:
    book B1
    book B2
```

`bookAll` saved two seats with no transaction, and no error came.

The rest of this part is not measured on the test Mac. The source is the documentation of Spring, and the code of Spring Boot 3.5 ([AopAutoConfiguration](""" + BOOT + """)).

| In your class | What Spring does |
|---|---|
| It implements an interface | Spring Framework makes a JDK proxy |
| It has no interface | a generated subclass, with CGLIB |
| The application uses Spring Boot | a generated subclass in both cases, until you set `spring.aop.proxy-target-class=false` |
| A final class | Spring cannot make a subclass of it |
| A final or private method | it runs with no extra work |

CGLIB is an older library for the same job as Byte Buddy. [Its own page](""" + CGL + """) says that nobody maintains it. Spring has its own copy in `spring-core`.

What do you do with `bookAll`? The best repair is to move `book` to a second bean. Then the call goes through a proxy. Or put the annotation on `bookAll` too, when one transaction for all seats is correct. Spring also has AspectJ, a tool that writes the extra work into the bytecode of your class. Then there is no proxy.

For Kotlin, the compiler plugin `kotlin-spring` opens each class with a Spring annotation such as `@Component`, `@Service` or `@Transactional`, and also its members. A project from start.spring.io has it.

Next action: run the box below, and put the annotation on `bookAll`."""
L4 = ("A controller, a Spring proxy and the target bean. The controller calls bookAll on the proxy. bookAll has no annotation, so the proxy forwards the call. The target calls book on this for each seat. No transaction starts. Then the calls return.")
PA4 = [("Controller", "sky"), (("Spring proxy", "Proxy"), "stone"), (("TicketDesk", "Desk"), "lilac")]
R4 = [("call", 0, 1, ("bookAll(seats)", "bookAll(…)")), ("note", 1, ("no annotation here", "no work"), "stone"), ("call", 1, 2, ("bookAll(seats)", "bookAll(…)")),
      ("note", 2, ("this.book(\"B1\")", "this.book"), "acc", "no transaction"), ("note", 2, ("this.book(\"B2\")", "this.book"), "lilac", "no transaction"),
      ("reply", 2, 1, "returns"), ("reply", 1, 0, "returns")]
R4p = R4[:3] + [("note", 2, "this.book", "acc"), ("note", 2, "this.book", "lilac")] + R4[5:]
FIG4 = figure("The proxy sees `bookAll`, and never the two calls of `book`",
              "One call of `bookAll` through a proxy that forwards.",
              sequence(L4, PA4, R4), sequence(L4, PA4, R4p, wide=False),
              "The order is from `TransactionDemo` on the test Mac. That Spring works in the same way is from its documentation.")

# ------------------------------------------------------------------ part 6
S5 = """In Quarkus, a call on `this` does start the transaction. The bean itself is a generated subclass, so the first model applies.

This is the last output of `TransactionDemo`, with the same class and the other interceptor:

```text
the proxy is the object, bookAll:
  begin
    book B1
  commit
  begin
    book B2
  commit
```

Quarkus makes its classes when you build the application, and not when it starts. Its container, ArC, writes normal class files. A container is the part of a framework that makes the beans. ArC can write two classes for one bean:

- `TicketDesk_Subclass` extends your class, and runs the interceptors. ArC makes the bean from this class. So `this` is the subclass, and `this.book` finds the override.
- `TicketDesk_ClientProxy` also extends your class, and it forwards. It is for a bean with a scope such as `@ApplicationScoped` or `@RequestScoped`. It finds the correct bean for each call.

Not measured on the test Mac. The sources are the guide to CDI of Quarkus, and the code of ArC: `BeanGenerator` writes `new ..._Subclass(...)` for a bean that has interceptors. The guide calls this behavior self-interception, and says that the CDI standard does not define it. CDI is the Java standard for beans.

So one class can change its behavior when you move it. From Spring to Quarkus, `bookAll` gets one transaction for each seat. From Quarkus to Spring, it loses them. No line of your code changes, and no compiler tells you. Write a test that counts the transactions before you move.

ArC also removes `final` where it needs to. The setting `quarkus.arc.transform-unproxyable-classes` is `true` by default. The guide for Kotlin still uses the all-open plugin. Follow the guide, and check with `javap` and a test.

| | A call on `this` | The class is made |
|---|---|---|
| JDK proxy, Spring | goes past the proxy | as the program runs |
| Quarkus ArC | goes through the interceptors | when you build |

Next action: read the last six lines of the demo with the box below, and say where the two commits come from."""
L5 = ("The way of one call in Quarkus. The caller calls the client proxy. The client proxy finds the bean, which is the generated subclass. The subclass runs the interceptors, and then your body with super. A call on this goes from your body back to the subclass.")
F5 = [("caller", None, "sky"), ("client proxy", "finds the bean", "stone"), ("subclass", "interceptors", "mint"), ("your body", "super.book", "sky")]
def arc(wide):
    if wide:
        s, w = Svg(700, 132, L5), 144.5
        for i, (t, sub, hue) in enumerate(F5):
            x = 10 + i * (w + 34)
            s.card(x, 8, w, 56, t, hue, sub=sub)
            if i: s.line(x - 30, 36, x - 6, 36, "ln", True)
        xb, xs = 10 + 3 * (w + 34) + w / 2, 10 + 2 * (w + 34) + w / 2
        m = (xb + xs) / 2
        s.line(xb, 68, xb, 111, "ln"); s.line(xb, 111, m + 60, 111, "ln"); s.line(m - 60, 111, xs, 111, "ln"); s.line(xs, 111, xs, 69, "ln", True)
        s.card(m - 56, 97, 112, 28, "this.book()", "acc")
        s.text(10, 116, "one object: the subclass and your body", "cap", "start")
        return s.svg()
    s = Svg(340, 300, L5)
    for i, (t, sub, hue) in enumerate(F5):
        y = 4 + i * 78
        s.card(35, y, 148, 52, t, hue, sub=sub)
        if i: s.line(109, y - 22, 109, y - 5, "ln", True)
    s.line(187, 264, 249, 264, "ln"); s.line(249, 264, 249, 242, "ln"); s.line(249, 206, 249, 186, "ln"); s.line(249, 186, 188, 186, "ln", True)
    s.card(193, 210, 112, 28, "this.book()", "acc")
    return s.svg()
FIG5 = figure("In Quarkus, a call on `this` goes back to the interceptors",
              "The way of one call to a bean with a scope and an interceptor.",
              arc(True), arc(False),
              "From the Quarkus guide to CDI and the source code of ArC, and not from a run. `TransactionDemo` has the same model.")

# ------------------------------------------------------------------ the record
L = {
 "id": "cls-05", "format": 2,
 "title": "Generated proxies: Byte Buddy, Spring AOP and Quarkus interceptors",
 "minutes": 70,
 "goal": "By the end, you can make a subclass proxy with Byte Buddy. You can say if a proxy is the object or forwards to a target. From this, you can predict if Spring or Quarkus sees a call on `this`, and what a final method does.",
 "before": [{"id": "cls-04", "idea": "A JDK proxy stands in for an interface only, and its handler decides what `this` is in a default method."},
            {"id": "cls-01", "idea": "The same package name in two class loaders is two packages for the JVM."},
            {"id": "pat-05", "idea": "A call on `this` inside the target does not go through a proxy."}],
 "warmup": {
  "q": "A class has `bookAll(seats)`, which calls `this.book(seat)` for each seat. Only `book` has `@Transactional`, which asks the framework for a database transaction. A controller calls `bookAll`. Does each `book` get a transaction in Spring Boot, and in Quarkus?",
  "options": ["Yes in both: the annotation is on `book`", "No in Spring Boot, and yes in Quarkus", "Yes in Spring Boot, and no in Quarkus", "No in both: the call is on `this`"],
  "answer": 1,
  "why": "A Spring proxy forwards to a separate object, so `this.book` does not go through it. In Quarkus, the bean itself is a generated subclass, so `this.book` finds the override. `TransactionDemo` shows the two models with one class. The facts about the frameworks are from their documentation."
 },
 "sections": [
  {"h": "A subclass can stand in for a class with no interface", "body": S0, "figure": FIG0,
   "refs": [{"title": "Byte Buddy", "url": BB, "kind": "docs"}],
   "try": {"title": "By hand, and from the library", "minutes": 5,
    "steps": [f"From the `labs` folder, run `{run('HandSubclassDemo')}`.",
              f"Run `{run('TwoModelsDemo')}` two times. Compare the two class names.",
              "In the second demo, find the methods that the generated class declares. Say why `stage` is not in the list."],
    "code": demo("HandSubclassDemo"),
    "expect": "The first demo measures `check` and `run`, and then prints `main stage` with no time. The first round takes some milliseconds, because the JDK links the text with `+`. The second one takes 2 and 15 microseconds on the test Mac. The class of Byte Buddy has `check`, `run` and an accessor for each. `stage` is final, so the class inherits it."}},
  {"h": "A generated class takes over only what it can override", "body": S1, "figure": FIG1,
   "refs": [{"title": "Spring Framework: Proxying mechanisms", "url": SPR, "kind": "docs"}],
   "try": {"title": "Make a method appear", "minutes": 4,
    "steps": [f"Run `{run('OverrideRulesDemo')}`, and then `{run('OverrideRulesDemoKt')}`.",
              "In the Java demo, remove `final` from `finalCue`. In the Kotlin demo, write `open` before `fun plainCue`.",
              "Write the two lists that you expect. Then run the two demos again, and change them back."],
    "code": demo("OverrideRulesDemo"),
    "expect": "Before the change, the lists are as in the text. After it, the Java list ends with `finalCue`, and the Kotlin list ends with `plainCue`. The two lines about `String` and `Cue` do not change: a record is always final, and no keyword can open it."}},
  {"h": "Is the proxy the object, or does it forward?", "body": S2, "figure": FIG2,
   "try": {"title": "Make `check` final", "minutes": 4,
    "steps": [f"Run `{run('TwoModelsDemo')}`. Compare the lines `subclass model` and `forwarding model`.",
              "Write `final` before `String check` in `CueRunner`. Say which of the two lines changes.",
              "Run it again, and then change it back."],
    "code": demo("TwoModelsDemo"),
    "expect": "First `[intercepted run, intercepted check]` and `[forwarded run], constructors run: 2`. With a final `check`, the first line is `[intercepted run]`, and the class declares only `run` and its accessor. The second line does not change, because it never saw `check`."}},
  {"h": "A proxy that forwards has its own empty fields", "body": S3, "figure": FIG3,
   "refs": [{"title": "Spring Framework: Proxying mechanisms", "url": SPR, "kind": "docs"}, {"title": "Quarkus: Introduction to CDI", "url": CDI0, "kind": "docs"}],
   "try": {"title": "Give the proxy its own store", "minutes": 5,
    "steps": [f"Run `{run('OwnFieldsDemo')}`.",
              "In `main`, replace `withoutConstructor(type)` with `type.getDeclaredConstructor(SeatStore.class).newInstance(new SeatStore())`.",
              "Before you run it again, write the lines that you expect after `bookFinal:`.",
              "Change it back."],
    "code": demo("OwnFieldsDemo"),
    "expect": "First the `NullPointerException` of the text. After the change, `the constructor runs` is there two times, and `bookFinal` prints `saved B13` with no `begin`. The exception is gone, but the call still skips the interceptor. With a real transaction, you find this only in the data."}},
  {"h": "Spring forwards, so a call on `this` gets no transaction", "body": S4, "figure": FIG4,
   "refs": [{"title": "Spring Framework: Proxying mechanisms", "url": SPR, "kind": "docs"}, {"title": "Spring Framework: Using @Transactional", "url": TX, "kind": "docs"}, {"title": "kotlin-spring compiler plugin", "url": KSP, "kind": "docs"}],
   "try": {"title": "One transaction for all seats", "minutes": 5,
    "steps": [f"Run `{run('TransactionDemo')}`. Count the `begin` lines of each of the three calls.",
              "Put `@Transactional` on `bookAll` too. Write the number of `begin` lines that you expect for each call.",
              "Run it again, and then remove the annotation."],
    "code": demo("TransactionDemo"),
    "expect": "First 1, 0 and 2. After the change, 1, 1 and 3. With the proxy that forwards, the two seats are now inside one transaction. With the other model, the demo starts a new one inside it. A real framework decides this with a setting of the annotation: it normally joins the transaction that is there."}},
  {"h": "In Quarkus, the bean is the generated subclass", "body": S5, "figure": FIG5,
   "refs": [{"title": "Quarkus: CDI reference", "url": CDI, "kind": "docs"}, {"title": "BeanGenerator.java (Quarkus source)", "url": ARC, "kind": "docs"}],
   "try": {"title": "Read a class as a framework reads it", "minutes": 4,
    "steps": [f"Run `{run('TransactionDemoKt')}`. Say which interceptor gives the last six lines.",
              "Run the two commands of the box. They show the Kotlin class `BoxOffice` of the lab.",
              "For each method, say if a generated subclass can take it over."],
    "code": bash("./gradlew -q :bytecode:classes --offline", "javap -p " + CLS("BoxOffice")),
    "expect": "`KProxyIsTheObject` gives the last six lines. `BoxOffice` is a `public final class`, and each of its six methods is `public final`, also the getter and the setter of `venue`. So no tool can make a subclass of it. In the lab, you open it."}}
 ],
 "analogy": "Picture the costume department of the theatre. A role with no job card still needs a stand-in, so the department makes a full costume. In a costume, a person can do each thing of the role, and one thing more.\n\nThe costume is the generated subclass. Now ask who wears it. In the first case, the actor wears it. When the actor talks to himself, it is a person in the costume who talks. In the second case, a double wears it at the door, and passes each request to the actor inside. When the actor inside talks to himself, the double does not hear it.\n\nThe picture breaks in one place. The double at the door has pockets too, and they are empty. A real double knows this. A final method looks in the pockets of the double, finds nothing, and throws an exception.",
 "in_your_world": "You meet these classes in stack traces, as names with `$$SpringCGLIB$$`, `_Subclass`, `_ClientProxy` or `$ByteBuddy$`. The name tells you the model, so you know if a call on `this` counts.\n\nLook for this bug in code that you already have: a public method with no annotation that calls an annotated method of the same class. Transactions, caches, retries and permissions all have it. In Spring, none of them works there.",
 "mistake": "The usual mistake is to test `@Transactional` with a call from outside, and then to use it from inside. The test calls `desk.book(seat)` on the bean, and the transaction is there. The program calls `bookAll`, which calls `this.book(seat)`, and the transaction is not there.\n\nThe mistake gives no error. You see it when a failure in the middle leaves half of the seats in the database. To fix it, move the annotated method to a second bean, and test `bookAll` with a failure at the second seat.",
 "compare": {
  "title": "A subclass proxy that measures the time",
  "java": {"title": "Timed.java", "src": "public class Timer {\n    @RuntimeType\n    public Object intercept(@Origin Method m, @SuperCall Callable<?> original) throws Exception {\n        long start = System.nanoTime();\n        try {\n            return original.call();\n        } finally {\n            System.out.println(m.getName() + \" took \" + (System.nanoTime() - start) + \" ns\");\n        }\n    }\n}\n\n// a Java class and its methods are open until you write `final`\nBoxOffice timed = new ByteBuddy()\n        .subclass(BoxOffice.class)\n        .method(isPublic().and(isDeclaredBy(BoxOffice.class)))\n        .intercept(MethodDelegation.withDefaultConfiguration()\n                .filter(named(\"intercept\")).to(new Timer()))\n        .make().load(BoxOffice.class.getClassLoader()).getLoaded()\n        .getDeclaredConstructor().newInstance();"},
  "kotlin": {"title": "Timed.kt", "src": "class Timer {\n    @RuntimeType\n    fun intercept(@Origin m: Method, @SuperCall original: Callable<*>): Any? {\n        val start = System.nanoTime()\n        try {\n            return original.call()\n        } finally {\n            println(\"${m.name} took ${System.nanoTime() - start} ns\")\n        }\n    }\n}\n\n// BoxOffice and each method need `open`\nval timed: BoxOffice = ByteBuddy()\n    .subclass(BoxOffice::class.java)\n    .method(isPublic<MethodDescription>().and(isDeclaredBy(BoxOffice::class.java)))\n    .intercept(MethodDelegation.withDefaultConfiguration()\n        .filter(named(\"intercept\")).to(Timer()))\n    .make().load(BoxOffice::class.java.classLoader).loaded\n    .getDeclaredConstructor().newInstance()"},
  "note": "The calls of Byte Buddy are the same. The classes that they work on are not.\n\nA Java class is open until you write `final`. A Kotlin class is final until you write `open`. So this builder gives an error for a final Kotlin class, and says nothing about a final method.\n\nKotlin also needs the type in `isPublic<MethodDescription>()`, because the compiler cannot find it. And in both languages, the filter on the name `intercept` is necessary. Without it, Byte Buddy also looks at `equals` and `toString` of your interceptor."
 },
 "worked": {
  "title": "A Kotlin service with no transaction",
  "steps": [
   {"say": "A Spring service in Kotlin saves seats. Somebody wrote `open` on the class, because the application did not start without it. Now it starts. Before you read on, say what `book` does when a controller calls it.",
    "code": "@Service\nopen class Bookings(private val store: SeatStore) {\n    @Transactional\n    fun book(seat: String) = store.save(seat)\n}", "lang": "kotlin", "alt_lang": "java",
    "alt_code": "// the same class, as kotlinc writes it\n@Service\npublic class Bookings {\n    private final SeatStore store;\n    public Bookings(SeatStore store) { this.store = store; }\n\n    @Transactional\n    public final void book(String seat) { store.save(seat); }\n}"},
   {"say": "Ask `javap -p`. The demo of this lesson has the same form, with the method `bookFinal`. The class has no `final`, so a framework can make a subclass. The method is `public final`, so the subclass cannot override it.",
    "code": "// javap -p bytecode/build/classes/kotlin/demo/workbench/bytecode/l05/KBookings.class\npublic class workbench.bytecode.l05.KBookings {\n  private final workbench.bytecode.l05.KSeatStore store;\n  public workbench.bytecode.l05.KBookings(workbench.bytecode.l05.KSeatStore);\n  public void book(java.lang.String);\n  public final void bookFinal(java.lang.String);\n}", "lang": "text"},
   {"say": "Follow the call. The proxy has no override, so the inherited body runs on the proxy. No transaction starts. And Spring makes such a proxy with no constructor, so `store` is `null` there. `OwnFieldsDemoKt` shows this end with Byte Buddy.",
    "code": "bookFinal:\n  NullPointerException: Cannot invoke \"workbench.bytecode.l05.KSeatStore.save(String)\" because \"this.store\" is null", "lang": "text"},
   {"say": "Repair the build, and not one method. The plugin `kotlin-spring` opens the class and its members when it sees `@Service`. Then remove the `open` that somebody wrote by hand, and look at the class file again: `book` is no longer final.",
    "code": "// build.gradle.kts\nplugins {\n    kotlin(\"jvm\") version \"2.4.21\"\n    kotlin(\"plugin.spring\") version \"2.4.21\"\n}", "lang": "kotlin", "solo": True}
  ]
 },
 "lab": {
  "title": "Measure a Kotlin class with the two models",
  "minutes": 18,
  "files": ["labs/bytecode/src/main/kotlin/workbench/bytecode/l05/BoxOffice.kt", "labs/bytecode/src/main/kotlin/workbench/bytecode/l05/TimingProxies.kt"],
  "run": "./gradlew :bytecode:test --tests 'workbench.bytecode.l05.*'",
  "steps": [
   "Run the tests from the `labs` folder. All 6 fail with `NotImplementedError`. Read `BoxOffice`: `price` calls two of its own methods.",
   "In `TimingProxies`, write a private function that makes a subclass with Byte Buddy and gives back a new object. Take the form of part 1.",
   "Write an interceptor with `@Origin` and `@SuperCall`. It reads the clock before and after the call. Use it in `subclassTimed`.",
   "Run the tests. The message is now `Cannot subclass primitive, array or final types`. Open `BoxOffice` and its three price methods, and leave `welcome` final.",
   "Write the second interceptor, with `@AllArguments` and a target. Use it in `forwardingTimed`, and run the tests until all 6 pass."
  ],
  "hints": [
   "`Cannot resolve ambiguous delegation` means that Byte Buddy also looked at `equals` or `toString` of your interceptor. Add the filter on the name `intercept`.",
   "The clock of the test moves 1 ms at each read. `price` takes 5 ms when the proxy is the object, and 1 ms when it forwards. Say why before you look at the test.",
   "When the call fails, record it with `failed = true`, and throw the original exception. `method.invoke` puts it in an `InvocationTargetException`, so throw its cause."
  ],
  "done_when": "All 6 tests in `TimingProxiesTest` pass, and `welcome` is still final."
 },
 "drill": {
  "title": "The two interceptors from memory",
  "minutes": 5,
  "prompt": "Close this page. Write two interceptors for Byte Buddy that print the name of the method. In the first one, the proxy is the object. In the second one, the proxy forwards. Then say what each of them prints for a method that calls another method on `this`.",
  "answer": {"lang": "java",
   "src": "public class OnTheObject {\n    @RuntimeType\n    public Object intercept(@Origin Method m, @SuperCall Callable<?> original) throws Exception {\n        System.out.println(m.getName());\n        return original.call();              // the body runs on the generated object: prints two names\n    }\n}\n\npublic class Forwarding {\n    private final Object target;\n    public Forwarding(Object target) { this.target = target; }\n\n    @RuntimeType\n    public Object intercept(@Origin Method m, @AllArguments Object[] args) throws Throwable {\n        System.out.println(m.getName());\n        try {\n            return m.invoke(target, args);   // the body runs on the target: prints one name\n        } catch (InvocationTargetException e) {\n            throw e.getCause();\n        }\n    }\n}",
   "alt": {"lang": "kotlin", "src": "class OnTheObject {\n    @RuntimeType\n    fun intercept(@Origin m: Method, @SuperCall original: Callable<*>): Any? {\n        println(m.name)\n        return original.call()               // the body runs on the generated object: prints two names\n    }\n}\n\nclass Forwarding(private val target: Any) {\n    @RuntimeType\n    fun intercept(@Origin m: Method, @AllArguments args: Array<Any?>): Any? {\n        println(m.name)\n        try {\n            return m.invoke(target, *args)   // the body runs on the target: prints one name\n        } catch (e: InvocationTargetException) {\n            throw e.cause!!\n        }\n    }\n}"}}
 },
 "recap": [
  "A generated subclass stands in for a class with no interface. Its overrides call your interceptor, and the interceptor runs the original body.",
  "A final, private or static method has no override, so the interceptor does not see it. No error tells you. Kotlin classes and methods are final until you open them.",
  "When the proxy is the object, a call on `this` goes through the interceptor. When the proxy forwards, the call stays in the target.",
  "A proxy that forwards is a second object with empty fields. A final method runs there, and finds `null`.",
  "Spring forwards. A `@Transactional` method works only for a call that comes through the proxy, so call it from another bean.",
  "Quarkus makes the bean from a generated subclass at build time, so a call on `this` goes through the interceptors."
 ],
 "quiz": [
  {"q": "A Spring Boot application has `class TicketService implements Tickets`, with a `@Transactional` method. The proxy settings are the default ones. What does Spring Boot put in front of the bean?",
   "options": ["A JDK proxy for the interface `Tickets`", "A generated subclass of `TicketService`", "Nothing, because an agent changes the class", "A class that the build step wrote"], "answer": 1,
   "why": "Spring Framework alone uses a JDK proxy for a class with an interface. Spring Boot sets the proxies for classes as the default, until `spring.aop.proxy-target-class` is `false`. The two kinds forward, so the rule for a call on `this` is the same."},
  {"q": "A Kotlin service is `@Service open class Bookings(val repo: SeatRepository)`, and its method `@Transactional fun book(seat: String)` has no `open`. The build has no `kotlin-spring`. What occurs when a controller calls `book`?",
   "options": ["It runs in a transaction, as in Java", "The application stops when it starts", "It runs on the proxy, with no transaction", "It runs on the target, with no transaction"], "answer": 2,
   "why": "The class is open, so Spring can make the subclass. The method is final, so there is no override to forward the call. The inherited body runs on the proxy object, and `repo` is `null` there. `OwnFieldsDemoKt` shows this case."},
  {"q": "You move a class from Spring to Quarkus. `bookAll` calls `this.book(seat)`, and only `book` has `@Transactional`. A caller books three seats with `bookAll`. How many transactions does each framework start?",
   "options": ["Spring 0, Quarkus 3", "Spring 3, Quarkus 3", "Spring 1, Quarkus 1", "Spring 3, Quarkus 0"], "answer": 0,
   "why": "The Spring proxy sees only `bookAll`, which has no annotation. In Quarkus, the bean is the generated subclass, so each `this.book` goes through the interceptor. The Quarkus guide calls this self-interception."},
  {"q": "An interceptor of Byte Buddy sees `run`, and it does not see `check`, which `run` calls on `this`. The proxy is made with `@SuperCall`. What is the most probable cause?",
   "options": ["`check` has a parameter of the type `String`", "`@SuperCall` runs the body on a second object", "`check` is slow, and the JIT compiler removed it", "`check` is final, so it has no override"], "answer": 3,
   "why": "With `@SuperCall`, the body runs on the generated object, so a call on `this` finds the override when there is one. Here there is none. `final` and `private` are the usual reasons, and in Kotlin a missing `open`."},
  {"q": "You call `Proxy.newProxyInstance(loader, new Class<?>[]{BoxOffice.class}, handler)`, and `BoxOffice` is a normal open class. What occurs?",
   "options": ["The JDK makes a subclass of `BoxOffice`", "`IllegalArgumentException`: it is not an interface", "Only the public methods reach the handler", "`ClassCastException` when you use the result"], "answer": 1,
   "why": "The generated class of the JDK already extends `java.lang.reflect.Proxy`, so it can only implement interfaces. For a class, a library such as Byte Buddy must make a subclass. `ProxyRulesDemo` prints this message.",
   "from": "cls-04"}
 ],
 "flashcards": [
  {"front": "Which methods does a generated subclass not take over?", "back": "Final, private and static methods, and methods that are visible only in the package. They run with no error."},
  {"front": "What does `@SuperCall` give to an interceptor?", "back": "An object that runs the original body on the generated object itself."},
  {"front": "When does an interceptor see a call on `this`?", "back": "When the proxy is the object. A proxy that forwards does not see it."},
  {"front": "Where does a final method of a forwarding proxy run?", "back": "On the proxy object, with the empty fields of the proxy."},
  {"front": "Why does `this.book()` start no transaction in Spring?", "back": "The Spring proxy forwards to a target, and the call on `this` stays in the target."},
  {"front": "What are `Foo_Subclass` and `Foo_ClientProxy` in Quarkus?", "back": "The first is the bean itself, with the interceptors. The second forwards to the bean of the current scope."},
  {"front": "What does the plugin `kotlin-spring` do?", "back": "It opens each class with a Spring annotation, and its members, so that Spring can make a subclass."}
 ],
 "terms": [
  {"term": "Subclass proxy", "plain": "A generated subclass that replaces methods, to do work around them. It needs no interface."},
  {"term": "Byte Buddy", "plain": "A library that makes and changes classes as the program runs."},
  {"term": "Interceptor", "plain": "An object whose method runs in place of another method, and decides when the original runs."},
  {"term": "Accessor", "plain": "A small generated method that calls the original body with `super`."},
  {"term": "CGLIB", "plain": "An older library that makes subclasses. Spring has its own copy of it."},
  {"term": "Bean", "plain": "An object that a framework makes and connects for you."},
  {"term": "Client proxy", "plain": "A generated class of Quarkus that forwards each call to the bean of the current scope."},
  {"term": "all-open", "plain": "A plugin of the Kotlin compiler that removes `final` from classes with a chosen annotation."}
 ],
 "explain_back": {
  "prompt": "A person on your team says: \"`@Transactional` is on the method, so the method has a transaction.\" Explain when this is true in Spring and in Quarkus, and what Kotlin adds.",
  "answer": "The annotation does nothing alone. A generated class must see the call. In Spring, this class is a proxy that forwards to a separate object. A call from another bean goes through it, and a call on `this` does not. In Quarkus, the bean itself is a generated subclass, so a call on `this` goes through the interceptor too. In both, the generated class needs a method that it can override, so a final method has no transaction. In Kotlin, each method is final until we open it. The plugin `kotlin-spring` does this for classes with a Spring annotation, and `javap -p` shows if it worked."
 },
 "deeper": {
  "minutes": 8,
  "body": "Byte Buddy can also change a class, and not only extend it. Run `RebaseDemo` (or `RebaseDemoKt`) from the `labs` folder:\n\n```bash\n" + run("RebaseDemo") + "\n```\n\nOn the test Mac:\n\n```text\nSubclass: extends StageClock, methods [now]\nRebase: extends Object, methods [now, now$original$p6rFlv0x]\nRedefine: extends Object, methods [now]\n```\n\nA rebase keeps the old body under a private name, so the new method can call it. A redefinition removes it. The demo gives each class a new name. To change a class under its own name, you must do it before the JVM loads the class, or use an agent. The lesson on agents does this.\n\nWhat is the price? `SubclassCostDemo` measures it. In three runs on the test Mac, the first subclass took 178 to 200 milliseconds, because the classes of Byte Buddy load too. The second one took 9 to 11.\n\nA call took 1.4 nanoseconds when the proxy is the object, and 4.6 to 4.8 when it forwards with `Method.invoke`. A direct call took 0.4.\n\nEntities of a database follow the same rules. Hibernate can give you a proxy in place of an entity, and read the data at the first call of a method. [Its documentation](" + HIB + ") asks for a class that is not final, with a constructor that has no parameters and is not private. In `equals`, it uses `instanceof` and not `getClass()`, because the class of a proxy is the generated one. None of this is measured on the test Mac."
 },
 "sources": [
  {"title": "Byte Buddy", "url": BB},
  {"title": "Spring Framework: Proxying mechanisms", "url": SPR},
  {"title": "Quarkus: CDI reference", "url": CDI},
  {"title": "BeanGenerator.java (Quarkus source)", "url": ARC},
  {"title": "kotlin-spring compiler plugin", "url": KSP}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/cls05_stage.py)
from cls05_stage import STAGE
L["stage"] = STAGE
save(L, 5.9)
