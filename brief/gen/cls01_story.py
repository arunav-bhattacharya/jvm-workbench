#!/usr/bin/env python3
"""The story video of cls-01, "Class loading: loaders, delegation, linking and initialization": writes
content/story/cls-01.json (rules: brief/STORY.md).

The plan:
- The place: your opera house, on the first night. The curtain opens soon.
- The people: Judith at the props table (the app loader), Basil the king (the code that needs a class), and a robe
  helper (a second thread). The house store behind Judith stands for the platform and bootstrap loaders.
- The stake: Basil has no crown, and the curtain opens soon. Later, the crown does not fit, it breaks for good, two
  helpers wait for ever, and a guest crown with the same name does not pass.
- The steps of the idea: three loaders, and each one asks its parent first (a sequence diagram for theatre.Crown and
  one for a false String); loading, linking and initialization, each as late as possible, and only the last runs your
  code; the static initializer runs from the top to the bottom (CallSheet gives 0 for the violin); a failed static
  initializer breaks the class for good (ScriptFileDemo); two static initializers wait for each other (a sequence
  diagram, then jstack); the same class file with two loaders is two classes (TwoLoadersDemo). The six parts of the
  lesson, in order.
- The first fix that fails: a constant in place of the setting hides the wrong order of the call sheet; the glue comes
  back, and the crown keeps its red tag.
- The turn: move INSTANCE below each field that it reads; keep static initializers small; break the circle with a
  constant; share an interface through the parent loader.
- The real thing: getClassLoader, the default loadClass, defineClass and <clinit>, StepsLogDemo, CallSheet and its
  output, Script and the three errors, Cast and Costumes with jstack, the child-first loadClass and TwoLoadersDemo.
- The cost or the limit: each step runs late, so errors come late; a class that fails in <clinit> stays broken until
  the program stops; the deadlock detector does not see the lock of a class.
- The return: the curtain opens, and Basil sings with the right crown. In your code, look for a static line that reads
  a file or needs a second class.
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


CROWN = seq(["your code", "app loader", "platform", "bootstrap"], [
    {"from": "your code", "to": "app loader", "label": "loadClass(Crown)"},
    {"from": "app loader", "to": "platform", "label": "parent first"},
    {"from": "platform", "to": "bootstrap", "label": "parent first"},
    {"from": "bootstrap", "to": "platform", "label": "not found", "kind": "reply"},
    {"from": "platform", "to": "app loader", "label": "not found", "kind": "reply"},
    {"from": "app loader", "to": "app loader", "label": "findClass: class path"},
    {"from": "app loader", "to": "your code", "label": "Class Crown", "kind": "reply"},
], label="A sequence diagram: your code asks the app loader for Crown. The app loader asks the platform loader, the "
         "platform loader asks the bootstrap loader. Both say not found, so the app loader finds the class in the class "
         "path and gives it back.")

STRAY = seq(["your code", "folder loader", "platform", "bootstrap"], [
    {"from": "your code", "to": "folder loader", "label": "loadClass(String)"},
    {"from": "folder loader", "to": "platform", "label": "parent first"},
    {"from": "platform", "to": "bootstrap", "label": "parent first"},
    {"from": "bootstrap", "to": "platform", "label": "the real String", "kind": "reply"},
    {"from": "platform", "to": "folder loader", "label": "the real String", "kind": "reply"},
    {"from": "folder loader", "to": "your code", "label": "the real String", "kind": "reply"},
], label="A sequence diagram: a loader of a folder with a false String asks its parents first. The bootstrap loader has "
         "the real String, and it comes back. The false file is never opened.")

DEADLOCK = seq(["thread cast", "Cast", "Costumes", "thread costumes"], [
    {"from": "thread cast", "to": "Cast", "label": "runs <clinit>"},
    {"from": "thread costumes", "to": "Costumes", "label": "runs <clinit>"},
    {"from": "Cast", "to": "Costumes", "label": "needs COUNT: waits"},
    {"from": "Costumes", "to": "Cast", "label": "needs ACTORS: waits"},
], label="A sequence diagram: the thread cast starts the static initializer of Cast, and the thread costumes starts the "
         "one of Costumes. Cast needs COUNT and waits for Costumes. Costumes needs ACTORS and waits for Cast.")

BASE = ["store", "judith", "basil"]

STORY = {
    "slug": "cls-01", "lesson": "cls-01", "section": 0,
    "title": "A crown for the king: how the JVM loads and starts a class",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric room behind an opera stage. Judith stands at a props table. A cabinet, the house store, is "
           "behind her, a crown lies on a red cushion, and Basil in the robe of a king waits.",
    "legend": [["a question", "req"], ["a thing that comes", "back"], ["a line of the card", "write"], ["a thing that fails", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-190, -186]}, "right": {"wide": [190, -186]},
        "low": {"wide": [0, 196]},
    },
    "things": {
        "store": {"kind": "Cabinet", "at": [-13, 0], "name": "House store", "tag": "over"},
        "judith": {"kind": "ServiceDesk", "at": [0, 0], "name": "Judith",
                   "opts": {"sign": "props", "shirt": "green", "skin": "light", "hair": "#8d8790", "bun": True, "glasses": True, "face": "left"}},
        "basil": {"kind": "KingActor", "at": [13, 0], "name": "Basil"},
        "crown": {"kind": "CrownStand", "at": [0, 13], "name": "Crown", "tag": "over", "opts": {"stones": False}},
        "box": {"kind": "BigBox", "at": [1, -12], "name": "Judith's own box", "opts": {"label": 0, "goods": False}},
        "card": {"kind": "Form", "at": [0, -13], "name": "Setup card", "opts": {"rows": [{}, {}, {}]}},
        "helper": {"kind": "Person", "at": [0, -13], "name": "Robe helper",
                   "opts": {"shirt": "blue", "skin": "deep", "hair": "#2a211b", "face": "right"}},
        "guest": {"kind": "Person", "at": [0, -13], "name": "Guest opera",
                  "opts": {"shirt": "yellow", "skin": "mid", "hair": "#3b2a20", "face": "right"}},
    },
    "links": {
        "js": ["judith", "store"], "jb": ["judith", "basil"], "jc": ["crown", "judith"], "jx": ["box", "judith"],
        "kc": ["card", "judith", {"variant": "dashed"}], "hj": ["helper", "judith"], "gj": ["guest", "judith"],
    },
    "steps": [
        # ---- part 0: three class loaders, and each one asks its parent first
        {"part": 0, "title": "The king has no crown, and the curtain waits",
         "chips": ["A first night", "Judith asks the store first", "A false crown in her box"],
         "show": BASE + ["box"],
         "beats": [
             B("It is the first night in your opera house. The curtain opens soon, and Basil, the king, has no crown.",
               mark=["basil"], notes=[["right", "no crown yet", "danger"]]),
             B("He asks Judith at the props table. She does not open her own box first.",
               mark=["judith"], move=[["jb", "req", 0, "back"]]),
             B("She asks the house store behind her. Only when the store says no, she opens her box.",
               mark=["store"], move=[["js", "req", 0], ["js", "back", 1200, "back"], ["jx", "back", 2400]],
               notes=[["left", "the store first", "sand"]]),
             B("Why does she ask the store first, when her box is right there? The answer protects the whole show.",
               mark=["box"]),
         ]},
        {"part": 0, "title": "Three class loaders, and each has a parent",
         "chips": ["`getClassLoader()`", "Bootstrap, platform, app", "`null` for `String`"],
         "show": BASE + ["box"],
         "code": {"title": "The three loaders of the JDK", "lines": [
             "Bootstrap: java.base, String, List",
             "  String.class.getClassLoader() -> null",
             "Platform: other JDK modules, java.sql",
             "App: your class path, each library",
             "",
             "parent of app      = platform",
             "parent of platform = bootstrap"]},
         "beats": [
             B("In the code, the crown is a class, and Basil is the code that needs it. The Java Virtual Machine loads a class only when code needs it.",
               mark=["basil"]),
             B("A class loader is the object that finds the bytes of a class file, and makes a `Class` from them.",
               "A class loader is the object that finds the bytes of a class file, and makes a class from them.",
               mark=["judith"], notes=[["low", "Judith is a class loader", "sand"]]),
             B("The JDK has three loaders. The bootstrap loader loads the basic classes, such as `String` and `List`.",
               "The J D K has three loaders. The bootstrap loader loads the basic classes, such as String and List.",
               mark=["store"], line=[0]),
             B("For a class of the bootstrap loader, `getClassLoader()` gives `null`.",
               "For a class of the bootstrap loader, get class loader gives null.",
               mark=["store"], line=[1]),
             B("The platform loader loads the other modules of the JDK. A module is a named group of packages.",
               "The platform loader loads the other modules of the J D K. A module is a named group of packages.",
               mark=["store"], line=[2], notes=[["left", "the store: two loaders", "sand"]]),
             B("The app loader loads your class path: your code and each library, also the Kotlin library. Judith is the app loader.",
               mark=["judith"], line=[3]),
             B("Each loader has a parent. The parent of the app loader is the platform loader, and its parent is the bootstrap loader.",
               mark=["store", "judith"], line=[5, 6]),
         ]},
        {"part": 0, "title": "loadClass asks the parent before it looks",
         "chips": ["`loadClass(name)`", "Parent-first delegation", "Your class path comes last"],
         "flat": {"svg": CROWN},
         "beats": [
             B("Here is the order of the calls for the class `theatre.Crown`. Your code asks the app loader.",
               "Here is the order of the calls for the class theatre dot Crown. Your code asks the app loader.",
               n=1, hi=["m0"]),
             B("The default method `loadClass` first looks in the list of classes that it already loaded. Crown is not there.",
               "The default method load class first looks in the list of classes that it already loaded. Crown is not there.",
               n=1, hi=["p:app loader"]),
             B("Then it asks its parent, the platform loader. The platform loader asks the bootstrap loader.",
               n=3, hi=["m1", "m2"]),
             B("Neither parent has the class, so both say no.", n=5, hi=["m3", "m4"]),
             B("Only then the app loader looks for the bytes itself, in your class path. It finds them, and gives back the class.",
               n=7, hi=["m5", "m6"]),
             B("The name of this order is parent-first delegation. Each loader asks its parent before it looks itself.",
               n=7, hi=["m1", "m2"]),
         ]},
        {"part": 0, "title": "A false String in a jar never wins",
         "chips": ["`StrayClassDemo`", "The parent has `String`", "A false `theatre.Crown` fails"],
         "flat": {"svg": STRAY},
         "beats": [
             B("Now a test. A folder has a false file for `java.lang.String`, with a text in it that is not a class.",
               "Now a test. A folder has a false file for java lang String, with a text in it that is not a class.",
               n=1, hi=["m0"]),
             B("Make a guess: does the loader of that folder give back the false file?", n=1, hi=["p:folder loader"]),
             B("No. It asks its parents first, and the bootstrap loader has the real `String`.",
               "No. It asks its parents first, and the bootstrap loader has the real String.",
               n=4, hi=["m1", "m2", "m3"]),
             B("The real class comes back, and the loader never opened the false file.", n=6, hi=["m4", "m5"]),
             B("For `theatre.Crown`, no parent had the class. So the loader opened its own false file, and failed.",
               "For theatre dot Crown, no parent had the class. So the loader opened its own false file, and failed.",
               n=6, hi=["p:folder loader"]),
         ]},
        # ---- part 1: loading, linking and initialization
        {"part": 1, "title": "Three steps, and only the last runs your code",
         "chips": ["`defineClass` and `<clinit>`", "Loading, linking, initialization", "Load is not start"],
         "show": BASE + ["crown"],
         "code": {"title": "The three steps of a class", "lines": [
             "1. loading: find the bytes,",
             "   defineClass makes a Class",
             "2. linking: verification,",
             "   preparation (0, false, null),",
             "   resolution (a name -> a link)",
             "3. initialization: <clinit>",
             "   each static field and static {}"]},
         "beats": [
             B("Judith brings the crown and puts it on the table. In the code, this is loading.",
               mark=["crown"], move=[["jc", "back", 0, "back"]], line=[0, 1]),
             B("Loading finds the bytes, and `defineClass` makes a `Class` object from them.",
               "Loading finds the bytes, and define class makes a Class object from them.",
               mark=["crown"], line=[0, 1]),
             B("Then she checks it, and gives it a place with a label. This is linking, and it has three parts.",
               mark=["judith"], line=[2, 3, 4], notes=[["left", "linking: check and place", "sand"]]),
             B("Verification checks the instructions. Preparation makes the static fields with zero, false or null, and resolution changes each name into a direct link.",
               mark=["judith"], line=[2, 3, 4]),
             B("The stones are still in a small bag. Judith sets them in only when somebody wears the crown for the first time.",
               mark=["crown"], notes=[["right", "stones: at the first use", "plain"]]),
             B("That last step is initialization. It runs the static initializer, the method `<clinit>`, and only this step runs code that you wrote.",
               "That last step is initialization. It runs the static initializer, the method class init, and only this step runs code that you wrote.",
               mark=["crown"], set={"crown": {"stones": True}}, line=[5, 6], notes=[["low", "only this runs your code", "sand"]]),
         ]},
        {"part": 1, "title": "Each step comes as late as the rules permit",
         "chips": ["`StepsLogDemo`", "A constant is copied", "Late steps, late errors"],
         "show": BASE + ["crown"], "set": {"crown": {"stones": True}},
         "code": {"title": "StepsLogDemo, with the JVM log", "lines": [
             "new Lazy[3]     // loads Lazy, no more",
             "Lazy.touch()    // links, initializes",
             "",
             "int MAX_CAST = 12      // a constant:",
             "  // a read does not even load Limits",
             "Integer CAP = 12       // not a constant",
             "Child.parentValue  // initializes Parent"]},
         "beats": [
             B("The Java Virtual Machine does each step as late as the rules permit. A demo ran a small puzzle with the log of the JVM on.",
               mark=["judith"]),
             B("An array `new Lazy[3]` loaded `Lazy`, and did no more. The first call of `Lazy.touch()` linked it and initialized it.",
               "An array of three Lazy objects loaded the class Lazy, and did no more. The first call of Lazy dot touch linked it and initialized it.",
               mark=["crown"], line=[0, 1]),
             B("A new object, a static method, a static field, `Class.forName`, or a subclass: each one initializes a class.",
               "A new object, a static method, a static field, class for name, or a subclass: each one initializes a class.",
               mark=["basil"], notes=[["right", "these uses initialize", "plain"]]),
             B("A constant is different. The compiler copies its value into the class that reads it, so a read did not even load `Limits`.",
               "A constant is different. The compiler copies its value into the class that reads it, so a read did not even load Limits.",
               mark=["crown"], line=[3, 4], notes=[["left", "a constant is copied", "sand"]]),
             B("An `Integer` is not a constant, because it calls `Integer.valueOf`. In Kotlin, `const val` is a constant, and a plain `val` is not.",
               "An Integer is not a constant, because it calls Integer dot value of. In Kotlin, const val is a constant, and a plain val is not.",
               mark=["crown"], line=[5]),
             B("Late steps also give late errors. A class with a wrong instruction loaded, and the `VerifyError` came at the first use.",
               "Late steps also give late errors. A class with a wrong instruction loaded, and the verify error came at the first use.",
               mark=["crown"], notes=[["low", "VerifyError at first use", "danger"]]),
             B("A scene that uses an absent class loaded and played. It failed only when a call reached that line.",
               mark=["basil"]),
         ]},
        # ---- part 2: the static initializer runs from the top to the bottom
        {"part": 2, "title": "The card uses the size before it gives it",
         "chips": ["The setup card", "Three lines, top to bottom", "A size of zero"],
         "show": BASE + ["crown", "card"], "set": {"crown": {"stones": True}},
         "beats": [
             B("Before the show, Judith follows the setup card of the crown, from the top line to the bottom line.",
               mark=["card"], move=[["kc", "write", 0]]),
             B("The second line says: bend the crown to the size of the king. The third line gives the size.",
               mark=["card"], notes=[["left", "size used before set", "plain"]]),
             B("At the second line, the size is still zero. So the crown sits on Basil like a thimble.",
               mark=["basil"], set={"crown": {"small": True}, "basil": {"crown": "small"}},
               notes=[["right", "size zero", "danger"]]),
             B("In the code, the card is the static initializer. No line throws an exception, and the number is wrong.",
               mark=["card"], notes=[["low", "the card: static initializer", "sand"]]),
         ]},
        {"part": 2, "title": "The violin gets zero minutes",
         "chips": ["`CallSheet.INSTANCE`", "Preparation gave 0", "`static final`, two values"],
         "flat": {"code": {"title": "CallSheet.java, and its output", "lines": [
             "static final class CallSheet {",
             "  static final Map<String, Integer> MINUTES_BY_ROLE =",
             "      Map.of(\"LEAD\", 90, \"CHORUS\", 45);",
             "  static final CallSheet INSTANCE = new CallSheet();",
             "  static final int DEFAULT_MINUTES = Integer.parseInt(",
             "      System.getProperty(\"calls.default.minutes\", \"60\"));",
             "  final int fallbackMinutes = DEFAULT_MINUTES; // still 0",
             "  int minutesBefore(String role) {",
             "    return MINUTES_BY_ROLE.getOrDefault(",
             "        role, fallbackMinutes); } }",
             "",
             "CHORUS: 45",
             "VIOLIN: 0",
             "DEFAULT_MINUTES now: 60"]}},
         "beats": [
             B("Here is the real card. A call sheet tells each player how many minutes before the show to arrive.",
               line=[0]),
             B("The leads come ninety minutes early, and the chorus forty-five. All other roles get a default of sixty.",
               line=[1, 2, 4, 5]),
             B("Ask it about the violin, a role that is not in the map. Make a guess first.",
               line=[7, 8]),
             B("The answer is zero. The violinist arrives when the show starts, and no line threw an exception.",
               line=[12]),
             B("Preparation gave `DEFAULT_MINUTES` the value zero. The next line made the call sheet, and its constructor copied that zero.",
               "Preparation gave default minutes the value zero. The next line made the call sheet, and its constructor copied that zero.",
               line=[3, 6]),
             B("Then the last static line changed the field to sixty, too late for the copy.", line=[4, 5, 13]),
             B("The field is `static final`, and your code saw two values of it. The static initializer can read a field before it writes it.",
               "The field is static final, and your code saw two values of it. The static initializer can read a field before it writes it.",
               line=[4, 6]),
         ]},
        {"part": 2, "title": "A constant hides the bug; one line moves",
         "chips": ["`DEFAULT_MINUTES = 60`", "`INSTANCE` below each field", "A property brings the bug"],
         "show": BASE + ["crown", "card"], "set": {"crown": {"small": True}, "basil": {"crown": "small"}},
         "code": {"title": "Two repairs", "lines": [
             "// wrong repair: a constant",
             "static final int DEFAULT_MINUTES = 60;",
             "  // VIOLIN: 60, the order is still wrong",
             "",
             "// correct repair: move one line",
             "static final int DEFAULT_MINUTES = ...;",
             "static final CallSheet INSTANCE =",
             "    new CallSheet();   // now below"]},
         "beats": [
             B("A first repair: write sixty as a plain number. The demo printed sixty for the violin.",
               mark=["card"], line=[0, 1]),
             B("But the order is still wrong. Sixty is a constant now, so the compiler copied it into the constructor.",
               mark=["card"], line=[2], notes=[["left", "a constant hides it", "danger"]]),
             B("So this bug often starts on the day when a person changes a constant to a system property.",
               mark=["card"]),
             B("The correct repair moves one line. `INSTANCE` must be below each static field that its constructor reads.",
               "The correct repair moves one line. Instance must be below each static field that its constructor reads.",
               mark=["card"], line=[4, 5, 6, 7], set={"crown": {"small": False}, "basil": {"crown": "ok"}},
               notes=[["right", "the crown fits", "mint"]]),
         ]},
        # ---- part 3: a static initializer that fails breaks the class for good
        {"part": 3, "title": "No glue, and the crown gets a red tag",
         "chips": ["`Script.TEXT = load(FILE)`", "A file in `<clinit>`", "No file"],
         "show": BASE + ["crown", "card"],
         "code": {"title": "Script.java", "lines": [
             "static class Script {",
             "  static final String TEXT =",
             "      load(FILE);   // runs in <clinit>",
             "  // load throws IllegalStateException",
             "  // when the file is missing",
             "}"]},
         "beats": [
             B("The next evening, the setup card says: glue the stones. But nobody brought the glue.",
               mark=["card"]),
             B("The setup stops in the middle. The crown breaks, and Judith hangs a red tag on it.",
               mark=["crown"], set={"crown": {"broken": True}}, notes=[["right", "a red tag", "danger"]]),
             B("In the code, a class reads the script from a file when it starts. The read is in its static initializer.",
               mark=["card"], line=[0, 1, 2]),
             B("With no file, `load` throws an `IllegalStateException` in the middle of `<clinit>`.",
               "With no file, load throws an illegal state exception in the middle of class init.",
               mark=["crown"], line=[3, 4]),
             B("An hour later, the glue is there. Does the crown get its stones now?",
               mark=["crown"]),
         ]},
        {"part": 3, "title": "The file comes back, and the class stays broken",
         "chips": ["`ScriptFileDemo`", "`ExceptionInInitializerError`", "`NoClassDefFoundError` for ever"],
         "flat": {"code": {"title": "Output of ScriptFileDemo", "lines": [
             "1: java.lang.ExceptionInInitializerError",
             "   cause: java.lang.IllegalStateException:",
             "          script file missing: hamlet.txt",
             "2: java.lang.NoClassDefFoundError:",
             "   Could not initialize class ...ScriptFileDemo$Script",
             "   cause: ...script file missing: hamlet.txt",
             "the file is there now: true",
             "3: java.lang.NoClassDefFoundError: ...the same as 2"]}},
         "beats": [
             B("The demo reads the script two times with no file. Then it writes the file, and reads a third time.",
               line=[0, 3, 6]),
             B("The first use got the real cause: an exception in the initializer, with the name of the file.",
               line=[0, 1, 2]),
             B("The Java Virtual Machine then marked the class as broken. Each later use gets a no class definition found error.",
               line=[3, 4]),
             B("At the third read, the file is there, and the error is the same. The JVM does not try again.",
               line=[6, 7]),
             B("Newer JDKs print the old cause under the second error. JDK eleven printed null there.",
               "Newer J D Ks print the old cause under the second error. J D K eleven printed null there.",
               line=[5]),
             B("In a service, that gives hundreds of these errors, and one real error near the start of the log.",
               line=[0]),
         ]},
        {"part": 3, "title": "Read the text after the name of the error",
         "chips": ["Three errors", "`Could not initialize class`", "The jar is there"],
         "show": BASE + ["crown"], "set": {"crown": {"broken": True}},
         "code": {"title": "Three errors, three meanings", "lines": [
             "ClassNotFoundException",
             "  // a name, and no loader had it",
             "NoClassDefFoundError,",
             "  cause ClassNotFoundException",
             "  // look for a missing jar",
             "NoClassDefFoundError: Could not",
             "  initialize class",
             "  // its static initializer failed"]},
         "beats": [
             B("The name of the error misleads, because the jar is there. Read the text after the name.",
               mark=["crown"]),
             B("A class not found exception means: your code asked for a name, and no loader had it.",
               mark=["store"], line=[0, 1]),
             B("No class definition found, with that cause, means: the compiler had the class, and the JVM does not find it now.",
               mark=["judith"], line=[2, 3, 4]),
             B("The same error with the words not initialize means: the class is there, and its static initializer failed before.",
               mark=["crown"], line=[5, 6, 7], notes=[["right", "the class is there", "plain"]]),
             B("So keep the setup card short: constants and fixed tables. Read files and settings in normal code at the start of the program.",
               mark=["judith"], notes=[["low", "no file in <clinit>", "mint"]]),
             B("A failure there is a normal exception, and you can try again.", mark=["judith"]),
         ]},
        # ---- part 4: two static initializers can wait for each other for ever
        {"part": 4, "title": "Two helpers wait for each other",
         "chips": ["`Cast` and `Costumes`", "One lock for each class", "A start that never ends"],
         "show": BASE + ["crown", "helper"], "set": {"crown": {"broken": False, "stones": True}},
         "code": {"title": "InitDeadlockDemo.java", "lines": [
             "static class Cast {",
             "  static final long ACTORS;",
             "  static { pause();",
             "    ACTORS = Costumes.COUNT / 3; } }",
             "static class Costumes {",
             "  static final long COUNT;",
             "  static { pause();",
             "    COUNT = Cast.ACTORS * 3; } }"]},
         "beats": [
             B("Now a robe helper comes. He sews the robe, and he needs the size of the crown.",
               mark=["helper"], move=[["hj", "req", 0]]),
             B("Judith needs the size of the robe for the crown. Each one holds one thing, and waits for the other.",
               mark=["judith", "helper"], move=[["hj", "req", 0], ["hj", "req", 1200, "back"]],
               notes=[["left", "each waits for the other", "danger"]]),
             B("Ask them, and both say: I am at work.", mark=["helper"]),
             B("In the code, the number of actors comes from the number of costumes. The number of costumes comes from the number of actors.",
               mark=["crown"], line=[3, 7]),
             B("The Java Virtual Machine runs a static initializer in one thread. Each other thread that needs the class waits for the end.",
               mark=["judith"], line=[2, 6], notes=[["right", "one thread runs <clinit>", "sand"]]),
         ]},
        {"part": 4, "title": "Each thread holds one class and waits",
         "chips": ["Two threads at the same time", "Each holds one `<clinit>`", "A circle of waits"],
         "flat": {"svg": DEADLOCK},
         "beats": [
             B("One thread starts with `Cast`. At the same time, a second thread starts with `Costumes`.",
               "One thread starts with Cast. At the same time, a second thread starts with Costumes.",
               n=2, hi=["m0", "m1"]),
             B("Each thread runs the static initializer of its own class.", n=2, hi=["p:Cast", "p:Costumes"]),
             B("`Cast` needs `COUNT`, so its thread waits for the end of `Costumes`.",
               "Cast needs count, so its thread waits for the end of Costumes.", n=3, hi=["m2"]),
             B("`Costumes` needs `ACTORS`, so its thread waits for the end of `Cast`. Nobody ends.",
               "Costumes needs actors, so its thread waits for the end of Cast. Nobody ends.", n=4, hi=["m3"]),
             B("The program stops at the start, with no error and no message.", n=4, hi=["m2", "m3"]),
         ]},
        {"part": 4, "title": "Both threads say RUNNABLE, and jstack tells the truth",
         "chips": ["`jstack`", "`Class initialization monitor`", "The detector finds nothing"],
         "show": BASE + ["crown", "helper"],
         "code": {"title": "jstack, thread cast", "lines": [
             "\"cast\" #22 ... in Object.wait()",
             "  java.lang.Thread.State: RUNNABLE",
             "  at ...$Cast.<clinit>(...java:10)",
             "  - waiting on the Class",
             "    initialization monitor for",
             "    ...InitDeadlockDemo$Costumes",
             "",
             "deadlock detector: found nothing"]},
         "beats": [
             B("Two things hide the problem. The state of both threads is `RUNNABLE`, and that looks like a thread at work.",
               "Two things hide the problem. The state of both threads is runnable, and that looks like a thread at work.",
               mark=["helper"], line=[1]),
             B("And the deadlock detector of the JDK does not know these locks. It found nothing.",
               "And the deadlock detector of the J D K does not know these locks. It found nothing.",
               mark=["judith"], line=[7], notes=[["left", "the detector: nothing", "danger"]]),
             B("The tool `jstack` prints the stack of each thread. One line below the state, it tells the truth.",
               "The tool j stack prints the stack of each thread. One line below the state, it tells the truth.",
               mark=["helper"], line=[0, 2]),
             B("The thread waits on the class initialization monitor for `Costumes`.",
               "The thread waits on the class initialization monitor for Costumes.",
               mark=["helper"], line=[3, 4, 5], notes=[["right", "look for this line", "mint"]]),
             B("With one thread, the circle does not stop. But the thread reads `Cast.ACTORS` in the middle, and the demo printed zero and zero.",
               "With one thread, the circle does not stop. But the thread reads Cast dot actors in the middle, and the demo printed zero and zero.",
               mark=["crown"], notes=[["low", "one thread: 0 and 0", "danger"]]),
             B("So break the circle. With the costumes as a constant of thirty-six, the demo ended, and printed thirty-six and twelve.",
               mark=["judith"], notes=[["low", "a constant: 36 and 12", "mint"]]),
         ]},
        # ---- part 5: the same class file with two loaders is two classes
        {"part": 5, "title": "A guest crown from the same plan",
         "chips": ["A child-first loader", "Name and loader", "A plugin with its own fields"],
         "show": BASE + ["crown", "guest"], "set": {"crown": {"n": 2, "stones": True}},
         "code": {"title": "SceneLoader.java", "lines": [
             "Class<?> c = findLoadedClass(name);",
             "if (c == null",
             "    && name.startsWith(prefix))",
             "  c = findClass(name); // the plugin",
             "return c != null ? c",
             "  : super.loadClass(name, resolve);",
             "  // all other classes: parent first"]},
         "beats": [
             B("A guest opera arrives with a crown of its own. It comes from the same plan, with the same name.",
               mark=["guest"], move=[["gj", "back", 0]]),
             B("The list of your house refuses it. It is not your crown, because a different person made it.",
               mark=["crown"], move=[["gj", "kill", 0]], notes=[["right", "same name, other maker", "danger"]]),
             B("For the Java Virtual Machine, a class is a pair: its full name, and the loader that defined it.",
               mark=["crown"], notes=[["left", "a class: name and loader", "sand"]]),
             B("A program with plugins uses this on purpose. The theatre loads each scene as a plugin, with its own static fields.",
               mark=["guest"]),
             B("Its loader is child-first. It defines the classes of the plugin itself.",
               mark=["guest"], line=[0, 1, 2, 3]),
             B("For all other classes, it asks its parent first. A lock of the loader stops two threads that define one class at the same time.",
               mark=["store"], line=[4, 5, 6]),
         ]},
        {"part": 5, "title": "One file gave three classes",
         "chips": ["`TwoLoadersDemo`", "Three fields `hits`", "`Counter` cannot be cast to `Counter`"],
         "show": BASE + ["crown", "guest"], "set": {"crown": {"n": 2, "stones": True}},
         "code": {"title": "Output of TwoLoadersDemo", "lines": [
             "same name: true",
             "c1 == c2: false",
             "hits: plugin-1=2, plugin-2=0, app=0",
             "class ...Counter cannot be cast to",
             "  class ...Counter",
             "  (...loader 'plugin-1' @7fbe847c;",
             "   ...loader 'app')"]},
         "beats": [
             B("A demo loads the class `Counter` with two such loaders. It calls `hit` two times on an object from plugin one.",
               "A demo loads the class Counter with two such loaders. It calls hit two times on an object from plugin one.",
               mark=["guest"], line=[0, 1]),
             B("Make a guess: how many hits does each copy count?", mark=["crown"]),
             B("Plugin one counted two, plugin two counted zero, and the app counted zero. Each class has its own field.",
               mark=["crown"], line=[2], notes=[["right", "three classes, three fields", "plain"]]),
             B("Then the demo casts that object to the `Counter` of the app loader. Counter cannot be cast to Counter.",
               "Then the demo casts that object to the Counter of the app loader. Counter cannot be cast to Counter.",
               mark=["crown"], line=[3, 4], notes=[["left", "Counter is not Counter", "danger"]]),
             B("Read the two loader names at the end of the message. The same name with two loaders is two classes.",
               mark=["judith"], line=[5, 6]),
             B("So how do plugins talk to the program? The parent defines a shared interface one time, and the child loader does not define it again.",
               mark=["store"], notes=[["low", "share an interface", "mint"]]),
         ]},
        {"part": 5, "title": "The curtain opens, and the right crown fits",
         "chips": ["Parent first", "Late steps, late errors", "Small static initializers"],
         "show": BASE + ["crown"], "set": {"crown": {"stones": True}, "basil": {"crown": "ok"}},
         "beats": [
             B("The curtain opens. Basil sings, and the right crown sits on his head.",
               mark=["basil"], move=[["jb", "back", 0]]),
             B("Judith asked the store first, the crown got its stones at the first use, and the setup card was short.",
               mark=["judith"], notes=[["left", "parent first", "sand"], ["right", "init at first use", "sand"]]),
             B("For a strange class, call `getClassLoader()` on it. For an error, read the text after its name.",
               "For a strange class, call get class loader on it. For an error, read the text after its name.",
               mark=["store"]),
             B("In your code, look for a static line that reads a file, or that needs a second class.",
               mark=["crown"], notes=[["low", "a file in <clinit>?", "sand"]]),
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

out = ROOT / "content/story/cls-01.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
