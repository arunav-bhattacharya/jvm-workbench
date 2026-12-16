"""Lesson cap4-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cap4-02.py

Each output and each number in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max, 12 cores,
macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in brief/retrofit/cap4-02.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure, sequence

UNIT = "l02"
SRC = "labs/container/src"
J, K = f"{SRC}/demo/java/workbench/container/{UNIT}/demo", f"{SRC}/demo/kotlin/workbench/container/{UNIT}/demo"
SOL = f"{SRC}/solution/kotlin/workbench/container/{UNIT}"
MACHINE = "the test Mac (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21)"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew -q :container:demo -Pmain=workbench.container.{UNIT}.demo.{cls} --offline"
def demo(name, first="java"):
    """A demo and its twin in the other language, read from the lab files."""
    j = {"lang": "java", "title": f"{name}.java", "src": read(f"{J}/{name}.java"), "run": run(name), "file": f"{J}/{name}.java"}
    k = {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{K}/{name}.kt"), "run": run(name + "Kt"), "file": f"{K}/{name}.kt"}
    return {**j, "alt": k} if first == "java" else {**k, "alt": j}
def cut(path, first, last, skip=0):
    """The lines of a file from the line that contains `first` to the next line that contains `last`, with no indent."""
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

def demo2(kt_name, java_name):
    """A Kotlin-first demo whose Java twin has another name."""
    return {"lang": "kotlin", "title": f"{kt_name}.kt", "src": read(f"{K}/{kt_name}.kt"), "run": run(kt_name + "Kt"), "file": f"{K}/{kt_name}.kt",
            "alt": {"lang": "java", "title": f"{java_name}.java", "src": read(f"{J}/{java_name}.java"), "run": run(java_name), "file": f"{J}/{java_name}.java"}}

# ------------------------------------------------------------------ part 1 (the video belongs here: index 0)
S0 = """Write the extra work one time, in an interceptor. It runs around a method call, and it decides when the real method runs.

The box office calls the booking service of the city, and sometimes no answer comes. So the theatre wants two things for each booking call: a record of the time, and a new try after a timeout. Inside the method, this looks so:

""" + pair("""public String reserve(String seat, long priceCents) {
    long t0 = System.nanoTime();
    try {
        for (int attempt = 1; ; attempt++) {
            try { return remote.reserve(seat, priceCents); }        // the one line of real work
            catch (BookingUnavailableException e) { if (attempt == 3) throw e; }
        }
    } finally {
        timings.record("reserve", System.nanoTime() - t0);
    }
}""", """fun reserve(seat: String, priceCents: Long): String {
    val t0 = System.nanoTime()
    try {
        var attempt = 1
        while (true) {
            try { return remote.reserve(seat, priceCents) }         // the one line of real work
            catch (e: BookingUnavailableException) { if (attempt++ == 3) throw e }
        }
    } finally {
        timings.record("reserve", System.nanoTime() - t0)
    }
}""") + """

One line does the work. The other lines go again into `confirm`, `cancel` and each new method. An interceptor has these lines one time, for all methods. This is the timer of the lab:

""" + pair("""public Object intercept(Invocation inv) {
    long start = clock.getAsLong();
    boolean failed = true;
    try {
        Object result = inv.proceed();         // pass the call on
        failed = false;
        return result;
    } finally {
        log.record(inv.getName(), clock.getAsLong() - start, failed);
    }
}""", cut(f"{SOL}/Interceptors.kt", "override fun intercept", "log.record") + "\n    }\n}") + """

`Invocation` has the name of the method, its arguments, and `proceed()`. This one method passes the call on. The `finally` block also runs after an exception, so failed calls are in the log too.

Many interceptors make a chain. `proceed()` calls the next interceptor, and after the last one it calls the real method. A retry is a loop that calls `proceed()` again after a failure.

The order of the chain changes what the timer sees. `ChainDemo` sends one call that fails two times. Each try takes 10 ms on a clock that the demo moves by hand:

```text
timed, retry:   1 entry:   30 ms, failed=false
retry, timed:   3 entries: 10 ms, failed=true; 10 ms, failed=true; 10 ms, failed=false
```

Both logs are correct. The lab has the timer outside, because the customer waits for all three tries.

You say what you want with a label on the method: `@Timed` or `@Retry(attempts = 3)`. These labels do nothing. The container reads them at its start and makes the chain. Now it must put the chain in front of the real object. The next parts show the two ways.

Next action: run the box below, and count the entries in each log."""
L0 = ("One call that needs three tries, with the two orders of the interceptors. Timer outside: the timer passes the call to the retry, the retry makes three tries, and the log has one entry of 30 ms. "
      "Timer inside: the retry calls the timer three times, and the log has three entries of 10 ms.")
def d0(outside):
    def draw(s, x, y):
        if outside:
            s.card(x + 90, y, 140, 34, "timer", "acc")
            s.line(x + 160, y + 38, x + 160, y + 56, "ln", True)
            s.card(x + 90, y + 62, 140, 34, "retry", "sky")
        else:
            s.card(x + 90, y, 140, 34, "retry", "sky")
        for i in range(3):
            cx = x + 56 + i * 104
            if outside:
                s.line(x + 160 + (i - 1) * 40, y + 100, cx, y + 118, "ln", True)
            else:
                s.line(x + 160 + (i - 1) * 40, y + 38, cx, y + 56, "ln", True)
                s.card(cx - 46, y + 62, 92, 34, "timer", "stone")
                s.line(cx, y + 100, cx, y + 118, "ln", True)
            s.card(cx - 46, y + 124, 92, 34, f"try {i + 1}", "mint" if i == 2 else "peach")
        s.text(x + 160, y + 182, "log: 1 entry of 30 ms" if outside else "log: 3 entries of 10 ms", "lbl")
    return draw
A0, B0 = ("Timer outside", d0(True)), ("Timer inside", d0(False))
FIG0 = figure("The order of the chain decides what the timer sees", "One call that fails two times. The tries 1 and 2 fail, and try 3 works.",
              compare(L0, 188, A0, B0), compare(L0, 188, A0, B0, wide=False), "From `ChainDemo` on the test Mac. The clock of the demo moves 10 ms in each try.")

# ------------------------------------------------------------------ part 2
S1 = """If a component has an interface, put a JDK proxy in front of it. Its handler must answer four kinds of method in four ways.

`Proxy.newProxyInstance` makes a class that implements the interface and sends each call to one `InvocationHandler`. The container first builds the real object, the target. The handler then keeps the target and the chains. This is the full handler of the lab:

""" + pair("""public Object invoke(Object proxy, Method method, Object[] args) throws Throwable {
    Object[] a = args == null ? new Object[0] : args;
    if (method.getDeclaringClass() == Object.class) {                      // 1. answer for the proxy itself
        return switch (method.getName()) {
            case "equals" -> proxy == a[0];
            case "hashCode" -> System.identityHashCode(proxy);
            default -> "Proxy[" + target + "]";
        };
    }
    if (method.isDefault()) return InvocationHandler.invokeDefault(proxy, method, a);   // 2. this = the proxy
    return new Invocation(nameOf(method), a, chains.getOrDefault(method, List.of()),    // 3. the chain
            () -> callTarget(method, a)).proceed();                        // 4. callTarget takes off the wrapper
}""", """override fun invoke(proxy: Any, method: Method, args: Array<Any?>?): Any? {
    val a = args ?: emptyArray()
    if (method.declaringClass == Any::class.java) {                        // 1. answer for the proxy itself
        return when (method.name) {
            "equals" -> proxy === a[0]
            "hashCode" -> System.identityHashCode(proxy)
            else -> "Proxy[$target]"
        }
    }
    if (method.isDefault) return InvocationHandler.invokeDefault(proxy, method, *a)     // 2. this = the proxy
    return Invocation(nameOf(method), a, chains[method].orEmpty()) {                    // 3. the chain
        callTarget(method, a)                                              // 4. callTarget takes off the wrapper
    }.proceed()
}""") + """

1. `equals`, `hashCode` and `toString` come to the handler too. Answer them for the proxy.
2. A default method runs with `invokeDefault`. Then `this` is the proxy, and the calls inside it come back to the handler. The last part shows why you need this.
3. All other methods go through their chain.
4. At the end of the chain, `method.invoke` calls the target. It puts each exception into an `InvocationTargetException`. Throw the cause, so that the caller gets the real `BookingUnavailableException`.

What occurs without case 1? `ProxyIdentityDemo` compares the two handlers:

```text
container's handler  p.equals(p)=true  listeners.remove(p)=true  hashCode is identity=true
forward everything   p.equals(p)=false  listeners.remove(p)=false  hashCode is identity=false
```

The second handler asks the target: "are you this proxy?" The target says no. So a list that has the proxy cannot remove it, and no error tells you.

Next action: run the box below, and read the two lines."""
L1 = ("The call p.equals(p) with two handlers. The handler of the container compares the proxy with the argument, and answers true. "
      "The handler that forwards everything asks the target if the target is the proxy, and the answer is false.")
def d1(fwd):
    def draw(s, x, y):
        s.card(x + 80, y, 160, 34, "p.equals(p)", "sky")
        s.line(x + 160, y + 38, x + 160, y + 56, "ln", True)
        s.card(x + 80, y + 62, 160, 34, "handler", "stone")
        s.line(x + 160, y + 100, x + 160, y + 118, "ln", True)
        if fwd:
            s.card(x + 60, y + 124, 200, 34, "target: is p me?", "acc")
        else:
            s.card(x + 60, y + 124, 200, 34, "proxy == argument", "mint")
        s.text(x + 160, y + 182, "false" if fwd else "true", "lbl")
    return draw
A1, B1 = ("The container answers", d1(False)), ("Forward everything", d1(True))
FIG1 = figure("A handler that asks the target makes a proxy that is not equal to itself", "The way of one `equals` call, from the top to the bottom.",
              compare(L1, 188, A1, B1), compare(L1, 188, A1, B1, wide=False), "From `ProxyIdentityDemo` on the test Mac.")

# ------------------------------------------------------------------ part 3
S2 = """Ask the container for the interface, and put the labels on the interface. A JDK proxy knows nothing else.

`get(BookingClient.class)` gives you an object of the class `jdk.proxy2.$Proxy5`. The demo printed this name, and your number can be different. The class implements `BookingClient`. It is not a `FlakyBooking`, and it does not extend it. The two classes have only the interface in common.

From this come two surprises. The first one is the class that you ask for:

""" + pair("""BookingClient a = container.get(BookingClient.class);     // works: the proxy implements it
FlakyBooking b = container.get(FlakyBooking.class);       // stops: the proxy is not a FlakyBooking""",
 """val a = container.get(BookingClient::class.java)          // works: the proxy implements it
val b = container.get(FlakyBooking::class.java)           // stops: the proxy is not a FlakyBooking""") + """

The container of the lab stops with a message that tells you what to do:

```text
FlakyBooking is behind a JDK proxy that implements [BookingClient]; ask for one of those, not for the class
```

Without this check, you get a `ClassCastException` with the name `$Proxy5` in it, and you must guess the rest. The same is true for a constructor. A component that takes a `FlakyBooking` as a parameter cannot get one.

The second surprise is the place of the label. The handler gets the `Method` of the interface. A `@Timed` on the method of the class is a label on a different `Method`. Java does not copy the labels of a method from a class to its interface, or back. So the timer does not run, and nothing says why. The container of the lab refuses this at its start:

```text
TicketPrinter.print has its annotations on the class, but its JDK proxy only sees [Printer]: put them on the interface
```

One thing is easy here. The implementation can be a final class, because nobody extends it. A plain Kotlin class is final, and it works behind an interface with no change. A component with no interface is a different case.

The core of Spring has the same rule: a JDK proxy for a target with an interface, and a subclass for a target with none. Spring Boot can select subclasses for both. (Not measured on the test Mac. Source: the reference of the Spring Framework on proxies.)

Next action: find one `@Transactional` in your code, and look if it is on a class or on an interface."""
L2 = ("The types around a JDK proxy. BookingClient is an interface with the label @Timed. The class $Proxy5 implements it, and the class FlakyBooking implements it. "
      "The proxy has a reference to the FlakyBooking object, its target. Between the two classes there is no extends relation.")
def types(wide):
    s = Svg(700, 190, L2) if wide else Svg(340, 190, L2)
    w = 700 if wide else 340
    bw, lx = (220, 60) if wide else (138, 8)
    rx = w - lx - bw
    s.card(w / 2 - 110, 8, 220, 52, "BookingClient", "sky", sub="interface, with @Timed")
    s.line(lx + bw / 2, 126, w / 2 - 60, 66, "ln", True), s.line(rx + bw / 2, 126, w / 2 + 60, 66, "ln", True)
    s.text(lx + bw / 2 - 4, 100, "implements", "cap sm", "middle") if wide else None
    s.text(rx + bw / 2 + 4, 100, "implements", "cap sm", "middle") if wide else None
    s.card(lx, 132, bw, 48, "$Proxy5", "acc", sub="you get this one")
    s.card(rx, 132, bw, 48, "FlakyBooking", "mint", sub="the target")
    s.line(lx + bw + 4, 156, rx - 6, 156, "ln-r", True)
    if wide:
        s.text(w / 2, 148, "calls", "cap sm")
    return s.svg()
FIG2 = figure("The proxy and the target have only the interface in common", "A solid arrow means \"implements\". The dashed arrow is a call from the handler.",
              types(True), types(False), "From `ProxyIdentityDemo` on the test Mac. The number in `$Proxy5` can be different on your machine.")

# ------------------------------------------------------------------ part 4
S3 = """If a component has no interface, make a subclass of it. The subclass is the component, so a call on `this` goes through the interceptors too.

`ShowCloser` closes the box office after the last show. It has no interface, so a JDK proxy cannot stand in for it. The container lets Byte Buddy write a subclass:

""" + pair("""Class<?> type = new ByteBuddy()
        .subclass(component)                                              // copies the public constructors
        .method(isAnnotatedWith(Timed.class).or(isAnnotatedWith(Retry.class)))
        .intercept(MethodDelegation.to(new SubclassBridge(chains)))       // runs the chain, then super.method()
        .make()
        .load(component.getClassLoader())
        .getLoaded();""", """val type = ByteBuddy()
    .subclass(component)                                                  // copies the public constructors
    .method(isAnnotatedWith<MethodDescription>(Timed::class.java).or(isAnnotatedWith(Retry::class.java)))
    .intercept(MethodDelegation.to(SubclassBridge(chains)))               // runs the chain, then super.method()
    .make()
    .load(component.classLoader)
    .loaded""") + """

The container then calls the constructor of the subclass with the usual parameters. There is one object, and no second object behind it. Each labelled method has an override, and the override runs the chain. At the end of the chain is the original method, through `super`.

Now think of a method that calls another method of the same object. This is a self-call:

""" + pair(jv("SelfCallDemo", "public void close() { CLOSE.incrementAndGet(); this.verify(); }", "}").replace("CLOSE.incrementAndGet(); ", ""), kt("SelfCallDemo", "open fun close()", "}").replace("Counts.close++; ", "")) + """

In the subclass, `this` is the subclass. So `this.verify()` calls the override, and its chain runs. With a JDK proxy, `this` is the target. The call stays in the target, and the proxy does not see it.

`SelfCallDemo` has both, with `@Timed` and `@Retry(attempts = 3)` on `close` and on `verify`. First, `verify` works:

```text
  subclass   close ran 1 times, verify ran 1 times, returned, timed [Closer.verify, Closer.close]
  JDK proxy  close ran 1 times, verify ran 1 times, returned, timed [Desk.close]
```

Then `verify` always fails:

```text
  subclass   close ran 3 times, verify ran 9 times, ...
  JDK proxy  close ran 3 times, verify ran 3 times, ...
```

In the subclass, each of the three tries of `close` starts three tries of `verify`. So nested retries multiply: 3 x 3 is 9. Put `@Retry` on one method of such a pair, and not on both.

Next action: run the box below, and explain the 9 to yourself."""
L3 = ("The same self-call with two kinds of proxy. Subclass: there is one object. close calls this.verify, the override of verify runs the chain, and verify runs 9 times. "
      "JDK proxy: the proxy is in front of the target. close in the target calls verify in the target, the chain does not run, and verify runs 3 times.")
def d3(sub):
    def draw(s, x, y):
        if sub:
            s.rect(x + 10, y, 300, 150, "card ghost")
            s.text(x + 160, y + 18, "one object: the subclass", "cap sm")
            s.card(x + 24, y + 30, 128, 34, "@Retry", "butter"), s.card(x + 168, y + 30, 128, 34, "@Retry", "acc")
            s.card(x + 24, y + 102, 128, 34, "close()", "sky"), s.card(x + 168, y + 102, 128, 34, "verify()", "sky")
            s.line(x + 88, y + 68, x + 88, y + 96, "ln", True), s.line(x + 232, y + 68, x + 232, y + 96, "ln", True)
            s.line(x + 152, y + 104, x + 180, y + 70, "ln", True)
            s.text(x + 160, y + 176, "verify runs 9 times", "lbl")
        else:
            s.card(x + 24, y + 30, 128, 34, "@Retry", "butter")
            s.text(x + 24, y + 18, "proxy", "cap sm", "start")
            s.rect(x + 10, y + 82, 300, 68, "card ghost")
            s.line(x + 88, y + 68, x + 88, y + 98, "ln", True)
            s.card(x + 24, y + 104, 112, 34, "close()", "sky"), s.card(x + 184, y + 104, 112, 34, "verify()", "sky")
            s.line(x + 140, y + 121, x + 178, y + 121, "ln", True)
            s.text(x + 220, y + 97, "target", "cap sm")
            s.text(x + 160, y + 176, "verify runs 3 times", "lbl")
    return draw
A3, B3 = ("Subclass", d3(True)), ("JDK proxy", d3(False))
FIG3 = figure("In a subclass, the self-call goes through the chain", "`close()` calls `this.verify()`. Both methods have `@Retry(attempts = 3)`, and `verify` always fails.",
              compare(L3, 182, A3, B3), compare(L3, 182, A3, B3, wide=False), "From `SelfCallDemo` on the test Mac.")

# ------------------------------------------------------------------ part 5
S4 = """Open the class and the method in Kotlin, and let the container refuse all else at its start. A subclass can override only what is not final.

In Java, a class is open until you write `final`. In Kotlin, a class and its methods are final until you write `open`. `FinalClassDemo` has three Kotlin classes with the same `@Timed` method:

| Class | Class file | What Byte Buddy does | Is the call timed? |
|---|---|---|---|
| `class KFinalPrices` | final class, final method | stops with `Cannot subclass primitive, array or final types` | no object |
| `open class KHalfOpenPrices`, plain `fun` | open class, final method | makes a subclass with no override | no, and no error |
| `KOpenedPrices` with a plugin | open class, open method | makes a subclass with an override | yes |

The row in the middle is the dangerous one. I built `KHalfOpenPrices` without the check of the container, and called it one time:

```text
KHalfOpenPrices without the check: KHalfOpenPrices$ByteBuddy$VqdrHAAz, timed calls []
```

The object is a subclass, the call gives the correct fee, and the log is empty. So the container must look before it builds. `Interception.check` runs for each component at the start, and it refuses both classes:

```text
  refused: KFinalPrices is final, so no subclass can intercept it: make it open, or give it an interface
  refused: KHalfOpenPrices.feeCents is final, so no subclass can intercept it: make it open
```

A private method has the same problem: no subclass can override it. A final class with no label is correct. Nothing must intercept it, so the container builds it as it is.

You have three repairs:

1. Write `open` at the class and at each labelled method.
2. Use the all-open plugin of the Kotlin compiler. It opens each class that has an annotation of your choice, and all its methods.
3. Give the class an interface. Then it gets a JDK proxy, and final does no harm.

The build of this lab uses the plugin for `KOpenedPrices`:

```kotlin solo
plugins { kotlin("plugin.allopen") }
allOpen { annotation("workbench.container.l02.demo.OpenForProxies") }
```

The plugin `kotlin-spring` does the same for classes with an annotation of Spring. Quarkus removes `final` in its build when a proxy needs it. (Not measured on the test Mac. Sources: the Kotlin page on all-open, and the Quarkus CDI guide.)

Next action: run the box below, and find the empty list."""
L4 = ("One call on two subclasses. Open method: the call goes to the override, then to the chain with the timer, then to the original method. "
      "Final method: the subclass has no override, so the call goes directly to the original method, and the timer does not run.")
def d4(final):
    def draw(s, x, y):
        s.card(x + 70, y, 180, 34, "feeCents(12000)", "sky")
        if final:
            s.card(x + 70, y + 62, 180, 34, "no override", "acc")
            s.line(x + 50, y + 17, x + 50, y + 141, "ln"), s.line(x + 66, y + 17, x + 50, y + 17, "ln"), s.line(x + 50, y + 141, x + 64, y + 141, "ln", True)
        else:
            s.line(x + 160, y + 38, x + 160, y + 56, "ln", True)
            s.card(x + 70, y + 62, 180, 34, "override: timer", "butter")
            s.line(x + 160, y + 100, x + 160, y + 118, "ln", True)
        s.card(x + 70, y + 124, 180, 34, "original method", "mint")
        s.text(x + 160, y + 182, "log: empty, and no error" if final else "log: feeCents", "lbl")
    return draw
A4, B4 = ("Open method", d4(False)), ("Final method", d4(True))
FIG4 = figure("A final method goes around the timer, and nobody tells you", "The way of one call on a subclass from Byte Buddy.",
              compare(L4, 188, A4, B4), compare(L4, 188, A4, B4, wide=False), "From `FinalClassDemo.kt` on the test Mac: `KOpenedPrices` and `KHalfOpenPrices`.")

# ------------------------------------------------------------------ part 6
S5 = """Put `@Retry` on the smallest call that you can safely repeat. A retry repeats all that is in the method, also the part that worked.

A sale of a ticket needs two calls to the booking service. `reserve` holds the seat, and `confirm` makes a ticket from the hold. A default method of the interface does both:

""" + pair("""default String reserveAndConfirm(String seat, long priceCents) {
    return confirm(reserve(seat, priceCents));
}""", """fun reserveAndConfirm(seat: String, priceCents: Long): String = confirm(reserve(seat, priceCents))""") + """

The first `confirm` gets no answer. What does the booking service see? `RetryDemo` tries two handlers:

```text
container's proxy:  ticket-hold-C12, booking service saw [reserve, confirm (timed out), confirm]
retry the shell:    ticket-hold-C12, booking service saw [reserve, confirm (timed out), reserve, confirm]
```

Both gave a ticket to the customer. But the second one retried the full method, so the booking service got a second `reserve`. One customer, two holds.

The container does not do this, because of case 2 of its handler. `invokeDefault` runs the body with `this` as the proxy. So `reserve` and `confirm` each come back to the handler, and each has its own retry. Only `confirm` runs again.

The retry of the lab has three rules:

- It tries again only after an exception from its list. A timeout is in the list. A seat that does not exist is not.
- `attempts = 3` means three calls in all, and not three more.
- When it stops, it throws the original exception.

One question is still open. Can you repeat `confirm` safely? A timeout does not say that `confirm` failed. It says that you do not know. The booking service can have the ticket already.

So send an identifier with the call, and send the same one in each try. The service sees the identifier again, and does the work one time only. The name of this is an idempotency key. In our interface, the `holdId` can do this. The interceptor cannot check it. The person who writes `@Retry` must know it.

Next action: do the lab. You write the retry, the handler and the check."""
L5 = ("A retry of the full method. Your code calls reserveAndConfirm on the proxy. The proxy calls reserve, and gets a hold. It calls confirm, and gets a timeout. "
      "It starts the full method again: it calls reserve a second time, and then confirm, and gets a ticket.")
PA5 = [("Your code", "sky"), (("Retry of the method", "Retry"), "butter"), (("Booking service", "Service"), "mint")]
R5 = [("call", 0, 1, ("reserveAndConfirm", "sell C12")), ("call", 1, 2, "reserve"), ("reply", 2, 1, ("hold-C12", "hold")), ("call", 1, 2, "confirm"),
      ("reply", 2, 1, "timeout"), ("call*", 1, 2, ("reserve again", "reserve again")), ("reply", 2, 1, ("a second hold", "hold 2")), ("call", 1, 2, "confirm"), ("reply", 2, 1, ("ticket", "ticket")), ("reply", 1, 0, ("ticket", "ticket"))]
FIG5 = figure("A retry of the full method reserves two times", "The handler that retries `reserveAndConfirm` as one call. Time goes from the top to the bottom.",
              sequence(L5, PA5, R5), sequence(L5, PA5, R5, wide=False), "From `RetryDemo` on the test Mac: the line `retry the shell`.")

# ------------------------------------------------------------------ worked example and drill: compiled and run in scratch
DRILL_K = """class InterceptingHandler(
    private val target: Any,
    private val chains: Map<Method, List<Interceptor>>,
) : InvocationHandler {
    override fun invoke(proxy: Any, method: Method, args: Array<Any?>?): Any? {
        val a = args ?: emptyArray()
        if (method.declaringClass == Any::class.java) return when (method.name) {   // 1. for the proxy itself
            "equals" -> proxy === a[0]
            "hashCode" -> System.identityHashCode(proxy)
            else -> "Proxy[$target]"
        }
        if (method.isDefault) return InvocationHandler.invokeDefault(proxy, method, *a)   // 2. this = the proxy
        return Invocation(method.name, a, chains[method].orEmpty()) {               // 3. the chain
            try { method.invoke(target, *a) }
            catch (e: InvocationTargetException) { throw e.cause!! }                // 4. the real exception
        }.proceed()
    }
}"""
DRILL_J = """final class InterceptingHandler implements InvocationHandler {
    private final Object target;
    private final Map<Method, List<Interceptor>> chains;

    InterceptingHandler(Object target, Map<Method, List<Interceptor>> chains) {
        this.target = target;
        this.chains = chains;
    }

    @Override
    public Object invoke(Object proxy, Method method, Object[] args) throws Throwable {
        Object[] a = args == null ? new Object[0] : args;
        if (method.getDeclaringClass() == Object.class) {                    // 1. for the proxy itself
            return switch (method.getName()) {
                case "equals" -> proxy == a[0];
                case "hashCode" -> System.identityHashCode(proxy);
                default -> "Proxy[" + target + "]";
            };
        }
        if (method.isDefault()) return InvocationHandler.invokeDefault(proxy, method, a);   // 2. this = the proxy
        return new Invocation(method.getName(), a, chains.getOrDefault(method, List.of()), () -> {   // 3. the chain
            try { return method.invoke(target, a); }
            catch (InvocationTargetException e) { throw sneaky(e.getCause()); }   // 4. the real exception
        }).proceed();
    }

    // a Callable cannot declare Throwable, so this method throws it with no check of the compiler
    @SuppressWarnings("unchecked")
    private static <E extends Throwable> E sneaky(Throwable t) throws E { throw (E) t; }
}"""
W = [("""@Retention(RetentionPolicy.RUNTIME)
@Target(ElementType.METHOD)
public @interface Recorded {
}""", """@Retention(AnnotationRetention.RUNTIME)
@Target(AnnotationTarget.FUNCTION)
annotation class Recorded"""), ("""public final class RecordInterceptor implements Interceptor {
    private final List<String> record;

    public RecordInterceptor(List<String> record) { this.record = record; }

    @Override
    public Object intercept(Invocation inv) {
        record.add(inv.getName() + Arrays.toString(inv.getArgs()));   // write it down first
        return inv.proceed();                                        // then pass it on
    }
}""", """class RecordInterceptor(private val record: MutableList<String>) : Interceptor {
    override fun intercept(inv: Invocation): Any? {
        record += inv.name + inv.args.contentToString()              // write it down first
        return inv.proceed()                                         // then pass it on
    }
}"""), ("""List<Interceptor> chainFor(Method m) {
    List<Interceptor> chain = new ArrayList<>();
    if (m.isAnnotationPresent(Timed.class)) chain.add(new TimedInterceptor(log, clock));
    Retry r = m.getAnnotation(Retry.class);
    if (r != null) chain.add(new RetryInterceptor(r.attempts(), List.of(r.on())));
    if (m.isAnnotationPresent(Recorded.class)) chain.add(new RecordInterceptor(record));   // the last one: inside
    return chain;
}""", """fun chainFor(m: Method): List<Interceptor> = buildList {
    if (m.isAnnotationPresent(Timed::class.java)) add(TimedInterceptor(log, clock))
    m.getAnnotation(Retry::class.java)?.let { add(RetryInterceptor(it.attempts, it.on.map { k -> k.java })) }
    if (m.isAnnotationPresent(Recorded::class.java)) add(RecordInterceptor(record))     // the last one: inside
}""")]
wstep = lambda say, i: {"say": say, "code": W[i][0], "lang": "java", "alt_lang": "kotlin", "alt_code": W[i][1]}

# ------------------------------------------------------------------ the record
L = {
 "id": "cap4-02", "format": 2,
 "title": "Add interceptors with proxies",
 "minutes": 61,
 "goal": "By the end, you can add a timer and a retry to each component of the container with an annotation. You use a JDK proxy for a component with an interface, and a generated subclass for the others. You can also stop the program at its start when an annotation cannot work.",
 "before": [{"id": "cap4-01", "idea": "The container builds each component with its constructor, and checks the full graph at its start."},
            {"id": "cls-04", "idea": "A JDK proxy implements an interface and sends each call to one handler."},
            {"id": "cls-05", "idea": "A generated subclass overrides methods. It cannot override a final method."}],
 "warmup": {
  "q": "`close()` calls `this.verify()`. Both methods have `@Retry(attempts = 3)`, and `verify()` always fails. The container makes a subclass that intercepts both methods. How many times does the body of `verify()` run?",
  "options": ["3 times", "4 times", "6 times", "9 times"],
  "answer": 3,
  "why": "`SelfCallDemo` printed 9 on the test Mac. Each try of `close` starts three new tries of `verify`, so 3 x 3 = 9. The answer 3 is correct for a JDK proxy, where the call on `this` does not go through the handler."
 },
 "sections": [
  {"h": "Work around a call, written one time", "body": S0, "figure": FIG0,
   "refs": [{"title": "Jakarta Interceptors 2.2: InvocationContext.proceed", "url": "https://jakarta.ee/specifications/interceptors/2.2/jakarta-interceptors-spec-2.2", "kind": "docs"}],
   "try": {"title": "Change the order of two interceptors", "minutes": 3,
    "steps": ["Read `ChainDemo`. The call fails two times and then works. A third interceptor prints an arrow for each `proceed()`.",
              "For each order, guess the number of entries in the log and the time in each one.",
              "Run the command of the box from the `labs` folder, and compare.",
              "Change `new RetryInterceptor(3` to `new RetryInterceptor(2`, and run it again. Undo the change."],
    "code": demo("ChainDemo"),
    "expect": "Both orders print three arrows in and three arrows out. With the timer outside, the log has one entry: `nanos=30000000, failed=false`. With the timer inside, it has three entries of `10000000`, and two of them have `failed=true`. With two attempts, the program stops with `IllegalStateException: booking service timed out` after two tries."}},
  {"h": "A JDK proxy needs a handler with four cases", "body": S1, "figure": FIG1,
   "refs": [{"title": "InvocationHandler.invokeDefault (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/reflect/InvocationHandler.html", "kind": "docs"}],
   "try": {"title": "Is a proxy equal to itself?", "minutes": 3,
    "steps": ["Read `ProxyIdentityDemo`. It has the handler of the container, and a handler that forwards each method to the target.",
              "Guess the three values in each line.",
              "Run the command of the box, and compare. Then read the last two lines: they are the subject of the next part."],
    "code": demo("ProxyIdentityDemo"),
    "expect": "The handler of the container gives `true`, `true`, `true`. The other handler gives `false`, `false`, `false`. The last two lines are two messages of the container: ask for the interface, and put the annotations on the interface."}},
  {"h": "The proxy is not your class", "body": S2, "figure": FIG2,
   "refs": [{"title": "Proxying mechanisms (Spring Framework reference)", "url": "https://docs.spring.io/spring-framework/reference/core/aop/proxying.html", "kind": "docs"}]},
  {"h": "A subclass sees the calls on this", "body": S3, "figure": FIG3,
   "try": {"title": "Count a self-call", "minutes": 4,
    "steps": ["Read `SelfCallDemo`. `Closer` gets a subclass, and `DeskCloser` gets a JDK proxy.",
              "Guess the numbers for `verify` when it always fails.",
              "Run the command of the box, and compare.",
              "Remove `@Retry` from `Closer.verify`, and run it again. How many times does `verify` run now? Undo the change."],
    "code": demo("SelfCallDemo"),
    "expect": "When `verify` works, the subclass logs `verify` and then `close`, because the timer of `verify` ends first. The JDK proxy logs only `close`. When `verify` fails, it runs 9 times in the subclass and 3 times behind the JDK proxy. With one `@Retry` less, it runs 3 times in both."}},
  {"h": "A final method stays silent", "body": S4, "figure": FIG4,
   "refs": [{"title": "All-open compiler plugin (Kotlin documentation)", "url": "https://kotlinlang.org/docs/all-open-plugin.html", "kind": "docs"}],
   "try": {"title": "Find the class that fails with no error", "minutes": 4,
    "steps": ["Read `FinalClassDemo.kt`. Which of the three classes has the word `open`, and which one has an annotation of the build?",
              "Run the command of the box. Compare the values of `final=` with your answer.",
              "Run `javap -p container/build/classes/kotlin/demo/workbench/container/l02/demo/KHalfOpenPrices.class`. Find the word `final`."],
    "code": demo2("FinalClassDemo", "FinalClassDemoJava"),
    "expect": "The container refuses `KFinalPrices` and `KHalfOpenPrices`, and it accepts `KOpenedPrices`. The end of the name `KOpenedPrices$ByteBuddy$...` is different in each run. `KHalfOpenPrices` without the check gives an empty list. `javap` prints `public class` and `public final long feeCents(long)`. In the Java twin, `FinalPrices` has `feeCents final=false`, because a Java method is open by default."}},
  {"h": "Retry the smallest call", "body": S5, "figure": FIG5,
   "try": {"title": "Count the holds of one customer", "minutes": 3,
    "steps": ["Read `RetryDemo`. The first `confirm` gets a timeout. The second half retries each method as one call.",
              "Write the list of calls that the booking service sees in each half.",
              "Run the command of the box, and compare."],
    "code": demo("RetryDemo"),
    "expect": "Both halves give `ticket-hold-C12`. With the proxy of the container, the service sees `[reserve, confirm (timed out), confirm]`. With the other handler, it sees `reserve` two times. The container does not time `reserveAndConfirm`, because that method has no label."}}
 ],
 "analogy": "Picture an actor with a row of helpers at the stage door. A request for the actor comes to the first helper. This one writes down the time, says \"pass it on\", and writes down the time again when the answer comes. The second helper says \"pass it on\" too. If no answer comes, this one says it again.\n\nEach helper is an interceptor, \"pass it on\" is `proceed()`, and the row is the chain. The actor is the real method. A stand-in at the door is a JDK proxy: the helpers see only what comes through the door. When the actor talks to himself inside, they hear nothing. If an actor has no door, the costume department makes a costume with the helpers in it. This is the subclass, and it hears each word.\n\nThe picture breaks in one place. A person sees that the same customer comes back for the same seat. An interceptor sees nothing. It does what the annotation says, as many times as it says.",
 "in_your_world": "`@Transactional`, `@Cacheable` and `@Retry` in your framework are labels like these. For each one, ask two questions. Can a proxy reach the method: is it open, and not private? And does somebody call it through `this`?\n\nThe names are different, and the parts are the same. Jakarta has `@AroundInvoke` and `InvocationContext.proceed()`, and a number in `@Priority` gives the order: the smaller number is first. (Source: the specification of Jakarta Interceptors 2.2.)",
 "mistake": "The usual mistake is to add `@Retry` to the method that a user starts, such as \"sell a ticket\". It is easy to find, and it works in the demo. But it repeats all the calls in it.\n\nStart at the other end. List each remote call in the method, and write next to it what occurs when it runs two times. Put `@Retry` only on the ones where the answer is \"nothing\". Then look up the chain of calls, and make sure that no other method retries the same call.",
 "compare": {
  "title": "A component for a subclass, in Java and in Kotlin",
  "java": {"title": "ShowCloser.java", "src": """@Component
public class ShowCloser {                         // open until you write final
    private final ShowArchive archive;

    public ShowCloser(ShowArchive archive) {
        this.archive = archive;
    }

    @Timed
    public String close(String night) {
        verify(night);                            // a self-call: the subclass intercepts it
        archive.file(night);
        return "closed " + night;
    }

    @Timed
    public void verify(String night) {
        if (!night.startsWith("N-")) throw new IllegalStateException("bad night id " + night);
    }

    public final String hall() { return "Main hall"; }   // no label, so final does no harm
}"""},
  "kotlin": {"title": "ShowCloser.kt", "src": """@Component
open class ShowCloser(private val archive: ShowArchive) {   // final without open
    @Timed
    open fun close(night: String): String {       // final without open
        verify(night)                             // a self-call: the subclass intercepts it
        archive.file(night)
        return "closed $night"
    }

    @Timed
    open fun verify(night: String) = check(night.startsWith("N-")) { "bad night id $night" }

    fun hall(): String = "Main hall"              // no label, so final does no harm
}"""},
  "note": "The two languages have opposite defaults. In Java you write `final` to close a class. In Kotlin you write `open` to open it, at the class and at each method.\n\nFor a JDK proxy, nothing is different. A Kotlin interface is a normal interface of the JVM, and a function with a body is a default method. `invokeDefault` runs it."
 },
 "worked": {
  "title": "Add a third interceptor: @Recorded",
  "steps": [
   wstep("The theatre wants a list of each `cancel` call, with its arguments. First write the label. It needs the retention `RUNTIME`, or the container cannot see it.", 0),
   wstep("Write the interceptor. It writes the call down before it passes it on, so the list also has a call that fails. It catches no exception. That is the work of the retry.", 1),
   wstep("Select its place in the chain. Outside the retry, it writes one line for each customer. Inside, it writes one line for each try. The theatre wants each request that goes to the booking service, so put it inside.", 2),
   {"say": "Add `@Recorded` to `isIntercepted` too. Then the check of the container also refuses a final method with this label. Now test it with one timeout. A `cancel` that works in the second try gives two lines. One line means that the interceptor is outside the retry. No line means that no proxy reaches the method.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "Write the retry, the handler and the check",
  "minutes": 20,
  "files": [f"{SRC}/main/kotlin/workbench/container/l02/{f}.kt" for f in ("Interceptors", "InterceptingHandler", "Interception", "ShowCloser")],
  "run": "./gradlew :container:test --tests 'workbench.container.l02.*' --offline",
  "steps": [
   "Run the tests from the `labs` folder. Eleven of twelve fail. The Java files of `l02` are the finished container of the lesson before.",
   "Write `RetryInterceptor.intercept`. Still one test passes, because each container of the tests needs the check of step 4.",
   "Write `InterceptingHandler.invoke` with its four cases. `args` is `null` for a method with no parameters.",
   "In `Interception.check`, refuse a final class with labelled methods, and then a private or final labelled method. Now three tests pass.",
   "Read the message of the other tests: it is yours. Open `ShowCloser` and its two labelled methods. All twelve tests pass."
  ],
  "hints": [
   "In Kotlin, `Any::class.java` is `java.lang.Object`. `equals`, `hashCode` and `toString` have this class as `method.declaringClass`.",
   "If a test gets an `InvocationTargetException` or an `UndeclaredThrowableException`, throw `e.cause!!` after `method.invoke`.",
   "If the log has only `ShowCloser.close`, the method `verify` is still final. The word `open` at the class does not open its methods."
  ],
  "done_when": "All twelve tests in `InterceptionTest` pass, and `hall()` is still final."
 },
 "drill": {
  "title": "The handler with four cases, from memory",
  "minutes": 5,
  "prompt": "Close this page. Write an `InvocationHandler` for a target and a map from each `Method` to its interceptors. It answers the three methods of `Object` for the proxy, and runs default methods with `invokeDefault`. All others go through the chain, and the caller gets the real exception. Then compare. What changes if you put case 2 after case 3?",
  "answer": {"lang": "kotlin", "src": DRILL_K, "alt": {"lang": "java", "src": DRILL_J}}
 },
 "recap": [
  "An interceptor runs around a call, and `proceed()` passes the call on. With the timer outside the retry, the log has one entry for all tries.",
  "The handler of a JDK proxy has four cases: the methods of `Object`, default methods, the chain, and the real exception.",
  "A JDK proxy has only the interface of your class. Ask for the interface, and put the annotations on it.",
  "A subclass is the component itself, so it sees a call on `this`. Two nested retries of 3 made 9 calls.",
  "A final or private method has no override, and the timer stays silent. The container refuses it at the start.",
  "A retry repeats the full method. Put it on one small call, and send the same identifier in each try."
 ],
 "quiz": [
  {"q": "A handler has no case for default methods. It sends `reserveAndConfirm` to the target with `method.invoke`. `confirm` has `@Retry(attempts = 3)`, and its first call gets a timeout. What occurs?",
   "options": ["One `reserve` and two `confirm`, and the customer gets a ticket", "One `reserve` and one `confirm`, and the caller gets the timeout", "Two `reserve` and two `confirm`, and the customer gets a ticket", "The proxy throws an `IllegalArgumentException`"],
   "answer": 1,
   "why": "The body of the default method runs with `this` as the target. So `confirm` is a normal call in the target, and the handler does not see it. No retry runs, and the timeout goes to the caller.",
   "from": "cls-04"},
  {"q": "`open class Ushers { @Timed fun assign(seat: String) { ... } }` is Kotlin with no plugin. A container with no check makes a subclass with Byte Buddy. A caller runs `assign(\"C12\")`. What occurs?",
   "options": ["Byte Buddy stops with `Cannot subclass primitive, array or final types`", "The JVM stops with a `VerifyError`", "The timer writes one entry", "`assign` runs, and the log is empty"],
   "answer": 3,
   "why": "The class is open, so a subclass is possible. The method has no `open`, so it is final in the class file, and it gets no override. The demo printed `timed calls []` for such a class.",
   "from": "cls-05"},
  {"q": "The chain of a method is retry, then timer, then the method. The method fails one time and then works. Each try takes 50 ms. What is in the log of the timer?",
   "options": ["Two entries of 50 ms", "One entry of 100 ms", "One entry of 50 ms", "Two entries: 50 ms and 100 ms"],
   "answer": 0,
   "why": "The retry is outside, so it calls the timer again for each try. Each try gives its own entry, and the first one has `failed=true`. With the timer outside, there is one entry of 100 ms."},
  {"q": "`class CardPrinter : Printer` is a final Kotlin class. The interface `Printer` has `@Timed` on `print`. What does the container of the lab do?",
   "options": ["It refuses the class, because the class is final", "It makes a subclass with no override", "It makes a JDK proxy, and the timer works", "It builds the class with no timer"],
   "answer": 2,
   "why": "A component with an interface gets a JDK proxy. The proxy implements `Printer` and does not extend `CardPrinter`, so a final class is no problem. The label is on the interface, where the handler sees it."},
  {"q": "`confirm(holdId)` gets a timeout. What do you know about the ticket?",
   "options": ["The service did not make it", "The service made it, and the answer was late", "Nothing: the service made it or did not make it", "The service makes it later"],
   "answer": 2,
   "why": "A timeout says only that no answer came in time. The request or the answer can be lost. So a second `confirm` must have the same identifier, and the service must do the work one time only."}
 ],
 "flashcards": [
  {"front": "What does `proceed()` do?", "back": "It calls the next interceptor of the chain. After the last one, it calls the real method."},
  {"front": "The four cases of the handler, in order?", "back": "The methods of `Object` for the proxy itself; default methods with `invokeDefault`; the chain; the real exception in place of `InvocationTargetException`."},
  {"front": "Why can a container not give you a JDK proxy for `get(FlakyBooking.class)`?", "back": "The proxy class implements only the interface. It is not a `FlakyBooking`."},
  {"front": "A label on a method of the class, and a JDK proxy: does the interceptor run?", "back": "No. The handler gets the `Method` of the interface. Put the label there."},
  {"front": "`open class S { @Timed fun close() }` in Kotlin: does a subclass time `close`?", "back": "No, and no error tells you. The method is final, because it has no `open`."},
  {"front": "Two nested methods each have `@Retry(attempts = 3)`. How many calls can the inner one get?", "back": "9, if the interceptors see the inner call."},
  {"front": "When can you safely retry a remote call?", "back": "When a second call changes nothing more, for example because each try has the same identifier."}
 ],
 "terms": [
  {"term": "Interceptor", "plain": "Code that runs around a method call, such as a timer or a retry. You write it one time for many methods."},
  {"term": "Chain", "plain": "The interceptors of one method, in order. The last one calls the method."},
  {"term": "JDK proxy", "plain": "An object of a class that the JDK makes as the program runs. It implements interfaces, and sends each call to one handler."},
  {"term": "Target", "plain": "The real object behind a JDK proxy."},
  {"term": "Subclass proxy", "plain": "A generated subclass that overrides methods. It is the component itself."},
  {"term": "Self-call", "plain": "A call from an object to its own method, through `this`."},
  {"term": "all-open", "plain": "A plugin of the Kotlin compiler. It opens the classes that have a chosen annotation, and their methods."},
  {"term": "Idempotency key", "plain": "An identifier that is the same in each try of a request, so that the receiver does the work one time."}
 ],
 "explain_back": {
  "prompt": "A colleague asks: \"Why does the container use two kinds of proxy? It can always make a subclass.\" Say in your own words what each kind can do, and what it cannot do.",
  "answer": "A JDK proxy needs only an interface. It works for final classes, so for each plain Kotlin class, and it needs no library. But it is a second object in front of the target. You must ask for the interface, the annotations must be on the interface, and it does not see a call on `this`. A subclass is the component itself, so it sees a call on `this`, and you can ask for the class. But it can only override an open method of an open class. The container takes the JDK proxy when there is an interface, and the subclass when there is none. In both cases it checks at the start, and it refuses a label that cannot work."
 },
 "deeper": {
  "minutes": 4,
  "body": "Spring and Quarkus make different decisions with the same parts.\n\nA proxy of Spring stands in front of the bean, also when it is a subclass. So a call on `this` does not get the transaction, and the reference of Spring says so. Its first advice is to change the code, so that the call goes to another bean.\n\nIn Quarkus, an intercepted bean is the generated subclass itself, as in the fourth part. The CDI guide says that a call on `this` is intercepted, and that the CDI specification does not decide this. Quarkus makes these subclasses in the build, and not at the start.\n\n(Not measured on the test Mac. Sources: the reference of the Spring Framework on proxies, and the Quarkus CDI guide.)\n\nHow much does each kind cost for one call, and how much does it cost at the start? The lesson on a fast start of this capstone measures both."
 },
 "sources": [
  {"title": "InvocationHandler (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/reflect/InvocationHandler.html"},
  {"title": "Proxying mechanisms (Spring Framework reference)", "url": "https://docs.spring.io/spring-framework/reference/core/aop/proxying.html"},
  {"title": "All-open compiler plugin (Kotlin documentation)", "url": "https://kotlinlang.org/docs/all-open-plugin.html"},
  {"title": "Quarkus: Contexts and Dependency Injection", "url": "https://quarkus.io/guides/cdi-reference"},
  {"title": "Jakarta Interceptors 2.2", "url": "https://jakarta.ee/specifications/interceptors/2.2/jakarta-interceptors-spec-2.2"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/cap402_stage.py)
from cap402_stage import STAGE
L["stage"] = STAGE
if __name__ == "__main__":
    save(L, 6)
