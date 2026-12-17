#!/usr/bin/env python3
"""The story video of ksp-01, "Code that writes code: what KSP is and where it runs": writes content/story/ksp-01.json
(rules: brief/STORY.md).

The plan:
- The place: your magic shop. Each trick is in a closed box, and each box has a card that lists its parts.
- The people: Carol, who writes the cards, and Wes, a magician with a show tonight.
- The stake: somebody put a lamp into the box after Carol wrote the card. The card does not say it, Wes brings no
  cable, and nothing warned anybody.
- The steps of the idea: a card by hand becomes stale (DriftDemo); reflection reads the fields at run time, true and
  slow (ReflectionCostDemo); an annotation processor writes the card in the build (KSP, a generated file); KSP is one
  Gradle task before the compiler, and its files are in build/generated/ksp; a processor sees names and types and no
  body, and it only adds files (LimitsDemo); which of the three to take (the six parts of the lesson, in order).
- The first fix that fails: Carol opens the box at each question (reflection). Each answer is true, but slow, and a
  box with no note fails only on the stage.
- The turn: a machine looks into each box one time, before the shop opens, and prints the card (a processor in the
  build).
- The real thing: DriftDemo, reflectionCard, ReflectionCostDemo, MoveMate and the generated LampInventoryCard.kt, the
  task list of gradlew -m, the path of the file, LimitsDemo, and the table of the three ways.
- The cost or the limit: one more task in each build; a new colleague must learn where the functions come from; the
  processor sees no body and cannot change your class.
- The return: the evening show, Wes has his cable and the lamp goes on. In your code, look for each list of names
  that you write by hand.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

SPOKEN = [("KSP", "K S P")]


def B(say, voice=None, **kw):
    """A beat. The voice spells KSP as K S P."""
    b = {"say": say}
    v = voice or say
    for a, z in SPOKEN:
        v = v.replace(a, z)
    if v != say:
        b["voice"] = v
    b.update(kw)
    return b


ALL = ["box", "carol", "wes", "card"]
NEW = {"card": {"rows": ["bulbs", "shade", "watts"], "mark": "ok"}}

STORY = {
    "slug": "ksp-01", "lesson": "ksp-01", "section": 0,
    "title": "A machine that prints the card: how an annotation processor writes code in the build",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric magic shop. A purple box with stars is at the left side, and a woman writes cards at a table "
           "in the middle. A magician waits in front, and a large card stands at the right.",
    "legend": [["a card", "req"], ["a look into the box", "ping"], ["a wrong card", "kill"], ["a printed card", "mine"]],
    "view": {"wide": [-350, -206, 700, 444], "phone": [-170, -220, 340, 470]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
    },
    "things": {
        "box": {"kind": "TrickBox", "at": [-13, 0], "phone": [-8, 0], "name": "The box"},
        "carol": {"kind": "WorkTable", "at": [0, 0], "phone": [0, 0], "name": "Carol",
                  "opts": {"shirt": "purple", "skin": "light", "hair": "#a5632f", "glasses": True, "item": "papers"}},
        "wes": {"kind": "Person", "at": [0, -13], "phone": [0, -9], "name": "Wes",
                "opts": {"shirt": "blue", "skin": "deep", "hair": "#2a211b", "face": "right"}},
        "card": {"kind": "NoteCard", "at": [13, 0], "phone": [8, 0], "name": "The card",
                 "opts": {"title": "lamp", "rows": ["name", "bulbs", "shade"]}},
        "machine": {"kind": "LabelMachine", "at": [0, 13], "phone": [0, 8], "name": "Machine", "opts": {"label": "card"}},
    },
    "links": {
        "bc": ["carol", "box"], "wc": ["wes", "carol"], "cc": ["carol", "card"], "mc": ["machine", "carol"],
    },
    "steps": [
        # ---- part 0: a card by hand becomes stale
        {"part": 0, "title": "Wes needs the right card tonight",
         "chips": ["A box and its card", "Carol writes each card", "The card is from before"],
         "show": ALL,
         "beats": [
             B("This is your magic shop. Each trick is in a closed box, and each box has a card with a list of its parts.",
               mark=["box", "card"]),
             B("Carol writes the cards by hand. Wes is a magician, and he has a show tonight.",
               mark=["carol", "wes"]),
             B("Wes reads the card to know what he must bring. He does not open the box before the show.",
               mark=["card"], move=[["wc", "req", 300, "back"]]),
             B("After Carol wrote the card, somebody put one more part into the box: a lamp of forty watts.",
               mark=["box"], set={"box": {"open": True}}, notes=[["left", "a new part: a lamp", "plain"]]),
             B("Nobody told her. The card shows three parts, and Wes brings no cable for the lamp.",
               mark=["card"], set={"card": {"mark": "bad"}}, move=[["wc", "kill", 300, "back"]],
               notes=[["right", "the card: no lamp", "danger"]]),
         ]},
        {"part": 0, "title": "The class has four properties, the card three",
         "chips": ["`fun Lamp.inventoryCard()`", "A list of names by hand", "`watts` is not on the card"],
         "show": ALL, "set": {"card": {"mark": "bad"}},
         "code": {"title": "DriftDemo.kt", "lines": [
             "data class Lamp(", "    val name: String, val bulbs: Int,", "    val shade: String?, val watts: Int)", "",
             "// the card, as it was for the old Lamp", "fun Lamp.inventoryCard(): String =",
             "  \"Lamp: name=$name, bulbs=$bulbs,", "   shade=$shade\""]},
         "beats": [
             B("In the code, the box is a class, and its parts are the properties. The class `Lamp` has four properties.",
               mark=["box"], line=[0, 1, 2], notes=[["left", "the box is a class", "sand"]]),
             B("The property `watts` is new. It is the lamp of the story.",
               mark=["box"], line=[2]),
             B("The card is a function that lists the properties by hand. It is from before `watts`.",
               mark=["card"], line=[5, 6, 7], notes=[["right", "the card is a function", "sand"]]),
             B("The demo `DriftDemo` makes a lamp of forty watts, and prints the lamp and its card. Make a guess: what does the card show?",
               mark=["card"], line=[5]),
         ]},
        {"part": 0, "title": "The compiler finds a lost name, not a missing one",
         "chips": ["`DriftDemo` output", "No warning in the build", "A stale card"],
         "show": ALL, "set": {"card": {"mark": "bad"}},
         "code": {"title": "Output of DriftDemo", "lines": [
             "the lamp: Lamp(name=desk lamp, bulbs=1,", "  shade=null, watts=40)", "its card: Lamp: name=desk lamp,",
             "  bulbs=1, shade=null", "", "// bulbs renamed in the class only:", "Unresolved reference 'bulbs'."]},
         "beats": [
             B("The lamp has forty watts. The card ends with the shade, and the forty watts are not there.",
               mark=["card"], line=[0, 1, 2, 3], notes=[["right", "the card: no watts=40", "danger"]]),
             B("The build gave no warning. Why does the compiler say nothing?",
               mark=["carol"]),
             B("It checks each name that is in the card, and the three names exist. No line says that the card must have all names.",
               mark=["card"], line=[2, 3]),
             B("Now change `bulbs` to `bulbCount` in the class only. The build stops with an unresolved reference.",
               mark=["box"], line=[5, 6], notes=[["left", "Unresolved reference 'bulbs'", "plain"]]),
             B("So the compiler finds a name that goes away. It does not find a name that is missing.",
               mark=["card"]),
             B("A card that does not agree with its class is a stale card. Each new class is one more card that can become stale.",
               mark=["card"], notes=[["right", "a stale card", "sand"]]),
             B("A card by hand is also good code: easy to read, and fast. The problem is the second list of names.",
               mark=["carol"]),
         ]},
        # ---- part 1: reflection
        {"part": 1, "title": "Carol opens the box at each question",
         "chips": ["`type.declaredFields`", "Read the fields at run time", "Slow, and a late error"],
         "show": ALL, "set": {"card": {"title": "cards", "rows": [], "blank": True, "name": "No card"}},
         "code": {"title": "reflectionCard, cut down", "lines": [
             "fun reflectionCard(thing: Any): String {", "  val type = thing.javaClass", "  require(type.isAnnotationPresent(",
             "      Inventory::class.java))", "  val pairs = type.declaredFields", "    .joinToString(\", \") { f ->",
             "      \"${f.name}=${f.get(thing)}\" }", "  return \"${type.simpleName}: $pairs\""]},
         "beats": [
             B("Carol does not trust cards now. When somebody asks, she opens the box and looks.",
               mark=["carol"], set={"box": {"open": True}}, move=[["wc", "ping", 300], ["bc", "ping", 1500]]),
             B("No card can become stale now, because there is no card. Each answer is true.",
               mark=["box"]),
             B("In the code, this is reflection: the program looks at its own classes while it runs. Each JVM has it, in `java.lang.reflect`.",
               mark=["carol"], notes=[["left", "Carol and the open box: reflection", "sand"]]),
             B("`reflectionCard` asks the class for its fields, and reads the name and the value of each field.",
               mark=["box"], line=[4, 5, 6, 7]),
             B("First, it looks for a note on the class. An annotation is a note on a class, a function or a property, written with an at sign.",
               mark=["box"], line=[2, 3], notes=[["right", "@Inventory: a note", "plain"]]),
             B("An annotation does nothing alone. Some tool must read it, and here the tool is this function, at run time.",
               mark=["carol"], line=[2, 3]),
             B("So the annotation must stay in the class file. In Kotlin, the retention RUNTIME puts it there.",
               mark=["box"], line=[3]),
         ]},
        {"part": 1, "title": "Reflection was about ten times as slow",
         "chips": ["`ReflectionCostDemo`", "The same card, two ways", "A late error, no fixed order"],
         "show": ALL, "set": {"card": {"title": "cards", "rows": [], "blank": True, "name": "No card"}, "box": {"open": True}},
         "code": {"title": "Output of ReflectionCostDemo", "lines": [
             "the same card: true", "first call:", "  hand-written    4,302,958 ns", "  reflection     35,583,042 ns",
             "round 3 per call:", "  hand-written           17 ns", "  reflection            221 ns"]},
         "beats": [
             B("Before a show, many people ask, and Carol opens the same box again and again.",
               mark=["box"], move=[["bc", "ping", 200], ["bc", "ping", 1400], ["bc", "ping", 2600]]),
             B("`ReflectionCostDemo` makes the same card in the two ways, and takes the time. Both cards are the same.",
               mark=["card"], line=[0]),
             B("Make a guess: how much slower is the card by reflection?",
               mark=["carol"]),
             B("In round three, a card by hand took seventeen nanoseconds. The card by reflection took two hundred twenty-one nanoseconds.",
               mark=["carol"], line=[4, 5, 6], notes=[["left", "by hand 17 ns", "mint"], ["right", "reflection 221 ns", "danger"]]),
             B("In six runs, reflection was at least three times as slow in each round, and usually about ten times.",
               mark=["carol"], notes=[["right", "usually about 10 times", "danger"]]),
             B("For a family with two hundred boxes, that is no problem. For a program that makes a million cards in a second, it is.",
               mark=["box"]),
             B("Reflection has two more limits. A class with no note fails only when the line runs, and here that is on the stage.",
               mark=["wes"], notes=[["left", "Wardrobe has no @Inventory note", "danger"]]),
             B("And the order of the fields is no promise. The documentation says that they are not sorted.",
               mark=["box"]),
         ]},
        # ---- part 2: a processor writes the card in the build
        {"part": 2, "title": "A machine prints each card before the shop opens",
         "chips": ["`@Inventory` on four classes", "A program that runs in the build", "No card by hand"],
         "show": ALL + ["machine"],
         "code": {"title": "MoveMate.kt", "lines": [
             "@Inventory", "data class Lamp(val name: String,", "  val bulbs: Int, val shade: String?)", "",
             "@Inventory", "class Bookshelf(val shelves: Int,", "  val books: List<String>)",
             "$ ./gradlew :ksp:app:kspL01Kotlin"]},
         "beats": [
             B("Can somebody look into each box only one time, before the shop opens? Yes: a machine.",
               mark=["machine"]),
             B("Early in the morning, the machine looks into each box with a note, and prints a card for it.",
               mark=["machine"], move=[["mc", "mine", 300], ["cc", "mine", 1500]], set=NEW),
             B("In the code, the morning is the build: all the work from your source files to a program that can run.",
               mark=["carol"], notes=[["left", "the morning is the build", "sand"]]),
             B("The machine is an annotation processor. It finds each declaration with a given annotation, and writes new files from it.",
               mark=["machine"], line=[0, 4], notes=[["right", "the machine is a processor", "sand"]]),
             B("A declaration is a thing with a name in your code: a class, a property or a function.",
               mark=["box"], line=[1, 2]),
             B("KSP, Kotlin Symbol Processing, is a tool from Google. It runs such processors on Kotlin code.",
               mark=["machine"]),
             B("The project has four classes with the annotation `Inventory`, and no card. You run the task of KSP.",
               mark=["machine"], line=[7], notes=[["left", "four classes, no card", "plain"]]),
         ]},
        {"part": 2, "title": "The printed card is an ordinary Kotlin file",
         "chips": ["`LampInventoryCard.kt`", "The compiler checks it", "An edit in it is lost"],
         "show": ALL + ["machine"], "set": NEW,
         "code": {"title": "LampInventoryCard.kt", "lines": [
             "// Generated by InventoryProcessor", "//   from Lamp. Do not edit.", "package workbench.ksp.app.l01",
             "fun Lamp.inventoryCard(): String =", "  \"Lamp: name=$name, bulbs=$bulbs,", "   shade=$shade\"",
             "// from Java:", "LampInventoryCardKt.inventoryCard(lamp)"]},
         "beats": [
             B("Now there are four new files, one for each class. This is the card of the lamp.",
               mark=["card"], line=[3, 4, 5]),
             B("It is an ordinary Kotlin file. The compiler checks it as it checks your own code, and Java can call it too.",
               mark=["card"], line=[6, 7]),
             B("Carol puts a new part into the box. After the next print, the new card has it, and nobody wrote it.",
               mark=["card"], move=[["mc", "mine", 300]], notes=[["right", "the new card: watts=$watts", "mint"]]),
             B("In the code, you add `watts` to `Lamp` and run the task again. The card then ends with `watts`.",
               mark=["box"], line=[4, 5]),
             B("Do not write on a printed card. A comment in the file was gone after the next run.",
               mark=["card"], line=[0, 1], notes=[["left", "Generated ... Do not edit.", "plain"]]),
             B("The first line names the class of the card. If the card is wrong, correct the class or the processor.",
               mark=["machine"], line=[0, 1]),
         ]},
        # ---- part 3: KSP is one task, before the compiler
        {"part": 3, "title": "The machine works before the door opens",
         "chips": ["`./gradlew ... -m`", "Four tasks in order", "KSP before the compiler"],
         "show": ALL + ["machine"], "set": NEW,
         "code": {"title": "Output of gradlew -m, cut down", "lines": [
             "$ ./gradlew :ksp:app:compileL01Kotlin -m", ":ksp:compileSolutionKotlin SKIPPED", ":ksp:l02SolutionJar SKIPPED",
             ":ksp:app:kspL01Kotlin SKIPPED", ":ksp:app:compileL01Kotlin SKIPPED"]},
         "beats": [
             B("The machine works before the door opens, and never after. Wes waits outside.",
               mark=["wes"]),
             B("First, somebody builds the machine. Then it prints the cards, and only then Carol packs boxes and cards together.",
               mark=["machine"], move=[["mc", "mine", 400], ["cc", "mine", 1600]]),
             B("In the code, these steps are tasks of Gradle. A task is one step of the build.",
               mark=["carol"], notes=[["left", "a step is a Gradle task", "sand"]]),
             B("With the option minus m, Gradle prints the tasks and does not run them.",
               mark=["carol"], line=[0]),
             B("Gradle compiles the processor first, because it is a program. Then it packs the processor into a jar file.",
               mark=["machine"], line=[1, 2]),
             B("Then KSP runs the processor on your files, and it writes the cards.",
               mark=["machine"], line=[3], notes=[["right", "kspL01Kotlin", "plain"]]),
             B("Last, the Kotlin compiler compiles your files and the cards together.",
               mark=["carol"], line=[4], notes=[["right", "then compileL01Kotlin", "mint"]]),
             B("In an ordinary project, the two tasks are `kspKotlin` and `compileKotlin`.",
               voice="In an ordinary project, the two tasks are K S P Kotlin and compile Kotlin.",
               mark=["carol"], line=[3, 4]),
         ]},
        {"part": 3, "title": "The printed cards have their own drawer",
         "chips": ["`build/generated/ksp/`", "Never in `src`", "An error before the first build"],
         "show": ALL + ["machine"], "set": NEW,
         "code": {"title": "The path of a card", "lines": [
             "labs/ksp/app/                 the module", "  build/generated/ksp/        KSP",
             "    l01/kotlin/               source set", "      workbench/ksp/app/l01/  the package",
             "        LampInventoryCard.kt"]},
         "beats": [
             B("The printed cards have their own drawer. Look for them in the build folder, and not between your own papers.",
               mark=["card"], line=[1], notes=[["right", "build/generated/ksp/", "mint"]]),
             B("The generated files are never in the folder `src`, because that folder is yours.",
               mark=["box"], line=[0, 1]),
             B("The path has four pieces: the module, the folder of KSP, the source set and the language, and the package.",
               mark=["card"], line=[0, 1, 2, 3, 4]),
             B("A source set is a folder of source files that Gradle compiles together. In an ordinary project, it is main.",
               mark=["carol"], line=[2]),
             B("Before the first build, an editor can show the card function as an error. The file does not exist yet, so run the KSP task one time.",
               mark=["card"], notes=[["left", "no file before the first run", "plain"]]),
             B("KSP is not a part of the Kotlin compiler. It runs in the Gradle daemon, the process that Gradle keeps between builds.",
               mark=["machine"]),
             B("So KSP has its own version. The labs have KSP two point three point fourteen, and Kotlin two point four point twenty-one.",
               mark=["machine"], notes=[["left", "KSP 2.3.14, Kotlin 2.4.21", "plain"]]),
         ]},
        # ---- part 4: what a processor cannot do
        {"part": 4, "title": "The machine reads the labels, not the trick",
         "chips": ["`LimitsDemo`", "Names and types, no body", "No 60 in the output"],
         "show": ALL + ["machine"], "set": NEW,
         "flat": {"code": {"title": "Mirror.kt, and the output of LimitsDemo", "lines": [
             "class Mirror(val widthCm: Int, val heightCm: Int = 60) {",
             "    fun areaCm2(): Int = widthCm * heightCm", "}", "",
             "// all that the processor gets:", "class Mirror", "  property widthCm: Int", "  property heightCm: Int",
             "  parameter widthCm: Int, hasDefault=false", "  parameter heightCm: Int, hasDefault=true",
             "  function areaCm2(): Int"]}},
         "beats": [
             B("The machine sees the names of the parts. It does not see how the trick works, and Wes is happy about that.",
               line=[0, 1]),
             B("`LimitsDemo` gives the class `Mirror` to a small processor. The processor prints all that it gets about the class.",
               line=[0, 1, 2]),
             B("The property `heightCm` has the default value sixty. Make a guess: does the number sixty come out?",
               voice="The property height centimeters has the default value sixty. Make a guess: does the number sixty come out?",
               line=[0]),
             B("No. The processor knows that a default value exists, and it does not know the sixty.",
               line=[9]),
             B("It knows that `areaCm2` gives an `Int`, and it does not know the multiplication.",
               voice="It knows that area gives an Int, and it does not know the multiplication.",
               line=[1, 10]),
             B("So ask a processor for names and types. Do not ask it for the code in a function.",
               line=[5, 6, 7, 8, 9, 10]),
         ]},
        {"part": 4, "title": "It lays a new card next to the box",
         "chips": ["An extension function", "No change of your file", "`javac` since Java 6"],
         "show": ALL + ["machine"], "set": NEW,
         "code": {"title": "The two calls of the card", "lines": [
             "// Kotlin: an extension function", "lamp.inventoryCard()", "",
             "// Java: a static method of a new class", "LampInventoryCard.inventoryCard(lamp)"]},
         "beats": [
             B("The machine cannot put a thing into your box. It can only lay a new card next to it.",
               mark=["card"], move=[["mc", "mine", 300], ["cc", "mine", 1500]]),
             B("In the code, a processor cannot change a file that you wrote. It can only add new files.",
               mark=["machine"], notes=[["left", "it only adds files", "plain"]]),
             B("So the card is an extension function in its own file. You call it on the lamp, and the class did not change.",
               mark=["box"], line=[0, 1], notes=[["right", "lamp.inventoryCard()", "mint"]]),
             B("Java has the same idea, and it is older. The Java compiler can run annotation processors since Java six.",
               mark=["machine"], line=[3]),
             B("A Java processor also gets the names and the types, and no body. Its card is a static method in a new class.",
               mark=["card"], line=[3, 4]),
             B("If you must change a class, a processor is the wrong tool. Then you need a compiler plugin.",
               mark=["box"]),
         ]},
        # ---- part 5: which of the three
        {"part": 5, "title": "Who writes the card, and when?",
         "chips": ["By hand, reflection, processor", "Six properties of each way", "One more step in the build"],
         "show": ALL + ["machine"], "set": NEW,
         "flat": {"code": {"title": "Three ways to write the card", "lines": [
             "                 by hand       reflection    processor",
             "who writes it    you           nobody        a program",
             "when             before the    at each call  in the build",
             "                   build",
             "a new property   is missing    is there      is there",
             "one card         15-73 ns      191-575 ns    as by hand",
             "a wrong class    not at all    when the      in the build",
             "  fails                          line runs",
             "cost for you     a second      none          one more step",
             "                   list of names               in the build"]}},
         "beats": [
             B("The three ways differ in one thing: who writes the card, and when.",
               line=[0, 1, 2, 3]),
             B("A card by hand misses a new property. Reflection and a processor both have it.",
               line=[4]),
             B("The processor writes the same code as a card by hand, so its card is as fast.",
               line=[5]),
             B("With a processor, a wrong class fails in the build. With reflection, it fails when the line runs.",
               line=[6, 7]),
             B("A processor has a cost too. Each build has one more task.",
               line=[8, 9]),
             B("And a new colleague must learn where the functions come from, because no file in `src` has them.",
               line=[8, 9]),
         ]},
        {"part": 5, "title": "One box, a strange box, or a full shelf",
         "chips": ["Three questions", "A test helper: reflection", "A machine for one card"],
         "show": ALL + ["machine"], "set": NEW,
         "beats": [
             B("For one box or two, Carol writes the card by hand, before the machine is warm. In the code, add a test too.",
               mark=["carol"], notes=[["left", "one class or two: by hand", "plain"]]),
             B("If a visitor brings a strange box, she opens it and looks. Take reflection for classes that you do not own.",
               mark=["box"], set={"box": {"open": True}}, move=[["bc", "ping", 300]]),
             B("A processor reads only the source that it gets in the build. Classes that come at run time need reflection.",
               mark=["machine"]),
             B("A test helper is a good example. It prints any object fifty times in a test run, and fifty times two hundred twenty-one nanoseconds is nothing.",
               mark=["box"]),
             B("For a full shelf with the same type of card, take the machine. A processor also stops the build at a mistake.",
               mark=["machine"], notes=[["right", "many classes: a processor", "mint"]]),
             B("Kotlin can also run a processor for Java, with kapt. It writes a Java outline of each Kotlin class first.",
               mark=["machine"]),
             B("The README of KSP says that a KSP processor can run up to two times faster. This is not measured on the test Mac.",
               mark=["machine"]),
         ]},
        {"part": 5, "title": "The cable comes, and the lamp goes on",
         "chips": ["The card from the machine", "A list of names by hand", "Which list is yours?"],
         "show": ALL + ["machine"], "set": NEW,
         "beats": [
             B("It is evening. Wes reads his printed card, and it shows the lamp.",
               mark=["card"], move=[["wc", "req", 300, "back"]]),
             B("He takes a cable with him, and on the stage, the lamp goes on.",
               mark=["wes"]),
             B("The machine read each box one time, in the morning. No card was stale, and nobody opened a box on the stage.",
               mark=["machine"]),
             B("In your code, look for each function that lists the properties of a class by hand.",
               mark=["card"], notes=[["left", "a list of names by hand?", "sand"]]),
             B("Ask who writes that list, and when. A mistake in the build stops you, and not your user.",
               mark=["carol"], notes=[["right", "who writes it, and when?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/ksp-01.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
