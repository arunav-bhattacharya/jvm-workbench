#!/usr/bin/env python3
"""The story video of cls-04, "Dynamic proxies with java.lang.reflect.Proxy": writes content/story/cls-04.json
(rules: brief/STORY.md).

The plan:
- The place: your film studio, on the morning of the big scene at noon.
- The people: Dexter the star (the target), Lenny at the gate with the same scarf and glasses (the proxy), and the
  director (the caller). The rule that Lenny follows for each request is the handler.
- The stake: Dexter cannot learn his text, because each minute somebody needs an answer from him. A double at the
  gate helps, until he gives the wrong answers about himself, hides bad news in two envelopes, and orders two taxis.
- The steps of the idea: Proxy writes a class that you can write by hand (HandProxy, a sequence diagram of one call,
  newProxyInstance); the generated class has one Method field for each method; equals, hashCode and toString reach
  the handler; an exception can get two wrappers; in a default method the handler decides what this is (a sequence
  diagram of invokeDefault); retry the calls inside a default method, and not the method; one class for each list of
  interfaces, and a few nanoseconds a call (the seven parts of the lesson, in order).
- The first fix that fails: a handler that forwards each call with m.invoke(target, args): the proxy is not equal to
  itself, the exception comes in two wrappers, and the morning round goes past the gate.
- The turn: a handler with four cases in order: Object methods, default methods with invokeDefault, the work and the
  call of the target, and unwrap the exception.
- The real thing: HandProxy, newProxyInstance and HandProxyDemo, ProxyAnatomy, the bytecode of the generated
  costumes, ObjectMethodsDemo, WrapperDemo, @Throws, Scenes and DefaultMethodsDemo, RetryDemo, ProxyCostDemo.
- The cost or the limit: interfaces only; invokeDefault ignores an override in the target; a retry of the full method
  holds a second seat; the first proxy class costs about one millisecond.
- The return: at noon, Dexter says his text with no mistake. In your code, look for the object in front of your own
  object, and for what it passes on with no thought.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from flat import seq  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]


def B(say, voice=None, **kw):
    b = {"say": say}
    if voice:
        b["voice"] = voice
    b.update(kw)
    return b


CALL = seq(["caller", "$Proxy0", "handler", "target"], [
    {"from": "caller", "to": "$Proxy0", "label": "costumes(\"Hamlet\")"},
    {"from": "$Proxy0", "to": "handler", "label": "invoke(proxy, m3, args)"},
    {"from": "handler", "to": "handler", "label": "your rule"},
    {"from": "handler", "to": "target", "label": "m.invoke(target, args)"},
    {"from": "target", "to": "handler", "label": "3", "kind": "reply"},
    {"from": "handler", "to": "$Proxy0", "label": "Integer 3", "kind": "reply"},
    {"from": "$Proxy0", "to": "caller", "label": "int 3", "kind": "reply"},
], label="A sequence diagram: the caller calls costumes on the proxy. The proxy calls invoke on the handler with the "
         "Method m3 and the arguments. The handler applies its rule and calls the target. The answer 3 goes back as an "
         "Integer, and the proxy gives the caller an int.")

DEFAULT = seq(["caller", "proxy", "handler", "target"], [
    {"from": "caller", "to": "proxy", "label": "total(a, b)"},
    {"from": "proxy", "to": "handler", "label": "invoke: total"},
    {"from": "handler", "to": "proxy", "label": "invokeDefault: the body", "kind": "async"},
    {"from": "proxy", "to": "handler", "label": "invoke: minutes(a)"},
    {"from": "handler", "to": "target", "label": "minutes(a)"},
    {"from": "proxy", "to": "handler", "label": "invoke: minutes(b)"},
    {"from": "handler", "to": "target", "label": "minutes(b)"},
    {"from": "handler", "to": "caller", "label": "total=120", "kind": "reply"},
], label="A sequence diagram: the caller calls total on the proxy. The handler runs the body with invokeDefault, so "
         "this is the proxy. The two calls of minutes come back to the handler one by one, and it sends each to the "
         "target. The total 120 goes to the caller.")

BASE = ["camera", "lenny", "dexter", "director"]

STORY = {
    "slug": "cls-04", "lesson": "cls-04", "section": 0,
    "title": "A double at the gate: how a dynamic proxy handles each call",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric film studio. Lenny, with a gold scarf and dark glasses, stands behind the counter of the gate. "
           "Dexter, who looks the same, is at the side. A film camera and the director are near.",
    "legend": [["a request", "req"], ["an answer", "back"], ["a letter", "heavy"], ["a thing that goes wrong", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-190, -186]}, "right": {"wide": [190, -186]},
        "low": {"wide": [0, 196]},
    },
    "things": {
        "camera": {"kind": "FilmCamera", "at": [-13, 0], "name": "Big scene", "tag": "over"},
        "lenny": {"kind": "StarDesk", "at": [0, 0], "name": "Lenny"},
        "dexter": {"kind": "MovieStar", "at": [13, 0], "name": "Dexter"},
        "director": {"kind": "Visitor", "at": [0, 13], "name": "Director", "tag": "over",
                     "opts": {"shirt": "green", "skin": "light", "hair": "#8d8790", "glasses": True, "face": "left"}},
        "log": {"kind": "LogBook", "at": [0, -13], "name": "Notebook", "opts": {"label": "log"}},
        "cards": {"kind": "TagDrawer", "at": [0, -13], "name": "Lenny's cards"},
        "list": {"kind": "NameList", "at": [0, -13], "name": "Guard's list", "opts": {"lines": 5}},
        "mail": {"kind": "LetterTray", "at": [0, -13], "name": "Letter", "opts": {"letters": 1}},
        "day": {"kind": "Form", "at": [0, -13], "name": "Morning round", "opts": {"rows": [{}, {}]}},
        "taxi": {"kind": "Taxi", "at": [1, -12], "name": "Taxi", "opts": {"n": 1, "wait": True}},
        "watch": {"kind": "Stopwatch", "at": [0, -13], "name": "Time", "opts": {"value": 0.08}},
    },
    "links": {
        "cl": ["camera", "lenny", {"variant": "dashed"}], "dl": ["director", "lenny"], "ld": ["lenny", "dexter"],
        "ol": ["log", "lenny"], "kl": ["cards", "lenny"], "nl": ["list", "lenny"], "ml": ["mail", "lenny", {"variant": "dashed"}],
        "yl": ["day", "lenny"], "tl": ["taxi", "lenny"], "wl": ["watch", "lenny", {"variant": "dashed"}],
    },
    "steps": [
        # ---- part 0: Proxy writes a class that you can write by hand
        {"part": 0, "title": "A double stands at the gate for Dexter",
         "chips": ["The big scene at noon", "Each request goes past Lenny", "Nobody sees a difference"],
         "show": BASE + ["log"],
         "beats": [
             B("The big scene of your film is at noon. But Dexter cannot learn his text, because each minute somebody needs an answer.",
               mark=["dexter"], notes=[["right", "no time for the text", "danger"]]),
             B("So you put Lenny at the gate, with the same scarf and the same glasses. Nobody sees a difference.",
               mark=["lenny"]),
             B("The director asks a question. Lenny writes it into his notebook, and then he passes it on.",
               mark=["log"], move=[["dl", "req", 0], ["ol", "req", 900], ["ld", "req", 1800], ["ld", "back", 3000, "back"]],
               notes=[["left", "each request in the notebook", "plain"]]),
         ]},
        {"part": 0, "title": "A proxy by hand sends each call onward",
         "chips": ["`HandProxy implements Wardrobe`", "`InvocationHandler.invoke`", "An `int` becomes an `Integer`"],
         "show": BASE + ["log"],
         "code": {"title": "HandProxy.java", "lines": [
             "public int costumes(String role) {",
             "  try {",
             "    return (Integer) h.invoke(this,",
             "        COSTUMES, new Object[]{role});",
             "  } catch (RuntimeException | Error e) {",
             "    throw e;",
             "  } catch (Throwable t) {",
             "  throw new UndeclaredThrowableException(t);"]},
         "beats": [
             B("In the code, the show program asks the wardrobe for the number of costumes of a role. It uses an interface with one method.",
               mark=["camera"], line=[0]),
             B("The proxy is the object in front, and Lenny is the proxy. The target is the real object behind it: Dexter.",
               mark=["lenny", "dexter"], notes=[["low", "Lenny: proxy, Dexter: target", "sand"]]),
             B("The handler is your rule for each call. It is an object with one method: invoke, with the proxy, the method and the arguments.",
               mark=["log"], line=[2, 3], notes=[["left", "the rule: the handler", "sand"]]),
             B("A `Method` object says which method the caller used. The arguments are in an array of objects, so an `int` becomes an `Integer`.",
               "A method object says which method the caller used. The arguments are in an array of objects, so an int becomes an Integer.",
               mark=["log"], line=[3]),
             B("That change is boxing. An unchecked exception passes with no change, and a checked one goes into a wrapper.",
               mark=["lenny"], line=[4, 5, 6, 7]),
         ]},
        {"part": 0, "title": "One call, one invoke of your handler",
         "chips": ["`costumes(\"Hamlet\")`", "`invoke(proxy, m3, args)`", "Box, then unbox"],
         "flat": {"svg": CALL},
         "beats": [
             B("Here is the path of one call. The caller asks the proxy for the costumes of Hamlet.",
               n=1, hi=["m0"]),
             B("The proxy knows nothing about costumes. It calls `invoke` on the handler, with the `Method` object and the arguments.",
               "The proxy knows nothing about costumes. It calls invoke on the handler, with the method object and the arguments.",
               n=2, hi=["m1", "p:handler"]),
             B("The handler does its rule, for example a line in the log. Then it calls the target through reflection.",
               n=4, hi=["m2", "m3"]),
             B("The target answers three. It goes back as an `Integer`, and the proxy gives the caller a plain `int`.",
               "The target answers three. It goes back as an Integer, and the proxy gives the caller a plain int.",
               n=7, hi=["m4", "m5", "m6"]),
         ]},
        {"part": 0, "title": "The JDK writes the same class for you",
         "chips": ["`Proxy.newProxyInstance`", "`jdk.proxy1.$Proxy0`", "Interfaces only"],
         "show": BASE + ["log"],
         "code": {"title": "HandProxyDemo", "lines": [
             "Proxy.newProxyInstance(loader,",
             "    new Class<?>[]{Wardrobe.class}, h)",
             "",
             "HandProxyDemo$HandProxy",
             "  handler: costumes[Hamlet]  answer: 3",
             "jdk.proxy1.$Proxy0",
             "  handler: costumes[Hamlet]  answer: 3"]},
         "beats": [
             B("By hand, this is the same work for each method of each interface. `Proxy.newProxyInstance` does it as your program runs.",
               "By hand, this is the same work for each method of each interface. Proxy dot new proxy instance does it as your program runs.",
               mark=["lenny"], line=[0, 1]),
             B("It takes a class loader, a list of interfaces and a handler. The demo gives one handler to both proxies.",
               mark=["log"], line=[0, 1]),
             B("Can the handler see a difference? No, both print the same line, and the answer three.",
               mark=["log"], line=[3, 4, 5, 6]),
             B("The second class has no source file, and no class file in your build folder. The JVM has no secret hook for calls.",
               "The second class has no source file, and no class file in your build folder. The J V M has no secret hook for calls.",
               mark=["lenny"], line=[5], notes=[["right", "no secret hook", "sand"]]),
             B("The limit is hard: the list accepts interfaces only. For a class, you get: is not an interface.",
               mark=["dexter"], notes=[["left", "interfaces only", "danger"]]),
         ]},
        # ---- part 1: the generated class has one field for each method
        {"part": 1, "title": "Lenny's case has one card for each question",
         "chips": ["`ProxyAnatomy`", "`final`, `extends Proxy`", "Do not rely on the name"],
         "show": BASE + ["cards"],
         "code": {"title": "Output of ProxyAnatomy", "lines": [
             "class   public final jdk.proxy1.$Proxy0",
             "extends java.lang.reflect.Proxy",
             "module  jdk.proxy1, hidden: false",
             "fields  [m0, m1, m2, m3, m4]",
             "methods [costumes, dressed, equals,",
             "         hashCode, proxyClassLookup,",
             "         toString]"]},
         "beats": [
             B("The director thinks that it is magic. But Lenny shows her his case: one card for each question that Dexter knows.",
               mark=["cards"], move=[["kl", "req", 300]], notes=[["left", "one card for each question", "plain"]]),
             B("In the code, ask the class of the proxy what it is. You find a normal class.",
               mark=["lenny"], line=[0]),
             B("The documentation promises four facts. The class is final, it extends `Proxy`, it implements your interfaces in order, and its name starts with dollar proxy.",
               "The documentation promises four facts. The class is final, it extends Proxy, it implements your interfaces in order, and its name starts with dollar proxy.",
               mark=["lenny"], line=[0, 1]),
             B("The module and the number are details of this JDK, so do not rely on them.",
               "The module and the number are details of this J D K, so do not rely on them.",
               mark=["lenny"], line=[2]),
             B("The five fields hold `Method` objects, and the static initializer looks them up one time. They are the cards.",
               "The five fields hold method objects, and the static initializer looks them up one time. They are the cards.",
               mark=["cards"], line=[3], notes=[["right", "a field: a card", "sand"]]),
             B("`m0` to `m2` are `hashCode`, `equals` and `toString`. `m3` and `m4` are the methods of your interface.",
               "M zero to m two are hash code, equals and to string. M three and m four are the methods of your interface.",
               mark=["cards"], line=[3, 4, 5, 6]),
         ]},
        {"part": 1, "title": "The generated method does four jobs",
         "chips": ["`checkcast Integer`", "`intValue`", "`null` or a `String` from the handler"],
         "flat": {"code": {"title": "javap -c: the generated costumes, short names", "lines": [
             " 0: aload_0",
             " 1: getfield        h          the handler",
             " 4: aload_0                    argument 1: the proxy",
             " 5: getstatic       m3         argument 2: the Method",
             " 9: anewarray       Object     argument 3: the role",
             "16: invokeinterface InvocationHandler.invoke",
             "21: checkcast       Integer",
             "24: invokevirtual   Integer.intValue",
             "27: ireturn",
             "28: athrow          Error and RuntimeException: no change",
             "29: new             UndeclaredThrowableException"]}},
         "beats": [
             B("Here is the generated `costumes`. It takes the handler, and gives it the proxy, the card `m3`, and an array with the role.",
               "Here is the generated costumes. It takes the handler, and gives it the proxy, the card m three, and an array with the role.",
               line=[1, 2, 3, 4]),
             B("It calls `invoke`. Then it casts the answer to `Integer`, and unpacks the `int`.",
               "It calls invoke. Then it casts the answer to Integer, and unpacks the int.", line=[5, 6, 7, 8]),
             B("At the end, it passes an unchecked exception, and wraps each other one. You wrote the same four jobs by hand.",
               line=[9, 10]),
             B("Two jobs explain errors that you can meet. When the handler gives `null` for an `int`, instruction twenty-four throws a `NullPointerException`.",
               "Two jobs explain errors that you can meet. When the handler gives null for an int, instruction twenty-four throws a null pointer exception.",
               line=[7]),
             B("When it gives a `String`, instruction twenty-one throws a `ClassCastException`. The stack trace names dollar proxy zero, and the mistake is in your handler.",
               "When it gives a String, instruction twenty-one throws a class cast exception. The stack trace names dollar proxy zero, and the mistake is in your handler.",
               line=[6]),
         ]},
        # ---- part 2: equals, hashCode and toString reach your handler too
        {"part": 2, "title": "Are you Lenny? Dexter answers no",
         "chips": ["`m.invoke(target, args)` for all", "`p.equals(p)`: false", "The list keeps the proxy"],
         "show": BASE + ["list"],
         "code": {"title": "Output of ObjectMethodsDemo", "lines": [
             "handler saw [costumes, toString,",
             "             hashCode, equals]",
             "",
             "p.equals(p): false",
             "listeners.remove(p) after add(p):",
             "  false, size still 1",
             "HashSet.contains(p): true"]},
         "beats": [
             B("At lunch, the guard checks his list of all people in the studio. He asks Lenny: are you the man on my list?",
               mark=["list"], move=[["nl", "req", 300]]),
             B("Lenny passes each question on. So Dexter answers, and he says no.",
               mark=["dexter"], move=[["ld", "req", 0], ["ld", "kill", 1200, "back"]], notes=[["right", "the wrong man answers", "danger"]]),
             B("So the guard cannot take Lenny off the list, and Lenny cannot go home.", mark=["list"]),
             B("In the code, the handler saw four calls: your method, and `toString`, `hashCode` and `equals`. `getClass` is final, so it never comes.",
               "In the code, the handler saw four calls: your method, and to string, hash code and equals. Get class is final, so it never comes.",
               mark=["lenny"], line=[0, 1]),
             B("The short handler sends each call to the target. Then the proxy is not equal to itself.",
               mark=["dexter"], line=[3], notes=[["left", "p.equals(p): false", "danger"]]),
             B("A list puts the proxy in, and then cannot remove it. A hash set works only because it compares the references first.",
               mark=["list"], line=[4, 5, 6]),
         ]},
        {"part": 2, "title": "The proxy answers the three questions itself",
         "chips": ["`getDeclaringClass() == Object.class`", "`identityHashCode`", "`args` is `null`"],
         "show": BASE + ["list"],
         "code": {"title": "The first case of the handler", "lines": [
             "if (m.getDeclaringClass() == Object.class)",
             "  return switch (m.getName()) {",
             "    case \"equals\" -> proxy == args[0];",
             "    case \"hashCode\" ->",
             "        System.identityHashCode(proxy);",
             "    default -> \"FakeDesk\" + ...;",
             "  };",
             "// Kotlin: args ?: emptyArray()"]},
         "beats": [
             B("Now Lenny says his own name. In the code, the first case of the handler is for the methods of `Object`.",
               "Now Lenny says his own name. In the code, the first case of the handler is for the methods of Object.",
               mark=["lenny"], line=[0], notes=[["right", "Lenny answers for himself", "mint"]]),
             B("For `equals`, the proxy compares the references. For `hashCode`, it gives its identity hash code.",
               "For equals, the proxy compares the references. For hash code, it gives its identity hash code.",
               mark=["lenny"], line=[2, 3, 4]),
             B("The test of the declaring class is safe. The documentation says it: the `Method` object belongs to `Object`, even when your interface declares `equals` again.",
               "The test of the declaring class is safe. The documentation says it: the method object belongs to Object, even when your interface declares equals again.",
               mark=["lenny"], line=[0]),
             B("Must two proxies with one target be equal? Then compare the two targets, by a decision and not by accident.",
               mark=["dexter"]),
             B("One more trap: for a method with no parameters, `args` is `null`. In Kotlin, write `args ?: emptyArray()`.",
               "One more trap: for a method with no parameters, args is null. In Kotlin, write args, or else an empty array.",
               mark=["lenny"], line=[7], notes=[["left", "args can be null", "plain"]]),
         ]},
        # ---- part 3: an exception can get two wrappers
        {"part": 3, "title": "The bad news sits in two envelopes",
         "chips": ["`WrapperDemo`", "`InvocationTargetException`", "`catch (IOException e)` misses"],
         "show": BASE + ["mail"],
         "code": {"title": "Output of WrapperDemo", "lines": [
             "1. no unwrapping, fetch",
             "  UndeclaredThrowableException",
             "  InvocationTargetException",
             "  IOException",
             "2. getCause, fetch",
             "  IOException",
             "3. count, which declares nothing",
             "  UndeclaredThrowableException, IOException"]},
         "beats": [
             B("Dexter writes to the director: my costume did not come. The office puts the letter in a grey envelope.",
               mark=["mail"], move=[["ml", "heavy", 300]]),
             B("Lenny does not know grey envelopes. So he puts it in a second one, and carries it to her.",
               mark=["lenny"], move=[["dl", "heavy", 300, "back"]]),
             B("She looks for a letter, and finds only an envelope. So she does nothing.",
               mark=["director"], notes=[["right", "two envelopes, no letter", "danger"]]),
             B("In the code, the prop store is late: its `fetch` throws an `IOException`, and the interface declares it.",
               "In the code, the prop store is late: its fetch throws an I O exception, and the interface declares it.",
               mark=["dexter"], line=[0]),
             B("`Method.invoke` puts each exception of the target in an `InvocationTargetException`. That is the grey envelope.",
               "Method dot invoke puts each exception of the target in an invocation target exception. That is the grey envelope.",
               mark=["mail"], line=[2], notes=[["left", "wrapper 1: reflection", "sand"]]),
             B("That exception is checked, and `fetch` does not declare it. So the proxy puts it in an `UndeclaredThrowableException`.",
               "That exception is checked, and fetch does not declare it. So the proxy puts it in an undeclared throwable exception.",
               mark=["lenny"], line=[1], notes=[["left", "wrapper 2: the proxy", "sand"]]),
             B("A catch of `IOException` around the call does not see the failure. One mistake gave two wrappers.",
               "A catch of I O exception around the call does not see the failure. One mistake gave two wrappers.",
               mark=["director"], line=[1, 2, 3]),
         ]},
        {"part": 3, "title": "Open the grey envelope, and pass the letter",
         "chips": ["`throw e.getCause()`", "`@Throws(IOException::class)`", "Kotlin declares nothing"],
         "show": BASE + ["mail"],
         "code": {"title": "The repair, in Java and Kotlin", "lines": [
             "try {",
             "  return m.invoke(target, args);",
             "} catch (InvocationTargetException e) {",
             "  throw e.getCause();",
             "}",
             "",
             "@Throws(IOException::class)",
             "fun search(prop: String): String"]},
         "beats": [
             B("Lenny learns to open the grey envelope, and to hand over the letter.",
               mark=["lenny"], move=[["dl", "heavy", 300, "back"]]),
             B("In the code, catch the `InvocationTargetException`, and throw its cause. The demo then gave the plain `IOException`.",
               "In the code, catch the invocation target exception, and throw its cause. The demo then gave the plain I O exception.",
               mark=["lenny"], line=[0, 1, 2, 3], notes=[["right", "throw the cause", "mint"]]),
             B("The third case is a trap for Kotlin. Kotlin has no checked exceptions, so a Kotlin method declares none in the class file.",
               mark=["dexter"]),
             B("But the Java library behind it can throw an `IOException`. The caller still got an `UndeclaredThrowableException`.",
               "But the Java library behind it can throw an I O exception. The caller still got an undeclared throwable exception.",
               mark=["director"], notes=[["left", "Kotlin: no declaration", "danger"]]),
             B("Put `@Throws` on each method of a Kotlin interface that can throw a checked exception. Then the exception passes.",
               "Put the annotation throws on each method of a Kotlin interface that can throw a checked exception. Then the exception passes.",
               mark=["dexter"], line=[6, 7]),
         ]},
        # ---- part 4: in a default method, your handler decides what this is
        {"part": 4, "title": "The morning round goes past the gate",
         "chips": ["`default int total(a, b)`", "`this` is the target", "Self-invocation"],
         "show": BASE + ["day"],
         "code": {"title": "Scenes.java", "lines": [
             "public interface Scenes {",
             "  int minutes(String scene);",
             "",
             "  default int total(String a, String b) {",
             "    return minutes(a) + minutes(b);",
             "  }",
             "}"]},
         "beats": [
             B("The morning round is one request with two small questions in it. Who walks it?",
               mark=["day"], move=[["yl", "req", 300]]),
             B("When Dexter walks it, he asks himself the two small questions. They never pass the gate, and the notebook stays empty.",
               mark=["dexter"], notes=[["left", "the notebook stays empty", "danger"]]),
             B("In the code, the round is a default method: an interface method with a body. `total` calls `minutes` two times, on `this`.",
               "In the code, the round is a default method: an interface method with a body. Total calls minutes two times, on this.",
               mark=["day"], line=[3, 4], notes=[["right", "the round: a default method", "sand"]]),
             B("When the handler forwards `total` to the target, the body runs on the target. Then `this` is the target.",
               "When the handler forwards total to the target, the body runs on the target. Then this is the target.",
               mark=["dexter"], line=[4]),
             B("So the two calls of `minutes` go past the proxy. This is self-invocation.",
               "So the two calls of minutes go past the proxy. This is self invocation.",
               mark=["lenny"], line=[1, 4]),
         ]},
        {"part": 4, "title": "With invokeDefault, the small questions come back",
         "chips": ["`InvocationHandler.invokeDefault`", "`this` is the proxy", "Since JDK 16"],
         "flat": {"svg": DEFAULT},
         "beats": [
             B("When Lenny walks the round, each small question comes to him. In the code, that is `invokeDefault`, since JDK sixteen.",
               "When Lenny walks the round, each small question comes to him. In the code, that is invoke default, since J D K sixteen.",
               n=2, hi=["m0", "m1"]),
             B("The handler runs the body of the interface, with `this` as the proxy.",
               "The handler runs the body of the interface, with this as the proxy.", n=3, hi=["m2", "p:proxy"]),
             B("So the first call of `minutes` goes through the proxy, and back to the handler.",
               "So the first call of minutes goes through the proxy, and back to the handler.", n=5, hi=["m3", "m4"]),
             B("The second call does the same. The handler saw three calls: total, minutes and minutes.",
               n=7, hi=["m5", "m6"]),
             B("The total is one hundred twenty, the same as before. Only the log of the handler is different.",
               n=8, hi=["m7"]),
         ]},
        {"part": 4, "title": "invokeDefault ignores the override of the target",
         "chips": ["`DefaultMethodsDemo`", "No target at all", "The override of 7"],
         "show": BASE + ["day"],
         "code": {"title": "DefaultMethodsDemo", "lines": [
             "if (m.isDefault()) return InvocationHandler",
             "    .invokeDefault(proxy, m, args);",
             "",
             "forward to target: total=120,",
             "  handler saw [total]",
             "invokeDefault: total=120,",
             "  handler saw [total, minutes, minutes]",
             "override: forward=7, invokeDefault=120"]},
         "beats": [
             B("The demo shows the two ways. The total is the same in both lines, and the log of the handler is not.",
               mark=["lenny"], line=[0, 1, 3, 4, 5, 6]),
             B("A proxy can even have no target. The handler answers five for each scene, the interface gives the total of ten, and a test needs no wardrobe.",
               mark=["day"], notes=[["right", "no target: total=10", "mint"]]),
             B("One limit surprises people. `invokeDefault` runs the body in the interface, and not an override in the class of the target.",
               "One limit surprises people. Invoke default runs the body in the interface, and not an override in the class of the target.",
               mark=["dexter"], line=[7]),
             B("The target has its own `total`, which gives seven. `invokeDefault` ignored it, and gave one hundred twenty.",
               "The target has its own total, which gives seven. Invoke default ignored it, and gave one hundred twenty.",
               mark=["dexter"], line=[7], notes=[["left", "the override is ignored", "danger"]]),
             B("For such a target, forward the call. Kotlin gave the same log, because it writes a real default method for Java twenty-one.",
               mark=["lenny"]),
         ]},
        # ---- part 5: retry the calls inside a default method, and not the method
        {"part": 5, "title": "He repeats the full order, and two taxis wait",
         "chips": ["`holdAndConfirm`", "`RetryDemo`", "A seat held twice"],
         "show": BASE + ["taxi"],
         "code": {"title": "RetryDemo", "lines": [
             "default String holdAndConfirm(String g) {",
             "  return confirm(hold(g)); }",
             "",
             "the full method again: confirmed H3",
             "  desk saw [hold, confirm H1,",
             "            hold, confirm H3]",
             "invokeDefault: confirmed H1",
             "  desk saw [hold, confirm H1, confirm H1]"]},
         "beats": [
             B("At eleven, Lenny orders a taxi for a guest: hold a taxi, then confirm it. The line breaks in the second step.",
               mark=["taxi"], move=[["tl", "req", 0], ["tl", "kill", 1200]]),
             B("So Lenny starts again from the start. Now two taxis wait, and one of them waits for nobody.",
               mark=["taxi"], set={"taxi": {"n": 2}}, notes=[["right", "two taxis, one guest", "danger"]]),
             B("In the code, the seat desk of the theatre is a service on another computer. A default method holds a seat, and then confirms it.",
               mark=["dexter"], line=[0, 1]),
             B("The proxy tries each call two times, and the first confirm fails. The first handler repeats the full method.",
               mark=["lenny"], line=[3, 4, 5]),
             B("The caller is happy. But the desk holds two seats for the guest, and no error tells you.",
               mark=["taxi"], line=[4, 5]),
             B("The second handler runs the body with `invokeDefault`, and does not retry it. Only the confirm that failed comes again.",
               "The second handler runs the body with invoke default, and does not retry it. Only the confirm that failed comes again.",
               mark=["lenny"], set={"taxi": {"n": 1}}, line=[6, 7], notes=[["right", "one taxi, one guest", "mint"]]),
         ]},
        {"part": 5, "title": "A handler has four cases, in this order",
         "chips": ["Object, default, others, exception", "No retry of a default method", "A retry needs a safe call"],
         "show": BASE + ["taxi"],
         "code": {"title": "The order of the cases", "lines": [
             "1. a method of Object:",
             "   the proxy answers for itself",
             "2. a default method: invokeDefault,",
             "   no retry, no timer, no log",
             "3. each other method: your work,",
             "   then the call of the target",
             "4. an exception: unwrap it,",
             "   and throw the original"]},
         "beats": [
             B("So the rule of Lenny has four cases, in this order.", mark=["lenny"]),
             B("First, a method of `Object`: the proxy answers for itself.",
               "First, a method of Object: the proxy answers for itself.", mark=["lenny"], line=[0, 1]),
             B("Second, a default method: `invokeDefault`, with no retry, no timer and no log of its own.",
               "Second, a default method: invoke default, with no retry, no timer and no log of its own.",
               mark=["lenny"], line=[2, 3]),
             B("Third, each other method: your work, and the call of the target. Fourth, an exception: unwrap it, and throw the original.",
               mark=["lenny"], line=[4, 5, 6, 7]),
             B("A retry of the confirm itself is safe only when the desk can get the same confirmation two times. The proxy does not know that.",
               mark=["dexter"], notes=[["left", "a safe retry: not known", "plain"]]),
         ]},
        # ---- part 6: one class for each list of interfaces, and a few nanoseconds a call
        {"part": 6, "title": "One class for each list of interfaces",
         "chips": ["`ProxyCostDemo`", "The key: loader and list", "The first proxy is slow"],
         "show": BASE + ["watch"],
         "code": {"title": "newProxyInstance, in microseconds", "lines": [
             "first of the program    12,400 to 14,500",
             "same interface again    14 to 27",
             "first, a 2nd interface  950 to 1,870",
             "that interface again    6 to 7",
             "",
             "{Wardrobe, Audited} -> $Proxy1",
             "{Audited, Wardrobe} -> $Proxy2"]},
         "beats": [
             B("The director looks at the clock. Is Lenny not too slow?",
               mark=["watch"], move=[["wl", "req", 300]]),
             B("In the code, the JDK keeps each class that it made. The key is the class loader with the list of interfaces, in order.",
               "In the code, the J D K keeps each class that it made. The key is the class loader with the list of interfaces, in order.",
               mark=["lenny"], line=[5, 6]),
             B("So fifty thousand proxies of one interface have one class. Two lists in a different order are two classes.",
               mark=["lenny"], line=[5, 6], notes=[["left", "one class for each list", "sand"]]),
             B("The first proxy of the program took twelve to fifteen milliseconds. It also loads the proxy code of the JDK.",
               "The first proxy of the program took twelve to fifteen milliseconds. It also loads the proxy code of the J D K.",
               mark=["watch"], line=[0]),
             B("The first proxy for a second interface is the real price of one new class: about one millisecond, one time.",
               mark=["watch"], line=[2], notes=[["right", "a new class: 1 ms", "plain"]]),
         ]},
        {"part": 6, "title": "At noon, Dexter knows his text",
         "chips": ["About 5 ns for each call", "`static final Method`", "Compare with the real work"],
         "show": BASE + ["watch"], "set": {"camera": {"on": True}},
         "code": {"title": "20,000,000 calls of add(i, 4)", "lines": [
             "a call through a proxy:   about 5 ns",
             "memory for each call:     0 bytes",
             "Method.invoke, static final field:",
             "  about half the time of a local",
             "",
             "a network call:           about 1 ms"]},
         "beats": [
             B("A call through the proxy cost about five nanoseconds. After the JIT compiler did its work, it asked for zero bytes.",
               mark=["watch"], line=[0, 1]),
             B("The generated class keeps its `Method` objects in `static final` fields, so the JIT compiler treats them as constants.",
               "The generated class keeps its method objects in static final fields, so the JIT compiler treats them as constants.",
               mark=["lenny"], line=[2, 3]),
             B("Do the same in your own code. With a static final field, `Method.invoke` took about half the time.",
               "Do the same in your own code. With a static final field, method dot invoke took about half the time.",
               mark=["lenny"], line=[2, 3]),
             B("Five nanoseconds are nothing next to a network call of one millisecond. Compare with the work behind the gate, and not with zero.",
               mark=["dexter"], line=[5], notes=[["left", "5 ns against 1 ms", "mint"]]),
             B("It is noon. The camera rolls, and Dexter says his text with no mistake.",
               mark=["camera"], move=[["cl", "req", 300]]),
             B("In your code, look for the object in front of your own object. What does it pass on with no thought?",
               mark=["lenny"], notes=[["low", "what does it pass on?", "sand"]]),
         ]},
    ],
}

for st in STORY["steps"]:
    c = st.get("code")
    if c:
        assert len(c["lines"]) <= 8 and all(len(l) <= 44 for l in c["lines"]), (st["title"], [l for l in c["lines"] if len(l) > 44])
    f = (st.get("flat") or {}).get("code")
    if f:
        assert len(f["lines"]) <= 14 and all(len(l) <= 60 for l in f["lines"]), (st["title"], [l for l in f["lines"] if len(l) > 60])

out = ROOT / "content/story/cls-04.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
