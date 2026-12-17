#!/usr/bin/env python3
"""The story video of cls-05, "Generated proxies: Byte Buddy, Spring AOP and Quarkus interceptors": writes
content/story/cls-05.json (rules: brief/STORY.md).

The plan:
- The place: your street parade, with a lion on a float, children at the side and a heavy drum wagon behind.
- The people: Wilbur (he throws the sweets: the original class), Dolly (she sews the lion costume: the tool that
  generates the subclass), and a second man in the costume on a hot day (a proxy that forwards).
- The stake: the lion must roar before each throw, so that the driver of the drum wagon stops before the children run.
  A throw with no roar puts a child in front of the drum.
- The steps of the idea: a subclass can stand in for a class with no interface (by hand, then Byte Buddy); a generated
  class takes over only what it can override (final, private, static, package-private, Kotlin without open); is the
  proxy the object, or does it forward (two sequence diagrams, TwoModelsDemo); a proxy that forwards has its own empty
  fields; Spring forwards, so a call on this gets no transaction; in Quarkus the bean is the generated subclass (the
  six parts of the lesson, in order).
- The first fix that fails: a costume with a closed pocket; a second man in the costume while Wilbur throws from the
  van; a call of bookAll that saves two seats with no transaction.
- The turn: open the seam (open or all-open); move book to a second bean; Wilbur himself in the costume (Quarkus).
- The real thing: TimedCueRunner, the Byte Buddy builder and its interceptor, TwoModelsDemo, OverrideRulesDemo, the
  forwarding interceptor, OwnFieldsDemo, TicketDesk and TransactionDemo, the table of Spring, the output of Quarkus.
- The cost or the limit: no error and no warning for a method that the subclass cannot override; the constructor runs
  two times for a proxy that forwards; a final method runs on the empty proxy; one class changes its behavior when it
  moves between frameworks.
- The return: the drum rolls on, and the children eat. In your code, look for a class that calls its own method with
  extra work on it, and ask which object runs the body.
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


SUB = seq(["caller", "generated CueRunner", "interceptor"], [
    {"from": "caller", "to": "generated CueRunner", "label": "run(\"LX-14\")"},
    {"from": "generated CueRunner", "to": "interceptor", "label": "intercept: run"},
    {"from": "interceptor", "to": "generated CueRunner", "label": "original.call(): super.run"},
    {"from": "generated CueRunner", "to": "generated CueRunner", "label": "this.check(cue)"},
    {"from": "generated CueRunner", "to": "interceptor", "label": "intercept: check"},
    {"from": "interceptor", "to": "generated CueRunner", "label": "original.call(): super.check"},
    {"from": "generated CueRunner", "to": "caller", "label": "ran LX-14", "kind": "reply"},
], label="A sequence diagram of the subclass model: the caller calls run on the generated CueRunner. The interceptor "
         "runs the original body on the same object. The body calls this.check, which finds the override, so the "
         "interceptor runs again for check.")

FWD = seq(["caller", "proxy", "target", "interceptor"], [
    {"from": "caller", "to": "proxy", "label": "run(\"LX-14\")"},
    {"from": "proxy", "to": "interceptor", "label": "intercept: run"},
    {"from": "interceptor", "to": "target", "label": "m.invoke(target, args)"},
    {"from": "target", "to": "target", "label": "this.check(cue)"},
    {"from": "target", "to": "caller", "label": "ran LX-14", "kind": "reply"},
], label="A sequence diagram of the forwarding model: the caller calls run on the proxy. The interceptor calls run "
         "again on a second object, the target. The body calls this.check on the target, and the call stays inside it.")

BASE = ["dolly", "lion", "kids", "drum"]

STORY = {
    "slug": "cls-05", "lesson": "cls-05", "section": 0,
    "title": "A lion costume around Wilbur: how generated proxies work",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric street parade. A person in a lion costume stands on a small green float. Dolly with a sewing "
           "machine, a group of children, Wilbur or his sack of sweets, and a wagon with a large drum are around it.",
    "legend": [["a call for sweets", "req"], ["a throw with a roar", "back"], ["a throw with no roar", "kill"], ["a word to Wilbur", "mine"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-190, -186]}, "right": {"wide": [190, -186]},
        "low": {"wide": [0, 196]},
    },
    "things": {
        "dolly": {"kind": "SewTable", "at": [-13, 0], "name": "Dolly", "tag": "over",
                  "opts": {"shirt": "green", "skin": "light", "hair": "#8d8790", "bun": True, "glasses": True, "face": "left"}},
        "lion": {"kind": "LionSuit", "at": [0, 0], "name": "Lion costume"},
        "kids": {"kind": "Crowd", "at": [0, 13], "name": "Children", "tag": "over", "opts": {"people": 4}},
        "drum": {"kind": "DrumWagon", "at": [0, -13], "name": "Drum wagon"},
        "sack": {"kind": "CandySack", "at": [13, 0], "name": "Wilbur's sweets"},
        "wilbur": {"kind": "Person", "at": [13, 0], "name": "Wilbur in the van",
                   "opts": {"shirt": "yellow", "skin": "deep", "hair": "#2a211b", "face": "left"}},
    },
    "links": {
        "dl": ["dolly", "lion"], "kl": ["kids", "lion"], "rl": ["drum", "lion", {"variant": "dashed"}],
        "ls": ["lion", "sack"], "lw": ["lion", "wilbur"],
    },
    "steps": [
        # ---- part 0: a subclass can stand in for a class with no interface
        {"part": 0, "title": "The lion must roar before each throw",
         "chips": ["A parade with sweets", "A roar stops the drum", "A throw with no roar"],
         "show": BASE + ["sack"],
         "beats": [
             B("In your parade, Wilbur throws sweets. The children run for them, and a heavy drum wagon comes behind.",
               mark=["kids"], move=[["kl", "req", 300]]),
             B("So a lion must roar before each throw. Then the driver of the drum stops.",
               mark=["drum"], set={"lion": {"roar": True}}, move=[["rl", "back", 300]], notes=[["right", "a roar stops the drum", "plain"]]),
             B("Wilbur never wrote a list of what he does. So Dolly cannot work from a list, and she sews a full costume around him.",
               mark=["dolly"], move=[["dl", "req", 300]], notes=[["left", "no list of jobs", "danger"]]),
             B("Inside the costume, Wilbur throws as before. The costume adds the roar.",
               mark=["lion"], move=[["ls", "back", 300]]),
         ]},
        {"part": 0, "title": "A subclass by hand adds work around run",
         "chips": ["`TimedCueRunner extends CueRunner`", "`super.run(cue)`", "No interface: no JDK proxy"],
         "show": BASE + ["sack"], "set": {"lion": {"roar": True}},
         "code": {"title": "TimedCueRunner.java", "lines": [
             "class TimedCueRunner extends CueRunner {",
             "  @Override",
             "  public String run(String cue) {",
             "    long start = System.nanoTime();",
             "    try { return super.run(cue); }",
             "    finally { log(\"run\", start); }",
             "  }",
             "}"]},
         "beats": [
             B("In the code, the light desk uses the class `CueRunner`. Its `run` runs one cue, and first calls `this.check`.",
               "In the code, the light desk uses the class cue runner. Its run method runs one cue, and first calls this dot check.",
               mark=["sack"], line=[2]),
             B("There is no interface, so a JDK proxy cannot help. A list of jobs is an interface.",
               "There is no interface, so a J D K proxy cannot help. A list of jobs is an interface.",
               mark=["dolly"], notes=[["left", "no interface", "danger"]]),
             B("A subclass can stand in. It replaces the methods of its parent, and each caller accepts it.",
               mark=["lion"], line=[0], notes=[["right", "the costume: a subclass", "sand"]]),
             B("`super.run` runs the original body on this same object. You can do work before it, and after it.",
               "Super dot run runs the original body on this same object. You can do work before it, and after it.",
               mark=["lion"], line=[3, 4, 5]),
         ]},
        {"part": 0, "title": "Byte Buddy writes the subclass as the program runs",
         "chips": ["`new ByteBuddy().subclass(...)`", "`@Origin` and `@SuperCall`", "Four things to give"],
         "flat": {"code": {"title": "TwoModelsDemo.java: the builder and the interceptor", "lines": [
             "Class<? extends CueRunner> sub = new ByteBuddy()",
             "    .subclass(CueRunner.class)              // 1. the parent",
             "    .method(isDeclaredBy(CueRunner.class))  // 2. methods",
             "    .intercept(MethodDelegation.withDefaultConfiguration()",
             "        .filter(named(\"intercept\"))",
             "        .to(new InSubclass()))     // 3. the interceptor",
             "    .make()",
             "    .load(CueRunner.class.getClassLoader()) // 4. the loader",
             "    .getLoaded();",
             "",
             "public Object intercept(@Origin Method m,",
             "        @SuperCall Callable<?> original) throws Exception {",
             "    LOG.add(\"intercepted \" + m.getName());",
             "    return original.call(); }"]}},
         "beats": [
             B("For many classes, let a library write the subclass. Byte Buddy does this, and Dolly is Byte Buddy.",
               line=[0]),
             B("You give it four things: the parent class, the methods to replace, the interceptor, and the class loader above the new one.",
               line=[1, 2, 5, 7]),
             B("The interceptor is an object with a method that runs in place of the original.",
               line=[10, 11]),
             B("Byte Buddy reads the annotations on its parameters. `@Origin` gives the method that the caller used.",
               "Byte Buddy reads the annotations on its parameters. Origin gives the method that the caller used.",
               line=[10, 12]),
             B("`@SuperCall` gives an object that runs the original body. The interceptor decides when it runs.",
               "Super call gives an object that runs the original body. The interceptor decides when it runs.",
               line=[11, 13]),
         ]},
        {"part": 0, "title": "The new class has an accessor for each method",
         "chips": ["`CueRunner$ByteBuddy$...`", "`run$accessor$...`", "A name that changes"],
         "show": BASE + ["sack"], "set": {"lion": {"roar": True}},
         "code": {"title": "Output of TwoModelsDemo", "lines": [
             "generated ...CueRunner$ByteBuddy$lHf6HYFc",
             "declares [check,",
             "          check$accessor$YhX6DMeD,",
             "          run,",
             "          run$accessor$YhX6DMeD]",
             "ran LX-14 (checked LX-14),",
             "  on the main stage"]},
         "beats": [
             B("The demo prints the new class. Its name ends with Byte Buddy and a random part.",
               mark=["lion"], line=[0]),
             B("The last part of each name is different in each run, so do not write code that needs it.",
               mark=["lion"], line=[0, 2, 4], notes=[["left", "a name that changes", "danger"]]),
             B("Each method has an accessor: a small method that calls `super`, for the object of `@SuperCall`.",
               "Each method has an accessor: a small method that calls super, for the object of super call.",
               mark=["lion"], line=[1, 2, 3, 4], notes=[["right", "an accessor calls super", "sand"]]),
             B("The cue ran, and it was checked first. The first test of the lion is at nine.",
               mark=["sack"], line=[5, 6]),
         ]},
        # ---- part 1: a generated class takes over only what it can override
        {"part": 1, "title": "One pocket has a seam, and no roar comes",
         "chips": ["`OverrideRulesDemo`", "Final, private, static", "No error, no warning"],
         "show": BASE + ["sack"], "set": {"lion": {"pocket": "shut"}},
         "code": {"title": "OverrideRulesDemo.java", "lines": [
             "public void publicCue() {}",
             "protected void protectedCue() {}",
             "void packageCue() {}",
             "private void privateCue() {}",
             "public final void finalCue() {}",
             "public static void staticCue() {}",
             "",
             "saw [all, publicCue, protectedCue]"]},
         "beats": [
             B("At nine, the lion throws, and nobody hears a roar. Wilbur threw from a pocket with a seam, and the costume cannot go over it.",
               mark=["lion"], move=[["kl", "kill", 300]], notes=[["right", "a throw with no roar", "danger"]]),
             B("In the code, the demo asks Byte Buddy for each method of a class. Then it calls `all`, and `all` calls the six others.",
               "In the code, the demo asks Byte Buddy for each method of a class. Then it calls all, and all calls the six others.",
               mark=["dolly"], line=[0, 1, 2, 3, 4, 5]),
             B("Make a guess: which calls does the interceptor see? Only `all`, `publicCue` and `protectedCue`.",
               "Make a guess: which calls does the interceptor see? Only all, public cue and protected cue.",
               mark=["lion"], line=[7]),
             B("A final method and a private method cannot have an override. A static method belongs to the class, and not to an object.",
               mark=["lion"], line=[3, 4, 5], notes=[["left", "the seam: final", "sand"]]),
             B("`packageCue` has no access word. The new class has a class loader of its own, so for the JVM it is in a different package.",
               "Package cue has no access word. The new class has a class loader of its own, so for the J V M it is in a different package.",
               mark=["lion"], line=[2]),
             B("The important point is the silence. The methods run, and your interceptor does not see them.",
               mark=["drum"], set={"drum": {"stop": True}}, notes=[["low", "no error, no warning", "danger"]]),
         ]},
        {"part": 1, "title": "In Kotlin, each seam stays closed until open",
         "chips": ["`open class KLightDesk`", "`internal` is public", "A final class fails at once"],
         "show": BASE + ["sack"], "set": {"lion": {"pocket": "shut"}, "drum": {"stop": True}},
         "code": {"title": "KLightDesk.kt and its output", "lines": [
             "open class KLightDesk {",
             "  open fun openCue() {}",
             "  internal open fun internalCue() {}",
             "  fun plainCue() {}   // no open: final",
             "}",
             "saw [all, openCue, protectedCue,",
             "     internalCue$labs_bytecode_demo]",
             "Cannot subclass ... final types"]},
         "beats": [
             B("In Kotlin, each class and each method is final until you write `open`. So `plainCue` is not there either.",
               "In Kotlin, each class and each method is final until you write open. So plain cue is not there either.",
               mark=["lion"], line=[3, 5]),
             B("`internalCue` is there, because `internal` is public in the class file, with a longer name.",
               "Internal cue is there, because internal is public in the class file, with a longer name.",
               mark=["lion"], line=[2, 6]),
             B("A final class is different: there you get an error. For a record, a data class or a normal Kotlin class, Byte Buddy cannot subclass it.",
               mark=["dolly"], line=[7], notes=[["left", "a final class: an error", "plain"]]),
             B("Write `open` on the class and on each method, or let the compiler plugin all-open do it.",
               "Write open on the class and on each method, or let the compiler plugin all open do it.",
               mark=["dolly"], line=[0, 1, 2]),
             B("Dolly opens the seam, and the lion roars again.",
               mark=["lion"], set={"lion": {"pocket": None, "roar": True}, "drum": {"stop": False}}, move=[["rl", "back", 300]],
               notes=[["right", "the seam is open", "mint"]]),
         ]},
        # ---- part 2: is the proxy the object, or does it forward?
        {"part": 2, "title": "A second man wears the lion",
         "chips": ["Two models", "One object or two", "A call on `this`"],
         "show": BASE + ["wilbur"], "set": {"lion": {"roar": True}},
         "beats": [
             B("On the morning of the parade, it is hot. So a second man wears the lion, and Wilbur sits in the van.",
               mark=["wilbur"], notes=[["left", "two men now", "plain"]]),
             B("The lion gets each call for sweets, and passes it to Wilbur in the van.",
               mark=["lion"], move=[["kl", "req", 0], ["lw", "mine", 1000]]),
             B("Then Wilbur says to himself: and one more. He throws from the van, and the lion does not hear it.",
               mark=["wilbur"], set={"lion": {"roar": False}}, move=[["lw", "kill", 300, "back"]],
               notes=[["right", "one more, no roar", "danger"]]),
             B("For each generated proxy, ask one question: on which object does the original body run?",
               mark=["lion"], notes=[["low", "which object runs the body?", "sand"]]),
         ]},
        {"part": 2, "title": "In the first model, the proxy is the object",
         "chips": ["`original.call()`", "`this` is the subclass", "Two intercepts"],
         "flat": {"svg": SUB},
         "beats": [
             B("In the first model, there is one `CueRunner`, and it is the generated one. Wilbur himself wears the costume.",
               "In the first model, there is one cue runner, and it is the generated one. Wilbur himself wears the costume.",
               n=1, hi=["m0", "p:generated CueRunner"]),
             B("The interceptor runs the original body on it, with `original.call()`.",
               "The interceptor runs the original body on it, with original dot call.", n=3, hi=["m1", "m2"]),
             B("The body calls `this.check`. Here, `this` is the generated object, so the call finds the override.",
               "The body calls this dot check. Here, this is the generated object, so the call finds the override.",
               n=4, hi=["m3"]),
             B("So the interceptor runs again, for `check`. It saw two calls: run and check.",
               "So the interceptor runs again, for check. It saw two calls: run and check.", n=7, hi=["m4", "m5", "m6"]),
         ]},
        {"part": 2, "title": "In the second model, the proxy forwards",
         "chips": ["`m.invoke(target, args)`", "`this` is the target", "One intercept"],
         "flat": {"svg": FWD},
         "beats": [
             B("In the second model, there are two objects: the proxy, and a target of the normal class.",
               n=1, hi=["m0", "p:proxy", "p:target"]),
             B("The interceptor calls the method again, on the target.", n=3, hi=["m1", "m2"]),
             B("The body calls `this.check`. Now `this` is the target: a normal `CueRunner` with no override.",
               "The body calls this dot check. Now this is the target: a normal cue runner with no override.",
               n=4, hi=["m3"]),
             B("The call stays inside the target, and the interceptor saw only run.", n=5, hi=["m3", "m4"]),
         ]},
        {"part": 2, "title": "No repair in the interceptor, and two constructors",
         "chips": ["`@AllArguments`", "`constructors run: 2`", "A connection opened twice"],
         "show": BASE + ["wilbur"],
         "code": {"title": "TwoModelsDemo: forward, and output", "lines": [
             "Object intercept(@Origin Method m,",
             "    @AllArguments Object[] args) ... {",
             "  return m.invoke(target, args); }",
             "",
             "subclass model:",
             "  [intercepted run, intercepted check]",
             "forwarding model: [forwarded run],",
             "  constructors run: 2"]},
         "beats": [
             B("The demo wrote down what each interceptor saw. The first model saw run and check, and the second saw only run.",
               mark=["lion"], line=[4, 5, 6]),
             B("No change in the second interceptor can repair this. It sees a call only when the caller uses the proxy object.",
               mark=["lion"], line=[0, 1, 2]),
             B("A JDK proxy that forwards is the second model too.",
               "A J D K proxy that forwards is the second model too.", mark=["wilbur"]),
             B("The last number is a second difference. To make the proxy, Java ran the constructor of `CueRunner` again.",
               "The last number is a second difference. To make the proxy, Java ran the constructor of cue runner again.",
               mark=["lion"], line=[7], notes=[["right", "constructors run: 2", "danger"]]),
             B("If the constructor opens a connection or starts a thread, this occurs two times.", mark=["wilbur"]),
         ]},
        # ---- part 3: a proxy that forwards has its own empty fields
        {"part": 3, "title": "The pocket of the second man is empty",
         "chips": ["`OwnFieldsDemo`", "`bookFinal` runs on the proxy", "`this.store` is null"],
         "show": BASE + ["wilbur"], "set": {"lion": {"pocket": "empty"}},
         "code": {"title": "OwnFieldsDemo", "lines": [
             "public void book(String seat) {",
             "  store.save(seat); }",
             "public final void bookFinal(String seat) {",
             "  store.save(seat); }",
             "",
             "book:  begin, saved B12",
             "bookFinal: NullPointerException:",
             "  because \"this.store\" is null"]},
         "beats": [
             B("A small girl reaches into a pocket with an old seam. The second man cannot pass that one on, so she looks into his own pocket.",
               mark=["kids"], move=[["kl", "req", 300]]),
             B("It is empty. All the sweets are in the van with Wilbur.",
               mark=["lion"], notes=[["right", "an empty pocket", "danger"]]),
             B("In the code, the proxy is an object of a subclass, so it has each field of the parent. But nobody fills them.",
               mark=["lion"], notes=[["left", "the fields of the proxy", "sand"]]),
             B("The demo makes the proxy with no constructor, as frameworks do. Spring uses the library Objenesis for this.",
               mark=["dolly"]),
             B("`book` has an override. The interceptor printed begin, and forwarded the call to the target, which has a store.",
               "Book has an override. The interceptor printed begin, and forwarded the call to the target, which has a store.",
               mark=["wilbur"], line=[0, 1, 5]),
             B("`bookFinal` has no override. So the proxy runs the inherited body on itself, and its store is null.",
               "Book final has no override. So the proxy runs the inherited body on itself, and its store is null.",
               mark=["lion"], line=[2, 3, 6, 7]),
             B("A private final field with a value from the constructor is null in the proxy. The compiler cannot see this.",
               mark=["lion"], line=[7]),
         ]},
        {"part": 3, "title": "Worse: a final method that skips the interceptor",
         "chips": ["`open class Bookings`", "`fun book` with no `open`", "`proxy.store`"],
         "show": BASE + ["wilbur"], "set": {"lion": {"pocket": "empty"}},
         "code": {"title": "Two more traps", "lines": [
             "open class Bookings(...) {",
             "  fun book(seat: String) = ...",
             "}   // book has no open: final",
             "",
             "proxy.store",
             "  // a field has no override:",
             "  // the empty field of the proxy"]},
         "beats": [
             B("There is a worse case. When the proxy gets its own store from a constructor, `bookFinal` gives no error.",
               "There is a worse case. When the proxy gets its own store from a constructor, book final gives no error.",
               mark=["lion"]),
             B("It saves the seat, and it skips the interceptor. A throw with no roar, and no error.",
               mark=["drum"], set={"drum": {"stop": True}}, move=[["kl", "kill", 300]], notes=[["right", "saved, with no roar", "danger"]]),
             B("In Kotlin, this trap is one word that is not there. An open class with a plain `fun book` has a method that no framework can override.",
               "In Kotlin, this trap is one word that is not there. An open class with a plain book function has a method that no framework can override.",
               mark=["dolly"], line=[0, 1, 2]),
             B("A field has the same problem. A field has no override, so a read of the store through the proxy reads its empty field.",
               mark=["lion"], line=[4, 5, 6], notes=[["left", "a field: no override", "sand"]]),
             B("Dolly opens this seam too. The parade turns into the market street.",
               mark=["dolly"], set={"lion": {"pocket": None}, "drum": {"stop": False}}),
         ]},
        # ---- part 4: Spring forwards, so a call on this gets no transaction
        {"part": 4, "title": "Wilbur empties all the bags, and no roar comes",
         "chips": ["`@Transactional book`", "`bookAll` calls `this.book`", "Two seats, no transaction"],
         "show": BASE + ["wilbur"],
         "code": {"title": "TransactionDemo.java", "lines": [
             "public static class TicketDesk {",
             "  @Transactional",
             "  public void book(String seat) {...}",
             "",
             "  public void bookAll(List<String> seats) {",
             "    for (String s : seats) this.book(s);",
             "  }",
             "}"]},
         "beats": [
             B("Somebody calls: all bags, please. Wilbur in the van opens one bag after the other, and no roar comes.",
               mark=["wilbur"], move=[["kl", "req", 0], ["lw", "mine", 900], ["lw", "kill", 1900, "back"]]),
             B("The children run, and the driver sees them very late. The drum stops one step before them.",
               mark=["drum"], set={"drum": {"stop": True}}, notes=[["right", "one step before them", "danger"]]),
             B("In the code, a bean is an object that the framework makes for you. Spring adds extra work around its methods, such as a transaction.",
               mark=["dolly"], notes=[["left", "the roar: a transaction", "sand"]]),
             B("`book` has the annotation `@Transactional`. `bookAll` has none, and it calls `this.book` for each seat.",
               "Book has the annotation transactional. Book all has none, and it calls this dot book for each seat.",
               mark=["lion"], line=[1, 2, 4, 5]),
             B("Make a guess: with a proxy that forwards, how many transactions does `bookAll` get?",
               "Make a guess: with a proxy that forwards, how many transactions does book all get?",
               mark=["lion"], line=[4, 5]),
         ]},
        {"part": 4, "title": "Spring forwards, so this.book gets no transaction",
         "chips": ["JDK proxy or CGLIB", "Spring Boot: a subclass", "A final method: no extra work"],
         "flat": {"code": {"title": "Output of TransactionDemo, and the rules of Spring", "lines": [
             "the proxy forwards, book:     begin, book A1, commit",
             "the proxy forwards, bookAll:  book B1, book B2",
             "",
             "from the documentation of Spring, not measured:",
             "an interface                a JDK proxy",
             "no interface                a subclass, with CGLIB",
             "Spring Boot                 a subclass in both cases",
             "a final class               no subclass",
             "a final or private method   no extra work"]}},
         "beats": [
             B("A call of `book` got begin and commit. `bookAll` saved two seats with no transaction, and no error came.",
               "A call of book got begin and commit. Book all saved two seats with no transaction, and no error came.",
               line=[0, 1]),
             B("A Spring proxy forwards. So a call on `this` goes past the proxy.",
               "A Spring proxy forwards. So a call on this goes past the proxy.", line=[1]),
             B("The rest comes from the documentation of Spring, and the test Mac did not measure it.", line=[3]),
             B("For a class with an interface, Spring makes a JDK proxy. For a class with no interface, it makes a subclass with CGLIB.",
               "For a class with an interface, Spring makes a J D K proxy. For a class with no interface, it makes a subclass with C G LIB.",
               line=[4, 5]),
             B("Spring Boot makes a subclass in both cases. A final class gets no subclass, and a final or private method gets no extra work.",
               line=[6, 7, 8]),
             B("The best repair: move `book` to a second bean. Then each call of `book` goes through a proxy.",
               "The best repair: move book to a second bean. Then each call of book goes through a proxy.",
               line=[1]),
             B("For Kotlin, the plugin `kotlin-spring` opens each class with a Spring annotation, and its members.",
               "For Kotlin, the plugin kotlin spring opens each class with a Spring annotation, and its members.",
               line=[7, 8]),
         ]},
        # ---- part 5: in Quarkus, the bean is the generated subclass
        {"part": 5, "title": "In the next town, Wilbur wears the lion",
         "chips": ["Quarkus ArC", "`TicketDesk_Subclass`", "Self-interception"],
         "show": BASE + ["sack"], "set": {"lion": {"roar": True}},
         "code": {"title": "Output of TransactionDemo", "lines": [
             "the proxy is the object, bookAll:",
             "  begin",
             "    book B1",
             "  commit",
             "  begin",
             "    book B2",
             "  commit"]},
         "beats": [
             B("Then the next town wants your lion. There, it is cool, and Wilbur himself goes into the costume.",
               mark=["lion"], move=[["ls", "back", 300]]),
             B("He empties all the bags, and the lion roars before each one.",
               mark=["drum"], move=[["rl", "back", 0], ["rl", "back", 1200]], line=[1, 3, 4, 6], notes=[["right", "a roar for each bag", "mint"]]),
             B("In the code, this is Quarkus. Its container, ArC, makes the beans, and it writes normal class files when you build.",
               "In the code, this is Quarkus. Its container, Arc, makes the beans, and it writes normal class files when you build.",
               mark=["dolly"], notes=[["left", "classes at build time", "sand"]]),
             B("For a bean with interceptors, ArC makes the bean from a generated subclass. So `this.book` finds the override.",
               "For a bean with interceptors, Arc makes the bean from a generated subclass. So this dot book finds the override.",
               mark=["lion"], line=[0, 1, 2, 3, 4, 5, 6]),
             B("For a bean with a scope, ArC also writes a client proxy that forwards, and finds the correct bean for each call.",
               "For a bean with a scope, Arc also writes a client proxy that forwards, and finds the correct bean for each call.",
               mark=["lion"]),
             B("The guide calls this self-interception, and the standard for beans does not define it. The test Mac did not measure it.",
               mark=["dolly"]),
         ]},
        {"part": 5, "title": "The drum rolls on, and the children eat",
         "chips": ["Spring or Quarkus", "Count the transactions", "A move changes the result"],
         "show": BASE + ["sack"], "set": {"lion": {"roar": True}},
         "code": {"title": "A call on this", "lines": [
             "JDK proxy, Spring:",
             "  goes past the proxy,",
             "  class made as the program runs",
             "Quarkus ArC:",
             "  goes through the interceptors,",
             "  class made when you build",
             "",
             "quarkus.arc.transform-unproxyable-classes"]},
         "beats": [
             B("Not one line changed, and the result is different. From Spring to Quarkus, `bookAll` gets one transaction for each seat.",
               "Not one line changed, and the result is different. From Spring to Quarkus, book all gets one transaction for each seat.",
               mark=["lion"], line=[0, 1, 3, 4]),
             B("From Quarkus to Spring, it loses them, and no compiler tells you. So count the transactions in a test before you move.",
               mark=["drum"], notes=[["left", "count them in a test", "mint"]]),
             B("ArC also removes `final` where it needs to, with an option that is on by default. Still, check with `javap` and a test.",
               "Arc also removes final where it needs to, with an option that is on by default. Still, check with java p and a test.",
               mark=["dolly"], line=[7]),
             B("The drum rolls on, and the children eat their sweets.",
               mark=["kids"], move=[["kl", "back", 300, "back"]]),
             B("In your code, look for a class that calls its own method with extra work on it. Which object runs the body?",
               mark=["lion"], notes=[["low", "which object runs it?", "sand"]]),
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

out = ROOT / "content/story/cls-05.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
