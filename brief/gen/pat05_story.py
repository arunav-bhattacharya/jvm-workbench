#!/usr/bin/env python3
"""The story video of pat-05, "Decorator and Proxy": writes content/story/pat-05.json (rules: brief/STORY.md).

The plan:
- The place: your old town with its walls and gates, on market day.
- The people: Seth, a farmer with a cart, Hetty, who writes at a gate, and Edmund, the mayor.
- The stake: a sign promises Seth a toll of eight at most, and he pays eleven.
- The steps of the idea: a decorator adds one rule, and the order of the layers decides the price; a log inside or
  outside a retry; Kotlin writes the forwarding with by, and the inner object never calls you; a dynamic proxy sends
  each call of an interface to one handler; a call through this never passes the proxy (the five parts, in order).
- The first fix that fails: the gate with the limit is not the last gate (the cap inside); a new guard who learns the
  habits of the old guard (a subclass) counts each cart two times.
- The turn: each gate has one rule and its correct place; the next guard only asks the old one (by); one porter answers
  for all doors of the town hall (a dynamic proxy).
- The real thing: the UML class diagrams of Decorator and Proxy, FeeLayers, DecoratorStack, CountingSet and
  CountingMap, the invocation handler of RetryingProxyDemo, and RealStockroom.
- The cost or the limit: the compiler cannot check the order of the layers; a proxy of the JDK needs an interface, it
  repeats each method, and it never sees a call through this.
- The return: the gate with the limit is the last one, and Seth pays eight. In your code, look for the order of your
  layers and for each call that never passes the door.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from flat import uml  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]


def B(say, voice=None, **kw):
    b = {"say": say}
    if voice:
        b["voice"] = voice
    b.update(kw)
    return b


TOWN = ["seth", "gate", "hall"]
LOG = TOWN + ["het", "book"]
PORT = ["seth", "porter", "hall", "book"]

# the roles of Decorator: the component interface, the concrete component and the decorators around it
DECO = uml([
    {"id": "fee", "name": "Fee", "st": "interface", "x": 400, "y": 85, "methods": ["cents(km, grams): long"]},
    {"id": "perkm", "name": "PerKm", "st": "the center", "x": 100, "y": 330, "fields": ["perKm: long"], "methods": ["cents(km, grams)"]},
    {"id": "start", "name": "Start", "st": "decorator", "x": 300, "y": 330, "fields": ["inner: Fee", "start: long"], "methods": ["cents(km, grams)"]},
    {"id": "heavy", "name": "Heavy", "st": "decorator", "x": 500, "y": 330, "fields": ["inner: Fee", "extra: long"], "methods": ["cents(km, grams)"]},
    {"id": "cap", "name": "Cap", "st": "decorator", "x": 700, "y": 330, "fields": ["inner: Fee", "max: long"], "methods": ["cents(km, grams)"]},
], [
    {"id": "i0", "from": "perkm", "to": "fee", "kind": "implements"},
    {"id": "i1", "from": "start", "to": "fee", "kind": "implements"},
    {"id": "i2", "from": "heavy", "to": "fee", "kind": "implements"},
    {"id": "i3", "from": "cap", "to": "fee", "kind": "implements"},
], label="A UML class diagram of Decorator: PerKm, Start, Heavy and Cap implement the Fee interface; each decorator has "
         "a field inner of the type Fee.")

# the roles of Proxy: the caller, the interface, the proxy that the JVM makes, its handler, and the real object
PROXY = uml([
    {"id": "caller", "name": "Shop code", "st": "caller", "x": 110, "y": 85, "methods": ["line.book(...)"]},
    {"id": "iface", "name": "CourierLine", "st": "interface", "x": 440, "y": 85, "methods": ["book(address, grams): String"]},
    {"id": "proxy", "name": "$Proxy", "st": "made by the JVM", "x": 170, "y": 270, "methods": ["book(...): calls invoke"]},
    {"id": "target", "name": "BusyLine", "st": "the target", "x": 670, "y": 270, "methods": ["book(...): busy, busy, ok"]},
    {"id": "handler", "name": "InvocationHandler", "st": "interface", "x": 420, "y": 405, "methods": ["invoke(proxy, method, args)"]},
], [
    {"id": "use", "from": "caller", "to": "iface", "kind": "uses"},
    {"id": "ip", "from": "proxy", "to": "iface", "kind": "implements"},
    {"id": "it", "from": "target", "to": "iface", "kind": "implements"},
    {"id": "hh", "from": "proxy", "to": "handler", "kind": "has", "label": "each call"},
    {"id": "inv", "from": "handler", "to": "target", "kind": "uses", "label": "method.invoke"},
], label="A UML class diagram of Proxy: the shop code uses CourierLine; a proxy class from the JVM and BusyLine implement "
         "it; the proxy sends each call to an InvocationHandler, which calls the target.")

STORY = {
    "slug": "pat-05", "lesson": "pat-05", "section": 0,
    "title": "Gates around a town hall: Decorator and Proxy",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric old town. A farmer with a cart stands in front of a gate in a wall. Behind the gate is the town hall with three towers.",
    "legend": [["a cart or a question", "req"], ["an answer", "back"], ["a busy door", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186]}, "right": {"wide": [196, -186]}, "low": {"wide": [0, 196]}},
    "things": {
        "seth": {"kind": "FarmCart", "at": [-13, 0], "name": "Seth", "tag": "over", "opts": {"shirt": "orange", "skin": "light", "hair": "#a5632f", "load": 3}},
        "gate": {"kind": "CastleGate", "at": [0, 0], "name": "Gate", "opts": {"sign": "toll", "shirt": "purple", "skin": "mid"}},
        "hall": {"kind": "Castle", "at": [13, 0], "name": "Town hall"},
        "het": {"kind": "Visitor", "at": [0, 13], "name": "Hetty", "tag": "over", "opts": {"shirt": "green", "skin": "deep", "hair": "#2a211b", "bun": True}},
        "book": {"kind": "Ledger", "at": [0, -13], "name": "Book"},
        "porter": {"kind": "ServiceDesk", "at": [0, 0], "name": "Porter", "opts": {"sign": "ask me", "clerk": True}},
    },
    "links": {
        "sg": ["seth", "gate"], "gh": ["gate", "hall"], "gn": ["gate", "het"], "gb": ["gate", "book"],
        "sp": ["seth", "porter"], "ph": ["porter", "hall"], "pb": ["porter", "book"],
    },
    "steps": [
        # ---- part 0: a decorator adds one rule
        {"part": 0, "title": "Seth reads eight at most, and pays eleven",
         "chips": ["Market day in your old town", "One gate, one rule", "A promise that breaks"],
         "show": TOWN,
         "beats": [
             B("It is market day in your old town. Seth brings his cart to the town hall, through the gates in the walls.",
               mark=["seth"], move=[["sg", "req", 0], ["gh", "req", 1300]]),
             B("Each gate has one toll rule. One gate takes a toll for the distance, and one gate takes more for a heavy cart.",
               mark=["gate"]),
             B("One gate has a sign: eight at most. Seth reads the sign, and he is happy.",
               mark=["gate"], set={"gate": {"sign": "8.00"}}, notes=[["right", "8.00 at most", "plain"]]),
             B("At the end, he pays eleven. The gate for heavy carts comes after the gate with the limit.",
               mark=["seth"], set={"gate": {"sign": "heavy", "m": "#8fc07a"}}, move=[["sg", "kill", 0]],
               notes=[["left", "Seth pays 11.00", "danger"]]),
             B("Each gate did its job correctly. So what went wrong?", mark=["gate"]),
         ]},
        {"part": 0, "title": "Decorator: the same interface, and one rule each",
         "chips": ["The roles of Decorator", "`implements Fee`", "A field `inner: Fee`"],
         "flat": {"svg": DECO},
         "beats": [
             B("In the code, the toll is a delivery fee. Here are the roles of Decorator in a class diagram."),
             B("The interface `Fee` has one method: the cents for a distance and a weight.",
               "The interface Fee has one method: the cents for a distance and a weight.", hi=["fee"]),
             B("`PerKm` is the center. It takes fifty cents for each kilometer, and it has no fee in it.",
               "Per K M is the center. It takes fifty cents for each kilometer, and it has no fee in it.", hi=["perkm", "i0"]),
             B("Each other class is a decorator. It is a `Fee`, and it also has a `Fee` in its field `inner`.",
               "Each other class is a decorator. It is a Fee, and it also has a Fee in its field inner.",
               hi=["start", "heavy", "cap", "i1", "i2", "i3"]),
             B("A decorator asks the object in it first, and then it does its own small job. It adds one rule.",
               hi=["heavy"]),
             B("Think of gift paper. The paper goes around the parcel, and a parcel in paper is still a parcel.",
               hi=["fee"]),
             B("So the caller cannot see how many layers there are. Start adds two, heavy adds three, and cap stops at eight.",
               hi=["start", "heavy", "cap"]),
         ]},
        {"part": 0, "title": "The outer layer decides last",
         "chips": ["`FeeLayers`", "Cap outside, cap inside", "No compiler finds the order"],
         "show": TOWN,
         "set": {"gate": {"sign": "8.00"}},
         "code": {"title": "FeeLayers.java, and its output", "lines": [
             "new Cap(new Heavy(new Start(",
             "  new PerKm(50), 200), 300), 800)",
             "new Heavy(new Cap(new Start(",
             "  new PerKm(50), 200), 800), 300)",
             "cap outside, 12 kg, 20 km:",
             "  [1000, 1200, 1500, 800]",
             "cap inside, 12 kg, 20 km:",
             "  [1000, 1200, 800, 1100]"]},
         "beats": [
             B("The demo sends a parcel of twelve kilograms over twenty kilometers through two chains.",
               mark=["seth"], line=[0, 1, 2, 3]),
             B("The same four rules are in each chain, and only the place of the cap is different. Make a guess: do they give the same price?",
               mark=["gate"], line=[0, 2]),
             B("Read each line from the left: the object in the center answers first.", mark=["gate"], line=[4, 5]),
             B("With the cap outside, the price goes to ten, twelve, fifteen, and then the cap makes eight.",
               mark=["gate"], line=[0, 1, 5], set={"gate": {"sign": "8.00", "m": "#f0796d"}}, notes=[["right", "cap outside: 800", "mint"]]),
             B("With the cap inside, the cap makes eight from twelve. Then the rule for heavy parcels adds three.",
               mark=["seth"], line=[2, 3, 7], notes=[["left", "cap inside: 1100", "danger"]]),
             B("Both chains compile, and no compiler can find this error. The order of the layers is a part of the behavior, so write a test for it.",
               mark=["gate"]),
         ]},
        # ---- part 1: inside or outside
        {"part": 1, "title": "Hetty writes three knocks, or one cart",
         "chips": ["A log and a retry", "Inside: each attempt", "Outside: one call"],
         "show": LOG,
         "code": {"title": "Output of DecoratorStack", "lines": [
             "Retrying(Logging(line)): BB-1250,",
             "                         log lines: 3",
             "Logging(Retrying(line)): BB-1250,",
             "                         log lines: 1"]},
         "beats": [
             B("Hetty stands at a gate and writes each knock into a book. The door of the town hall is slow today.",
               mark=["het"], move=[["gb", "req", 0]]),
             B("The guard knocks two times, and nobody opens. At the third knock, the door opens.",
               mark=["hall"], set={"hall": {"busy": True}}, move=[["gh", "kill", 0], ["gh", "kill", 900], ["gh", "req", 1800]]),
             B("Hetty stood behind the guard, so her book has three lines for one cart.",
               mark=["book"], line=[0, 1], notes=[["left", "behind the guard: 3 lines", "plain"]]),
             B("In front of the guard, she writes only one line. Both books are correct, and they answer two questions.",
               mark=["het"], line=[2, 3], notes=[["left", "behind the guard: 3 lines", "plain"], ["right", "in front: 1 line", "plain"]]),
             B("In the code, Hetty is a log decorator, and the guard is a retry decorator.", mark=["gate"]),
         ]},
        {"part": 1, "title": "An inner log sees each attempt",
         "chips": ["`Logging(Retrying(line))`", "Two questions, two orders", "`java.io` streams"],
         "flat": {"code": {"title": "DecoratorStack.java, and its output", "lines": [
             "record Logging(Booker inner, List<String> log)",
             "    implements Booker {",
             "  public String book(int grams) {",
             "    log.add(\"book \" + grams);",
             "    return inner.book(grams);",
             "  }",
             "}",
             "",
             "Retrying(Logging(line)): BB-1250, log lines: 3",
             "Logging(Retrying(line)): BB-1250, log lines: 1",
             "",
             "new DataOutputStream(new BufferedOutputStream(",
             "    new GZIPOutputStream(file)))"]}},
         "beats": [
             B("`Logging` writes one line for each call that it sees, and then it passes the call on.",
               "Logging writes one line for each call that it sees, and then it passes the call on.", line=[3, 4]),
             B("`Retrying` tries three times at most. The line of the courier is busy two times, and then it books.",
               "Retrying tries three times at most. The line of the courier is busy two times, and then it books.",
               line=[8]),
             B("The caller got the same reference in both orders. The log is different: three lines, or one line.", line=[8, 9]),
             B("To count the orders of the shop, put the log outside. To count the busy answers of the line, put the log inside.",
               line=[9]),
             B("The JDK has the same plan in `java.io`. Each layer is an output stream, and it has an output stream in it.",
               "The J D K has the same plan in java dot I O. Each layer is an output stream, and it has an output stream in it.",
               line=[11, 12]),
             B("One layer writes typed values, one collects bytes, and one makes them smaller.", line=[11, 12]),
         ]},
        # ---- part 2: by, and the inner object never calls you
        {"part": 2, "title": "The new guard learns the old habits",
         "chips": ["A count of carts", "A subclass: `added=6`", "With `by`: `added=3`"],
         "show": TOWN + ["book"],
         "code": {"title": "Output, three items, one addAll", "lines": [
             "Java, extends HashSet:  added=6",
             "Kotlin, by inner:       added=3"]},
         "beats": [
             B("Now the book counts the carts. The old guard retires, and a new guard comes.", mark=["gate"]),
             B("The new guard learns all the habits of the old guard. The old guard called each cart of a group by name.",
               mark=["gate"]),
             B("So the new guard counts the group of three, and then each cart again. The book says six.",
               mark=["book"], move=[["gb", "req", 0], ["gb", "req", 600], ["gb", "req", 1200]],
               line=[0], notes=[["left", "3 carts, count 6", "danger"]]),
             B("The next guard does not learn the habits. He only asks the old guard for each job, and he counts alone.",
               mark=["gate"], move=[["gh", "req", 0]], line=[1], notes=[["right", "3 carts, count 3", "mint"]]),
             B("In the code, the first guard is a subclass. The second guard is a decorator with `by` of Kotlin.",
               "In the code, the first guard is a subclass. The second guard is a decorator with by of Kotlin.", mark=["gate"]),
         ]},
        {"part": 2, "title": "With by, the inner object never calls you",
         "chips": ["`MutableSet<E> by inner`", "`HashSet.addAll` calls `add`", "`putAll` goes around you"],
         "flat": {"code": {"title": "CountingMapDemo.kt, and the Java twin", "lines": [
             "class CountingSet<E>(private val inner: MutableSet<E>",
             "    = HashSet()) : MutableSet<E> by inner {",
             "  override fun add(element: E): Boolean {",
             "    added++; return inner.add(element) }",
             "  override fun addAll(elements: Collection<E>): Boolean {",
             "    added += elements.size; return inner.addAll(elements) }",
             "}",
             "// Java: class CountingSet<E> extends HashSet<E>",
             "",
             "Kotlin, by inner:   added=3",
             "Java, a subclass:   added=6",
             "CountingMap, only put:  puts=1, size=3"]}},
         "beats": [
             B("A mutable set has many methods, and most of them only pass a call on. Forwarding is the name for that work.",
               line=[1]),
             B("In Kotlin, write `by inner`, and the compiler writes each forwarding method. You override only the methods that must do more.",
               "In Kotlin, write by inner, and the compiler writes each forwarding method. You override only the methods that must do more.",
               line=[1, 2, 4]),
             B("Add three items with one call of `addAll`. Kotlin printed three, and Java printed six.",
               "Add three items with one call of add all. Kotlin printed three, and Java printed six.", line=[9, 10]),
             B("In Java, `HashSet.addAll` calls `add` for each item, and that `add` is your override. So you count each item two times.",
               "In Java, hash set add all calls add for each item, and that add is your override. So you count each item two times.",
               line=[7, 10]),
             B("With `by`, the inner object calls its own `add`. It does not know your class.",
               "With by, the inner object calls its own add. It does not know your class.", line=[5]),
             B("The same rule has a cost. `CountingMap` overrides only `put`, so `putAll` went to the inner map, and the count missed two entries.",
               "The same rule has a cost. Counting map overrides only put, so put all went to the inner map, and the count missed two entries.",
               line=[11]),
             B("With a subclass, your number depends on the code of the parent. With `by`, it depends only on your class.",
               "With a subclass, your number depends on the code of the parent. With by, it depends only on your class.",
               line=[0, 7]),
         ]},
        # ---- part 3: one handler for each method
        {"part": 3, "title": "One porter answers for all doors",
         "chips": ["Many doors, one porter", "He knocks again", "One question from Seth"],
         "show": PORT,
         "code": {"title": "Output of RetryingProxyDemo", "lines": [
             "book -> BB-1250 after 3 target calls",
             "proxy class: true"]},
         "beats": [
             B("The town hall has many doors. Does each door need its own guard?", mark=["hall"]),
             B("No. You put one porter in front of the town hall, and all questions go to him.",
               mark=["porter"], move=[["sp", "req", 0]]),
             B("The line of the mayor, Edmund, is busy two times. The porter knocks again, and Seth asks only one time.",
               mark=["porter"], set={"hall": {"busy": True}},
               move=[["sp", "req", 0], ["ph", "kill", 700], ["ph", "kill", 1400], ["ph", "req", 2100], ["sp", "back", 2900, "back"]],
               line=[0], notes=[["left", "1 call outside, 3 inside", "mint"]]),
             B("In the code, the porter is a proxy. A proxy stands in front of an object and decides if and when a call goes on.",
               mark=["porter"], notes=[["right", "the porter is a proxy", "sand"]]),
             B("If the mayor says no, the porter gives Seth the words of the mayor, and not the envelope around them.",
               mark=["seth"], move=[["ph", "kill", 0, "back"], ["sp", "kill", 1300, "back"]]),
         ]},
        {"part": 3, "title": "Proxy: the JVM makes it, you write the handler",
         "chips": ["The roles of Proxy", "`Proxy.newProxyInstance`", "`InvocationHandler`"],
         "flat": {"svg": PROXY},
         "beats": [
             B("Here are the roles of a dynamic proxy in a class diagram."),
             B("The caller knows only the interface, `CourierLine`.", "The caller knows only the interface, courier line.",
               hi=["caller", "use", "iface"]),
             B("The target is the real object. Its line is busy two times, and then it books.", hi=["target", "it"]),
             B("`Proxy.newProxyInstance` makes a class that implements the interface, while the program runs.",
               "Proxy new proxy instance makes a class that implements the interface, while the program runs.",
               hi=["proxy", "ip"]),
             B("Each call on that class comes to one method: `invoke` of the invocation handler. You write only the handler.",
               "Each call on that class comes to one method: invoke of the invocation handler. You write only the handler.",
               hi=["handler", "hh"]),
             B("The handler calls the real object with `method.invoke`. It can call it again, or not at all.",
               "The handler calls the real object with method dot invoke. It can call it again, or not at all.",
               hi=["inv", "target"]),
         ]},
        {"part": 3, "title": "Give the caller the real exception",
         "chips": ["`InvocationTargetException`", "`getCause()`", "A second attempt of an order"],
         "flat": {"code": {"title": "RetryingProxyDemo.java, and its output", "lines": [
             "InvocationHandler handler = (proxy, method, args) -> {",
             "  Throwable last = null;",
             "  for (int i = 1; i <= maxAttempts; i++) {",
             "    try {",
             "      return method.invoke(target, args);",
             "    } catch (InvocationTargetException e) {",
             "      last = e.getCause();         // unwrap",
             "    }",
             "  }",
             "  throw last;",
             "};",
             "book -> BB-1250 after 3 target calls",
             "with last = e:  UndeclaredThrowableException",
             "  <- InvocationTargetException <- line busy"]}},
         "beats": [
             B("The handler tries the target three times at most. The caller made one call, and the target got three calls.",
               line=[2, 4, 11]),
             B("The important line is in the `catch`. `method.invoke` puts each exception of the target in an invocation target exception.",
               "The important line is in the catch. Method dot invoke puts each exception of the target in an invocation target exception.",
               line=[5]),
             B("Take the real exception out with `getCause`.", "Take the real exception out with get cause.", line=[6]),
             B("If you throw the wrapper, the caller gets two wrappers around line busy. No catch of the real exception works now.",
               line=[12, 13]),
             B("A proxy of the JDK needs an interface. For a class, it stops with an illegal argument exception.",
               "A proxy of the J D K needs an interface. For a class, it stops with an illegal argument exception.", line=[0]),
             B("And the handler repeats each method. A second attempt of an order can be a second order: rye bread, rye bread.",
               line=[2]),
         ]},
        # ---- part 4: the calls that a proxy never sees
        {"part": 4, "title": "The mayor walks through the inner door",
         "chips": ["`this.pick(first)`", "A call inside the object", "A rule that does not run"],
         "show": PORT,
         "code": {"title": "RetryingProxyDemo.java", "lines": [
             "public void pick(String item) { }",
             "public void pickBoth(String first,",
             "                     String second) {",
             "  pick(first); pick(second);  // this",
             "}",
             "",
             "calls the proxy saw: [pickBoth]"]},
         "beats": [
             B("Edmund needs two papers from the next room. He walks through the door between the rooms.",
               mark=["hall"], set={"hall": {"open": True}}),
             B("The porter sits outside, so he writes nothing. Three things occurred, and the book of the porter has one line.",
               mark=["book"], move=[["pb", "req", 0]], notes=[["left", "3 ran, proxy saw 1", "danger"]]),
             B("In the code, the stockroom has two methods, and `pickBoth` calls `pick` two times.",
               "In the code, the stockroom has two methods, and pick both calls pick two times.", mark=["hall"], line=[1, 3]),
             B("The shop called `pickBoth` on the proxy. The proxy saw one name.",
               "The shop called pick both on the proxy. The proxy saw one name.", mark=["porter"], line=[6]),
             B("`pick(first)` is short for `this.pick(first)`, and `this` is the real stockroom. Such a call is self-invocation.",
               "Pick of first is short for this dot pick of first, and this is the real stockroom. Such a call is self-invocation.",
               mark=["hall"], line=[3]),
             B("It is the same for the retry: an inner call that fails gets no second attempt.", mark=["hall"], line=[3]),
         ]},
        {"part": 4, "title": "Each call that matters goes through the porter",
         "chips": ["Two repairs", "Spring `@Transactional`", "Decorator or proxy?"],
         "show": PORT,
         "beats": [
             B("The porter is not broken. He is a different object, and he gets only the calls that somebody makes on him.",
               mark=["porter"]),
             B("First repair: Seth asks for each paper himself, through the porter. Then the proxy saw pick, pick.",
               mark=["seth"], move=[["sp", "req", 0], ["sp", "req", 900]], notes=[["right", "2 calls outside: [pick, pick]", "mint"]]),
             B("Second repair: put `pick` in its own class, and put a proxy in front of that class too.",
               "Second repair: put pick in its own class, and put a proxy in front of that class too.", mark=["hall"]),
             B("Spring uses such a proxy for `@Transactional`. Its documentation says that self-invocation goes around the advice.",
               "Spring uses such a proxy for transactional. Its documentation says that self-invocation goes around the advice.",
               mark=["porter"]),
             B("A decorator and a proxy have the same structure, and a different purpose. A decorator adds behavior, and a proxy controls the access.",
               mark=["porter"]),
         ]},
        {"part": 4, "title": "The limit is last, and Seth pays eight",
         "chips": ["Test the order of the layers", "`by` for the forwarding", "No call around the door"],
         "show": TOWN,
         "set": {"gate": {"sign": "8.00", "m": "#f0796d"}},
         "beats": [
             B("Next market day, the gate with the limit is the last gate. Seth pays eight, as the sign says.",
               mark=["seth"], move=[["sg", "req", 0], ["gh", "req", 1300]], notes=[["right", "Seth pays 8.00", "mint"]]),
             B("A decorator has the same interface as the object in it. It adds one rule, and the outer layer decides last.",
               mark=["gate"]),
             B("In Kotlin, `by` writes the forwarding. A proxy sends each call of an interface to one handler.",
               "In Kotlin, by writes the forwarding. A proxy sends each call of an interface to one handler.", mark=["hall"]),
             B("In your code, test the order of your layers. Then look for each call through `this` that must pass the door.",
               "In your code, test the order of your layers. Then look for each call through this that must pass the door.",
               mark=["gate"], notes=[["left", "the order tested?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/pat-05.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
