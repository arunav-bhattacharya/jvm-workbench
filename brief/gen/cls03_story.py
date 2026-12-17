#!/usr/bin/env python3
"""The story video of cls-03, "invokedynamic: how lambdas and string concatenation compile": writes
content/story/cls-03.json (rules: brief/STORY.md).

The plan:
- The place: your school musical, at the last rehearsal and then the show.
- The people: Shirley at the light desk (the thread that runs a line), Roland the director (the bootstrap method), and
  the smallest singer (the user who waits for the first run of a line).
- The stake: the smallest singer begins her only song, and she stands in the dark, because one line of the cue book
  says only: ask the director.
- The steps of the idea: invokedynamic asks its bootstrap method one time, and then keeps the call site (a sequence
  diagram, then FirstUseDemo); a lambda becomes a private body method, one invokedynamic and a hidden class; a lambda
  that captures a value costs one object for each run of the line; a text with + becomes a recipe with slots; records
  and type switches ask the JDK too, and a Kotlin data class does not; you can call a bootstrap method with your own
  code (the six parts of the lesson, in order).
- The first fix that fails: a new slip for each light with its own delay fills the desk; a list of thanks built with
  + in a loop copies the full text in each turn.
- The turn: Roland answers one time, and the answer stays in ink; one slip for a light that captures nothing; a
  StringBuilder for the loop; Shirley asks the six questions herself.
- The real thing: delay and early, the javap lines of delay and lambda$delay$0, the bootstrap arguments, the hidden
  class, CaptureCostDemo (0 and 16 bytes), fire and its recipe, the record toString, the type switch, ByHandDemo.
- The cost or the limit: the first run is slow (770 to 930 microseconds against about one); a captured value costs
  16 bytes for each run; a lambda that reads a field keeps the full object; no promise for == on lambdas.
- The return: the show begins, and the singer stands in the light from her first word. In your code, look for a line
  that asks at its first run, and for a lambda that captures in a hot loop.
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


FIRST = seq(["the line", "JVM", "LambdaMetafactory", "target"], [
    {"from": "the line", "to": "JVM", "label": "first run"},
    {"from": "JVM", "to": "LambdaMetafactory", "label": "metafactory(...)"},
    {"from": "LambdaMetafactory", "to": "JVM", "label": "a CallSite", "kind": "reply"},
    {"from": "JVM", "to": "JVM", "label": "link the line"},
    {"from": "JVM", "to": "target", "label": "call the target"},
    {"from": "the line", "to": "target", "label": "second run: direct"},
], label="A sequence diagram: at the first run, the JVM calls LambdaMetafactory, gets a CallSite, links the line and "
         "calls the target. At the second run, the line calls the target directly.")

BASE = ["singer", "shirley", "roland", "book"]

STORY = {
    "slug": "cls-03", "lesson": "cls-03", "section": 0,
    "title": "Ask the director one time: how invokedynamic links a line",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric school stage. Shirley sits behind a light desk with sliders. The smallest singer in a star "
           "dress stands on a round stage with one lamp. Roland, the director, and an open cue book on a stand are near.",
    "legend": [["a question", "req"], ["an answer", "back"], ["a light", "write"], ["a new slip", "msg"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-190, -186]}, "right": {"wide": [190, -186]},
        "low": {"wide": [0, 196]},
    },
    "things": {
        "singer": {"kind": "SoloStage", "at": [-13, 0], "name": "Smallest singer", "tag": "over"},
        "shirley": {"kind": "LightDesk", "at": [0, 0], "name": "Shirley",
                    "opts": {"shirt": "blue", "skin": "light", "hair": "#8d8790", "glasses": True, "face": "left"}},
        "roland": {"kind": "Person", "at": [13, 0], "name": "Roland",
                   "opts": {"shirt": "purple", "skin": "deep", "hair": "#2a211b", "face": "left"}},
        "book": {"kind": "LogStand", "at": [0, 13], "name": "Cue book", "tag": "over", "opts": {"lines": 4}},
        "card": {"kind": "StepCard", "at": [0, -13], "name": "Light card"},
        "slips": {"kind": "SlipPin", "at": [0, -13], "name": "Used slips", "opts": {"slips": [" ", " ", " "]}},
        "poster": {"kind": "OrderPaper", "at": [0, -13], "name": "Text with gaps", "opts": {"lines": 3}},
        "cast": {"kind": "NameList", "at": [0, -13], "name": "Cast list", "opts": {"lines": 5}},
        "tools": {"kind": "Form", "at": [0, -13], "name": "Six questions", "opts": {"rows": [{}, {}, {}, {}]}},
    },
    "links": {
        "ss": ["shirley", "singer"], "bs": ["book", "shirley"], "sr": ["shirley", "roland"], "cs": ["card", "shirley"],
        "ps": ["slips", "shirley"], "ts": ["poster", "shirley"], "as": ["cast", "shirley"], "fs": ["tools", "shirley"],
    },
    "steps": [
        # ---- part 0: invokedynamic asks for its target one time
        {"part": 0, "title": "The light comes late at the first song",
         "chips": ["The last rehearsal", "One line says: ask Roland", "A singer in the dark"],
         "show": BASE, "set": {"singer": {"light": False}},
         "beats": [
             B("It is the last rehearsal of your school musical. The smallest singer begins her only song, and she stands in the dark.",
               mark=["singer"], notes=[["left", "a singer in the dark", "danger"]]),
             B("Most lines in the cue book of Shirley are complete. But this line says only: ask the director.",
               mark=["book"], move=[["bs", "req", 300]]),
             B("So she runs to Roland. He decides, and she writes his answer in ink on the page.",
               mark=["roland"], move=[["sr", "req", 0], ["sr", "back", 1300, "back"]], notes=[["right", "the answer, in ink", "plain"]]),
             B("The second time, she reads the ink, and the light is there at once.",
               mark=["singer"], set={"singer": {"light": True}, "shirley": {"on": 2}}, move=[["ss", "write", 300]]),
         ]},
        {"part": 0, "title": "A lambda line names a bootstrap method",
         "chips": ["`delay(5)` and `early(2)`", "`invokedynamic`", "A slow first run"],
         "show": BASE, "set": {"singer": {"light": True}, "shirley": {"on": 2}},
         "code": {"title": "IndyTour.java and .kt", "lines": [
             "IntUnaryOperator delay(int extra) {",
             "  return s -> s + extra; }",
             "IntUnaryOperator early(int less) {",
             "  return s -> s - less; }",
             "",
             "fun delay(extra: Int): (Int) -> Int =",
             "  { s -> s + extra }"]},
         "beats": [
             B("In the code, the theatre delays its light cues. `delay` of five gives a function that adds five seconds to the time of a cue.",
               "In the code, the theatre delays its light cues. Delay of five gives a function that adds five seconds to the time of a cue.",
               mark=["shirley"], line=[0, 1]),
             B("Each lambda line becomes the instruction `invokedynamic`. Kotlin gives the same instruction.",
               "Each lambda line becomes the instruction invoke dynamic. Kotlin gives the same instruction.",
               mark=["book"], line=[1, 3, 6], notes=[["left", "the line: invokedynamic", "sand"]]),
             B("The other call instructions name a method of a class. This one names only a name, a type, and a bootstrap method.",
               mark=["book"]),
             B("A bootstrap method is library code that finds the target of the call. Roland is the bootstrap method.",
               mark=["roland"], notes=[["right", "Roland: bootstrap method", "sand"]]),
         ]},
        {"part": 0, "title": "The first run links the line, one time",
         "chips": ["`LambdaMetafactory`", "A `CallSite` and a method handle", "Several threads link at once"],
         "flat": {"svg": FIRST},
         "beats": [
             B("Here is the order at the first run of the line.", n=1, hi=["m0"]),
             B("The Java Virtual Machine calls the bootstrap method. For a lambda, it is `LambdaMetafactory.metafactory` in the JDK.",
               "The Java Virtual Machine calls the bootstrap method. For a lambda, it is the lambda meta factory in the J D K.",
               n=2, hi=["m1", "p:LambdaMetafactory"]),
             B("The bootstrap method gives back a call site: an object that holds the target.",
               n=3, hi=["m2"]),
             B("The JVM links the instruction to this call site, and calls the target.",
               "The J V M links the instruction to this call site, and calls the target.", n=5, hi=["m3", "m4"]),
             B("The target is a method handle: a reference to a method, with its exact types.", n=5, hi=["p:target"]),
             B("At the second run, the JVM calls the target directly, and nobody asks again.",
               "At the second run, the J V M calls the target directly, and nobody asks again.", n=6, hi=["m5"]),
         ]},
        {"part": 0, "title": "Two lines, two classes, one slow first run",
         "chips": ["`FirstUseDemo`", "770 to 930 µs, then about 1", "Many threads at the first run"],
         "show": BASE, "set": {"singer": {"light": True}, "shirley": {"on": 2}},
         "code": {"title": "Output of FirstUseDemo", "lines": [
             "run 1",
             "  load FirstUseDemo$$Lambda",
             "  delay: 772.917 microseconds, 90 -> 91",
             "  load FirstUseDemo$$Lambda",
             "  early: 90 -> 89",
             "run 2",
             "  delay: 1.167 microseconds, 90 -> 92",
             "run 3: delay: 0.5 microseconds"]},
         "beats": [
             B("A demo runs the two lines three times, and prints each class that the JDK makes for them.",
               "A demo runs the two lines three times, and prints each class that the J D K makes for them.",
               mark=["book"], line=[0]),
             B("Make a guess: how many classes come, and when?", mark=["roland"]),
             B("Two lines of source gave two classes, both in the first run. Each line links only for itself.",
               mark=["book"], line=[1, 3], notes=[["left", "one class for each line", "plain"]]),
             B("The first run of `delay` took seven hundred seventy to nine hundred thirty microseconds. The second took about one.",
               "The first run of delay took seven hundred seventy to nine hundred thirty microseconds. The second took about one.",
               mark=["singer"], line=[2, 6, 7], notes=[["right", "first 770–930 µs, then 1", "danger"]]),
             B("The first time also has the start of the lambda code of the JDK in it. Your numbers will be different.",
               "The first time also has the start of the lambda code of the J D K in it. Your numbers can be different.",
               mark=["roland"]),
             B("One exception: when several threads do the first run together, the bootstrap method can run in each. The JVM then keeps one answer.",
               "One exception: when several threads do the first run together, the bootstrap method can run in each. The J V M then keeps one answer.",
               mark=["shirley"]),
         ]},
        # ---- part 1: a lambda becomes a private method and one instruction
        {"part": 1, "title": "The steps are on a card at the back",
         "chips": ["`lambda$delay$0`", "The captured value comes first", "Not the type of your lambda"],
         "show": BASE + ["card"], "set": {"singer": {"light": True}, "shirley": {"on": 2}},
         "code": {"title": "javap -c -p IndyTour", "lines": [
             "static IntUnaryOperator delay(int);",
             "  0: iload_0",
             "  1: invokedynamic #11, 0",
             "     // applyAsInt:(I)IntUnaryOperator",
             "  6: areturn",
             "private static int lambda$delay$0(int, int);",
             "  0: iload_1    1: iload_0",
             "  2: iadd       3: ireturn"]},
         "beats": [
             B("But where does Roland get his answer? The steps for this light are on a card at the end of the book.",
               mark=["card"], move=[["cs", "req", 300]]),
             B("The line only tells him which card.", mark=["book"]),
             B("In the code, the card is a private method with the body of your lambda. Its name is `lambda$delay$0`.",
               "In the code, the card is a private method with the body of your lambda. Its name is lambda dollar delay dollar zero.",
               mark=["card"], line=[5, 6, 7], notes=[["left", "the card: the body method", "sand"]]),
             B("The body method has two parameters, and your lambda has one. The first is `extra`.",
               "The body method has two parameters, and your lambda has one. The first is extra.",
               mark=["card"], line=[5]),
             B("To capture a value is to store it inside the lambda, from the code around it. A captured value always comes first.",
               mark=["card"], line=[5, 6]),
             B("The type in the instruction tells what it takes from the stack and gives back: an `int` in, an operator out.",
               "The type in the instruction tells what it takes from the stack and gives back: an int in, an operator out.",
               mark=["book"], line=[2, 3]),
         ]},
        {"part": 1, "title": "Roland builds a switch on no list",
         "chips": ["Three bootstrap arguments", "A hidden class", "`Class.forName` does not find it"],
         "show": BASE + ["card"], "set": {"singer": {"light": True}, "shirley": {"on": 2}},
         "code": {"title": "javap -v: the bootstrap table", "lines": [
             "1: ... LambdaMetafactory.metafactory",
             "  (I)I   the method of the interface",
             "  ...lambda$delay$0:(II)I   the body",
             "  (I)I   the types of this lambda",
             "",
             "IndyTour$$Lambda/0x0000400000010210",
             "Class.forName(that name)",
             "  -> ClassNotFoundException"]},
         "beats": [
             B("Roland takes the card, and builds a small switch from it. The switch is on no list of the school.",
               mark=["roland"], move=[["sr", "back", 300, "back"]]),
             B("In the code, the end of `javap -v` has three arguments for the bootstrap method: the interface method, the body, and the types.",
               "In the code, java p dash v lists three arguments for the bootstrap method: the interface method, the body, and the types.",
               mark=["book"], line=[0, 1, 2, 3]),
             B("With them, the JDK makes a class at the first run. It is a hidden class: no class loader can find it by its name.",
               "With them, the J D K makes a class at the first run. It is a hidden class: no class loader can find it by its name.",
               mark=["roland"], line=[5, 6, 7], notes=[["right", "the switch: a hidden class", "sand"]]),
             B("The class belongs to the nest of `IndyTour`, so it can call the private body.",
               "The class belongs to the nest of indy tour, so it can call the private body.", mark=["card"]),
             B("That is why a lambda has no class file of its own. The build folder has no `IndyTour$1.class`.",
               "That is why a lambda has no class file of its own. The build folder has no indy tour dollar one class file.",
               mark=["book"]),
             B("Kotlin does the same since version two. One exception: for a function reference such as `::addSeconds`, `kotlinc` wrote a normal class file.",
               "Kotlin does the same since version two. One exception: for a function reference to add seconds, Kotlin c wrote a normal class file.",
               mark=["book"]),
         ]},
        # ---- part 2: a captured value costs one object for each run of the line
        {"part": 2, "title": "Each light with its own number needs a slip",
         "chips": ["`CaptureCostDemo`", "0 bytes or 16 bytes", "A full desk"],
         "show": BASE + ["slips"], "set": {"singer": {"light": True}, "shirley": {"on": 2, "slips": 1}},
         "code": {"title": "CaptureCostDemo", "lines": [
             "IntUnaryOperator plusFive() {",
             "  return s -> s + 5; }     // nothing",
             "IntUnaryOperator delay(int extra) {",
             "  return s -> s + extra; } // one int",
             "",
             "1,000,000 runs of each line:",
             "  s -> s + 5        0 bytes a run",
             "  s -> s + extra   16 bytes a run"]},
         "beats": [
             B("Then comes the song with the thunder. The delay is different each time, so Shirley writes a new slip for each light.",
               mark=["shirley"], set={"shirley": {"slips": 3}}, move=[["ps", "msg", 300]]),
             B("After one song, the desk is full of slips.",
               mark=["slips"], set={"shirley": {"slips": 5}}, notes=[["left", "a slip for each light", "danger"]]),
             B("In the code, the slip is an object with the captured value. A demo runs two lines one million times each.",
               mark=["slips"], line=[0, 1, 2, 3, 5], notes=[["right", "a slip: one object", "sand"]]),
             B("Make a guess: how many bytes does each run of each line ask for?", mark=["shirley"]),
             B("The lambda that captures nothing asked for zero bytes. It is one object for ever.",
               mark=["shirley"], line=[6]),
             B("The lambda that captures one `int` asked for sixteen bytes at each run. Kotlin gave the same two numbers.",
               "The lambda that captures one int asked for sixteen bytes at each run. Kotlin gave the same two numbers.",
               mark=["slips"], line=[7]),
             B("A call of a finished lambda gives no new object. So the cost is where you write the lambda, and not where you call it.",
               mark=["shirley"], notes=[["low", "cost: where you write it", "plain"]]),
             B("Sixteen bytes are little. Change code for this only when a profile shows it.", mark=["shirley"]),
         ]},
        {"part": 2, "title": "One slip holds the full costume box",
         "chips": ["A lambda reads a field", "It captures `this`", "No promise for `==`"],
         "show": BASE + ["slips"], "set": {"singer": {"light": True}, "shirley": {"on": 2, "slips": 2}},
         "code": {"title": "What a lambda captures", "lines": [
             "// the body reads a field:",
             "//   it captures this, the full object",
             "",
             "greeter() == greeter()   // true here,",
             "  // but no promise: do not compare",
             "",
             "list.forEach { ... }",
             "  // inline: no lambda object at all"]},
         "beats": [
             B("One slip holds more than a number. It holds the full costume box, because the light reads a field of the box.",
               mark=["slips"], notes=[["left", "one slip, a full box", "danger"]]),
             B("In the code, a lambda that reads a field reads it through `this`. So it captures `this`, the full object.",
               "In the code, a lambda that reads a field reads it through this. So it captures this, the full object.",
               mark=["slips"], line=[0, 1]),
             B("As long as the lambda lives, the garbage collector keeps that object.",
               mark=["slips"], line=[1]),
             B("Do not compare two lambdas with two equal signs. On the test Mac, the result was true, but the documentation gives no promise.",
               mark=["shirley"], line=[3, 4]),
             B("In Kotlin, `forEach` makes no lambda object at all. It is an inline function, so the compiler copies the body into your loop.",
               "In Kotlin, for each makes no lambda object at all. It is an inline function, so the compiler copies the body into your loop.",
               mark=["shirley"], line=[6, 7], notes=[["right", "inline: no object", "mint"]]),
         ]},
        # ---- part 3: a text with + becomes a recipe with slots
        {"part": 3, "title": "The text for the wall has gaps",
         "chips": ["`name + \" at \" + seconds + \" s\"`", "`makeConcatWithConstants`", "A `StringBuilder` by hand"],
         "show": BASE + ["poster"], "set": {"singer": {"light": True}, "shirley": {"on": 2}},
         "code": {"title": "fire() and javap -c", "lines": [
             "void fire(String name, int seconds) {",
             "  System.out.println(name + \" at \"",
             "      + seconds + \" s\"); }",
             "3: aload_1",
             "4: iload_2",
             "5: invokedynamic #13, 0",
             "   // makeConcatWithConstants:",
             "   //   (String, int) -> String"]},
         "beats": [
             B("On the wall, the audience reads each song and its time. The text has two gaps.",
               mark=["poster"], move=[["ts", "req", 300]], notes=[["left", "a text with two gaps", "plain"]]),
             B("Roland chooses how to fill them, one time. A new director can find a faster way, and the book stays the same.",
               mark=["roland"]),
             B("In the code, the light desk prints the name of a cue and its seconds. One plus expression becomes one `invokedynamic`.",
               "In the code, the light desk prints the name of a cue and its seconds. One plus expression becomes one invoke dynamic.",
               mark=["poster"], line=[0, 1, 2, 5]),
             B("The values go on the operand stack, and the type names them: a `String` and an `int`.",
               "The values go on the operand stack, and the type names them: a String and an int.",
               mark=["shirley"], line=[3, 4, 6, 7]),
             B("The fixed parts of the text are an argument for the bootstrap method. That argument is the recipe.",
               mark=["poster"], notes=[["right", "the gaps: the recipe", "sand"]]),
         ]},
        {"part": 3, "title": "A recipe today, and a loop that copies",
         "chips": ["`\\u0001 at \\u0001 s`", "`--release 8`: a `StringBuilder`", "`+` in a loop"],
         "show": BASE + ["poster"], "set": {"singer": {"light": True}, "shirley": {"on": 2}},
         "code": {"title": "The recipe, and the old way", "lines": [
             "recipe: \\u0001 at \\u0001 s",
             "",
             "javac --release 8, kotlinc default:",
             "  new StringBuilder, append, toString",
             "",
             "for (String name : names)",
             "  line = line + name + \", \";",
             "// use StringBuilder or String.join"]},
         "beats": [
             B("Each backslash u one in the recipe is a slot for one value. The recipe of the Kotlin template is the same text.",
               mark=["poster"], line=[0]),
             B("Older class files do not have this. For Java eight, the compilers write a `StringBuilder`, an `append` for each part, and `toString`.",
               "Older class files do not have this. For Java eight, the compilers write a string builder, an append for each part, and to string.",
               mark=["book"], line=[2, 3]),
             B("And `kotlinc` with no target flag writes for Java eight too.",
               "And Kotlin c with no target flag writes for Java eight too.", mark=["book"], line=[2]),
             B("The gain: the recipe says what the text is, and not how to make it. A new JDK can find a faster way, and your old class file uses it.",
               "The gain: the recipe says what the text is, and not how to make it. A new J D K can find a faster way, and your old class file uses it.",
               mark=["roland"], line=[0], notes=[["left", "new JDK, faster way", "mint"]]),
             B("Then comes the long list of thanks, one name in each turn. Each turn copies the full text again.",
               mark=["poster"], line=[5, 6], notes=[["right", "a copy in each turn", "danger"]]),
             B("For such a loop, use a `StringBuilder`, `String.join` or `joinToString`. No compiler joins the turns for you.",
               "For such a loop, use a string builder, string join, or join to string. No compiler joins the turns for you.",
               mark=["shirley"], line=[7]),
         ]},
        # ---- part 4: records and type switches ask the JDK too
        {"part": 4, "title": "Your list asks Roland; the guest page does not",
         "chips": ["`record Cue`", "`ObjectMethods.bootstrap`", "A data class writes its own"],
         "show": BASE + ["cast"], "set": {"singer": {"light": True}, "shirley": {"on": 2}},
         "code": {"title": "javap -c: record Cue", "lines": [
             "record Cue(String name, int seconds)",
             "public final String toString();",
             "  0: aload_0",
             "  1: invokedynamic #17, 0 // toString",
             "  6: areturn",
             "",
             "Cue[name=thunder, seconds=90]",
             "KCue(name=thunder, seconds=90)"]},
         "beats": [
             B("The programme needs one line for each person. Your page says: here are the fields, ask Roland.",
               mark=["cast"], move=[["as", "req", 300]]),
             B("The guest band brings its own page, and each line is complete. Both look the same, but a different person wrote the words.",
               mark=["cast"], notes=[["left", "same look, other writer", "plain"]]),
             B("In the code, `toString` of a record is almost empty: one `invokedynamic` with the record.",
               "In the code, to string of a record is almost empty: one invoke dynamic with the record.",
               mark=["book"], line=[0, 1, 2, 3, 4]),
             B("`hashCode` and `equals` have the same form. `ObjectMethods.bootstrap` gets the class, the field names, and a handle for each field.",
               "Hash code and equals have the same form. Object methods bootstrap gets the class, the field names, and a handle for each field.",
               mark=["roland"], line=[3], notes=[["right", "the record asks the JDK", "sand"]]),
             B("A Kotlin data class goes the other way. `kotlinc` writes the methods itself, and `hashCode` is a multiply by thirty-one and an add.",
               "A Kotlin data class goes the other way. Kotlin c writes the methods itself, and hash code is a multiply by thirty-one and an add.",
               mark=["cast"]),
             B("The results look the same. A record keeps its code in the JDK, and a data class keeps it in your class file.",
               "The results look the same. A record keeps its code in the J D K, and a data class keeps it in your class file.",
               mark=["cast"], line=[6, 7]),
         ]},
        {"part": 4, "title": "A switch over types asks the JDK too",
         "chips": ["`switch (step)`", "`SwitchBootstraps.typeSwitch`", "Kotlin `when`: no indy"],
         "flat": {"code": {"title": "A type switch, and four bootstrap methods of the JDK", "lines": [
             "static String say(Step step) {",
             "  return switch (step) {",
             "    case Light l -> \"light at \" + l.seconds() + \" s\";",
             "    case House.OPEN -> \"open the doors\";",
             "  }; }",
             "// javap: invokedynamic typeSwitch:(Ljava/lang/Object;I)I",
             "",
             "a lambda, Class::method   LambdaMetafactory.metafactory",
             "a text with + or $       StringConcatFactory",
             "a record                 ObjectMethods.bootstrap",
             "a switch over types      SwitchBootstraps.typeSwitch"]}},
         "beats": [
             B("A `switch` over types is the third place where `javac` uses this instruction.",
               "A switch over types is the third place where java c uses this instruction.", line=[0, 1, 2, 3]),
             B("`javap` shows `typeSwitch`. It takes the object and a start number, and it gives the number of the case.",
               "Java p shows type switch. It takes the object and a start number, and it gives the number of the case.",
               line=[5]),
             B("In Kotlin, `when` is an `instanceof` and then a compare, with no `typeSwitch`.",
               "In Kotlin, when is an instance of check and then a compare, with no type switch.", line=[2, 3]),
             B("So four kinds of source ask the JDK: a lambda, a text with plus, a record, and a switch over types.",
               "So four kinds of source ask the J D K: a lambda, a text with plus, a record, and a switch over types.",
               line=[7, 8, 9, 10]),
         ]},
        # ---- part 5: call a bootstrap method with your own code
        {"part": 5, "title": "A new line, and Roland is on the train",
         "chips": ["A new line at six", "Nobody to ask", "Roland is away"],
         "show": ["singer", "shirley", "book", "tools"], "set": {"singer": {"light": False}, "shirley": {"on": 1}},
         "beats": [
             B("At six, one new line comes into the cue book. Roland sits in the train.",
               mark=["book"], notes=[["right", "Roland is not here", "danger"]]),
             B("Shirley thinks about what he always asks. It is never magic, only the same six questions.",
               mark=["tools"], move=[["fs", "req", 300]], notes=[["left", "six questions", "plain"]]),
             B("So she answers them herself, and writes the ink.",
               mark=["shirley"], set={"singer": {"light": True}, "shirley": {"on": 2}}, move=[["ss", "write", 300]]),
             B("In the code, a bootstrap method is a normal public static method. You can call it, with no special instruction.",
               mark=["tools"], notes=[["low", "a normal static method", "sand"]]),
         ]},
        {"part": 5, "title": "Six arguments make a Supplier with no lambda",
         "chips": ["`ByHandDemo`", "`metafactory` by hand", "Six arguments to get right"],
         "flat": {"code": {"title": "ByHandDemo.java", "lines": [
             "CallSite site = LambdaMetafactory.metafactory(",
             "    lookup,                       // access rights",
             "    \"get\",                        // the interface method",
             "    methodType(Supplier.class),   // captured in, object out",
             "    methodType(Object.class),     // get() after erasure",
             "    lookup.findStatic(ByHandDemo.class, \"banner\",",
             "        methodType(String.class)),  // the body",
             "    methodType(String.class));    // types of this lambda",
             "Supplier<String> s =",
             "    (Supplier<String>) site.getTarget().invoke();"]}},
         "beats": [
             B("A demo makes a `Supplier` of `String` from a static method `banner`, with no lambda in the source.",
               "A demo makes a supplier of String from a static method banner, with no lambda in the source.", line=[0]),
             B("The first argument, the lookup, gives the access rights of your class. With it, the JDK can use your private methods.",
               "The first argument, the lookup, gives the access rights of your class. With it, the J D K can use your private methods.",
               line=[1]),
             B("The next two come from the instruction: the name get, and the type: captured values in, object out.",
               line=[2, 3]),
             B("The last three come from the bootstrap table: the interface method, the body, and the types of this lambda.",
               line=[4, 5, 6, 7]),
             B("`getTarget()` is the factory, and a call of it makes the lambda object. Here it captures nothing, so you call it one time.",
               "Get target is the factory, and a call of it makes the lambda object. Here it captures nothing, so you call it one time.",
               line=[8, 9]),
         ]},
        {"part": 5, "title": "The singer stands in the light at once",
         "chips": ["`ConstantCallSite`", "`MutableCallSite`", "Only for a framework"],
         "show": ["singer", "shirley", "book"], "set": {"singer": {"light": True}, "shirley": {"on": 3}},
         "code": {"title": "Output of ByHandDemo", "lines": [
             "curtain up in five minutes",
             "  <- ByHandDemo$$Lambda/0x...10210",
             "  call site: ConstantCallSite",
             "row 12 has 30 seats",
             "  call site: ConstantCallSite"]},
         "beats": [
             B("The demo printed the banner. It did the same for a text, with the recipe: row, slot, has, slot, seats.",
               mark=["shirley"], line=[0, 1, 3]),
             B("Both call sites are a constant call site: no one can change its target. Other JVM languages can use a mutable call site.",
               "Both call sites are a constant call site: no one can change its target. Other J V M languages can use a mutable call site.",
               mark=["book"], line=[2, 4]),
             B("You need this only when a framework gets the name of a method as the program runs. In all other code, write the lambda.",
               mark=["shirley"]),
             B("The show begins. The smallest singer stands in the light from her first word.",
               mark=["singer"], move=[["ss", "write", 300]], notes=[["right", "light at the first word", "mint"]]),
             B("In your code, look for a line that asks at its first run, and for a capture in a hot loop.",
               mark=["book"], notes=[["low", "capture in a hot loop?", "sand"]]),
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

out = ROOT / "content/story/cls-03.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
