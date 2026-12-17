#!/usr/bin/env python3
"""The story video of dop-03, "Pattern matching with switch and record patterns": writes content/story/dop-03.json
(rules: brief/STORY.md).

The plan:
- The place: your tool hire shop, with a large sheet of rules on a stand (one line for each kind of tool), a bench with
  the tool of the moment, a printer, and a tree in Ron's garden.
- The people: Gilda (at the desk: she reads the sheet) and Ron (a customer who builds a tree house).
- The stake: tomorrow is the birthday of Ron's daughter, and the tree has no house yet. Each wrong or missing rule
  costs him a tool or a day.
- The steps of the idea: a switch over a sealed type is checked, and an instanceof chain is not; a record pattern opens
  the record (Kotlin: smart casts and destructuring); the first case that fits wins, and no compiler compares two
  guards; the general case comes last; a null needs its own case; an old program can meet a new subtype (the six parts
  of the lesson, in order).
- The first fix that fails: rules in Gilda's head (an instanceof chain); then a new rule at the top; then the general
  line at the top; then a default for nothing in his hands; then the sheet of yesterday for a ladder of today.
- The turn: a printed sheet that the printer checks (a sealed switch), with the narrow lines first and the general
  line last, a line or a door check for null, and a new print for each new jar.
- The real thing: PatternBasics, RecordPatterns, GuardsDemo, NullDemo and the javac/remainder folder: the code of a
  library desk, the messages of javac and kotlinc, and the output, in code panels and large code steps.
- The cost or the limit: no compiler compares two guards (a test must); kotlinc accepts a general case at the top; a
  nested record pattern does not take null; exhaustive means only the list that the compiler saw.
- The return: the ladder goes out, and the house stands in the tree. In your code, look for a switch with its general
  case at the top, and for a switch that met a new jar.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def B(say, voice=None, **kw):
    b = {"say": say}
    if voice:
        b["voice"] = voice
    b.update(kw)
    return b


def shop(tool):
    return ["gilda", "sheet", "ron", "tree", tool]


STORY = {
    "slug": "dop-03", "lesson": "dop-03", "section": 0,
    "title": "A printed sheet of rules: how the compiler checks a pattern switch",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric tool hire shop. A large sheet with one line for each kind of tool stands in the middle. Gilda, "
           "Ron and a tree with a small house are around it, and a tool lies on a bench.",
    "legend": [["a tool comes", "req"], ["an answer", "back"], ["no answer", "kill"], ["a new line", "write"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-190, -186], "phone": [0, -202]}, "right": {"wide": [190, -186], "phone": [0, -171]},
              "low": {"wide": [0, 196], "phone": [0, 206]}},
    "things": {
        "gilda": {"kind": "Visitor", "at": [-13, 0], "phone": [-8, 0], "name": "Gilda", "tag": "over",
                  "opts": {"shirt": "yellow", "skin": "light", "hair": "#8d8790", "bun": True, "face": "right"}},
        "sheet": {"kind": "ClerkSheet", "at": [0, 0], "phone": [0, 0], "name": "Rule sheet", "opts": {"rows": 3}},
        "ron": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Ron",
                "opts": {"shirt": "purple", "skin": "deep", "hair": "#2a211b", "face": "left"}},
        "tree": {"kind": "TreeHouse", "at": [0, 13], "phone": [0, 8], "name": "Tree house", "tag": "over", "opts": {"build": 0}},
        "saw": {"kind": "ToolBench", "at": [0, -13], "phone": [0, -8], "name": "Saw", "opts": {"tool": "saw"}},
        "drill": {"kind": "ToolBench", "at": [0, -13], "phone": [0, -8], "name": "Drill", "opts": {"tool": "drill"}},
        "both": {"kind": "ToolBench", "at": [0, -13], "phone": [0, -8], "name": "New long saw", "opts": {"tool": "saw", "fresh": True}},
        "copier": {"kind": "CopyMachine", "at": [0, -13], "phone": [0, -8], "name": "Printer"},
        "none": {"kind": "ToolBench", "at": [0, -13], "phone": [0, -8], "name": "Empty hands", "opts": {"tool": "none"}},
        "lift": {"kind": "ToolBench", "at": [0, -13], "phone": [0, -8], "name": "Ladder", "opts": {"tool": "lift", "fresh": True}},
    },
    "links": {"gs": ["gilda", "sheet"], "sr": ["sheet", "ron"], "rt": ["ron", "tree"], "ss": ["saw", "sheet"],
              "ds": ["drill", "sheet"], "bs": ["both", "sheet"], "ps": ["copier", "sheet"], "ns": ["none", "sheet"],
              "ls": ["lift", "sheet"]},
    "steps": [
        # ---- part 0: a switch is checked
        {"part": 0, "title": "Gilda keeps the rules in her head, and one is missing",
         "chips": ["Rules one after the other", "Three questions, no answer", "An error at the desk"],
         "show": shop("saw"),
         "set": {"sheet": {"rows": 1}},
         "beats": [
             B("This is your tool hire shop. Tomorrow is the birthday of Ron's daughter, and her tree has no house yet.",
               mark=["ron", "tree"]),
             B("Ron needs a saw, now. Gilda at the desk must say how many days he can keep it.",
               mark=["saw"], move=[["ss", "req", 300]]),
             B("Gilda knows the rules by heart. She asks: is it a saw, is it a drill, is it a ladder?",
               mark=["gilda"], move=[["gs", "req", 300]]),
             B("Today, one rule is not in her head. She asks three questions, and then she has no answer.",
               mark=["gilda"], move=[["gs", "kill", 300, "back"]], notes=[["left", "no answer at the desk", "danger"]]),
             B("Nobody knew about the gap before a customer stood at the desk.", mark=["ron"]),
         ]},
        {"part": 0, "title": "A chain compiles with a gap, and a switch does not",
         "chips": ["`instanceof` chain or `switch`", "A sealed type `Item`", "The line for `Magazine` is gone"],
         "flat": {"code": {"title": "PatternBasics.java", "lines": [
             "static String viaChain(Item i) {",
             "  if (i instanceof Book b) return \"book \" + b.title();",
             "  else if (i instanceof Disc d) return \"disc \" + d.title();",
             "  else throw new IllegalStateException(\"unreachable?\");",
             "}",
             "static String viaSwitch(Item i) {",
             "    return switch (i) {",
             "        case Book b -> \"book \" + b.title();",
             "        case Disc d -> \"disc \" + d.title();",
             "    };       // the case for Magazine is deleted",
             "}",
             "chain:  IllegalStateException: unreachable?",
             "switch: the switch expression does not cover all",
             "        possible input values"]}},
         "beats": [
             B("The code of this video is a library desk, with three kinds of items: a book, a disc and a magazine.",
               line=[0]),
             B("A pattern is a test with a name: `Book b` asks if this is a book. If it is, `b` is that book, and you need no cast.",
               "A pattern is a test with a name: Book b asks if this is a book. If it is, b is that book, and you need no cast.",
               line=[1]),
             B("The first version is a chain of `instanceof` tests. That is Gilda with the rules in her head.",
               "The first version is a chain of instance of tests. That is Gilda with the rules in her head.", line=[1, 2, 3]),
             B("The second version is a `switch` over the sealed type `Item`.",
               "The second version is a switch over the sealed type Item.", line=[6, 7, 8]),
             B("Then the line for the magazine was deleted in each version.", line=[9]),
             B("The chain compiled. The program ran until the magazine, and it stopped with unreachable.",
               line=[3, 11]),
             B("The switch did not compile. The compiler said: the switch expression does not cover all possible input values.",
               line=[12, 13]),
         ]},
        {"part": 0, "title": "The printer stops when a line is missing",
         "chips": ["The sealed list is complete", "The compiler compares the cases", "An `if` has no such check"],
         "show": shop("copier"),
         "code": {"title": "kotlinc, and one useful if", "lines": [
             "'when' expression must be exhaustive.", "Add the 'is Magazine' branch or", "an 'else' branch.", "",
             "if (!(o instanceof Book b))", "  return \"not a book\";", "// b is a Book in all lines below"]},
         "beats": [
             B("So you print a sheet, with one line for each kind of tool. The printer stops when a line is missing.",
               mark=["copier"], set={"sheet": {"rows": 3, "gap": 3}}, move=[["ps", "kill", 300]],
               notes=[["right", "a missing line: no print", "mint"]]),
             B("In the code, the sheet is a switch over a sealed type, and the printer is the compiler.",
               mark=["sheet"], set={"sheet": {"rows": 3, "hot": 3}}),
             B("Why can it check? The list of a sealed type is complete, so the compiler can compare the cases with the list.",
               mark=["sheet"], set={"sheet": {"rows": 3}}),
             B("An `if` has no such check. The compiler sees only one test after the other.",
               "An if has no such check. The compiler sees only one test after the other.", mark=["gilda"]),
             B("Kotlin did the same for its `when`, and it named the missing branch: is magazine.",
               "Kotlin did the same for its when, and it named the missing branch: is magazine.",
               mark=["sheet"], line=[0, 1, 2]),
             B("A pattern in an `if` is still good for one question. After this test, the name `b` is good for all the lines below.",
               "A pattern in an if is still good for one question. After this test, the name b is good for all the lines below.",
               mark=["sheet"], line=[4, 5, 6]),
             B("Ron gets his saw. The next tool comes in a box.", mark=["ron"], move=[["sr", "back", 300]]),
         ]},
        # ---- part 1: a record pattern
        {"part": 1, "title": "The line opens the box and reads both labels",
         "chips": ["A record pattern", "Names for the parts", "No accessor calls"],
         "show": shop("drill"),
         "set": {"tree": {"build": 1}},
         "beats": [
             B("The drill comes in a red box. Gilda takes it out, and she looks for the size and the weight.",
               mark=["drill"], move=[["ds", "req", 300]]),
             B("Now a line of the sheet does it. Open the box, it says: first the size, then the weight.",
               mark=["sheet"], set={"drill": {"open": True}, "sheet": {"hot": 2}}),
             B("In the code, this is a record pattern. It is the name of a record with a pattern for each component.",
               mark=["drill"], set={"drill": {"open": True}}, notes=[["low", "a record pattern", "sand"]]),
             B("The parts of the record get names in the case, and you call no accessor.",
               mark=["drill"], set={"drill": {"open": True}}),
         ]},
        {"part": 1, "title": "Read the pattern from the outside to the inside",
         "chips": ["`Line(Point(var x1, var y1), ...)`", "`var` or the type", "A wrong type does not compile"],
         "flat": {"code": {"title": "RecordPatterns.java", "lines": [
             "return switch (line) {",
             "    case Line(Point(var x1, var y1), Point(int x2, int y2))",
             "            when x1 == x2 ->",
             "        \"vertical at x=\" + x1 + \" len \" + Math.abs(y2 - y1);",
             "    case Line(Point(var x1, var y1), Point(var x2, var y2))",
             "            when y1 == y2 -> \"horizontal at y=\" + y1;",
             "    case Line(Point from, Point to) ->",
             "        \"diagonal \" + from + \"->\" + to;",
             "};",
             "",
             "diagonal Point[x=0, y=0]->Point[x=2, y=2]",
             "",
             "String x2:  incompatible types: int cannot be",
             "            converted to String"]}},
         "beats": [
             B("A component can be a record too, so one pattern can sit in a different one. This switch describes a line between two points.",
               line=[0, 1]),
             B("Read the first case from the outside to the inside. The value must be a line, and its first part must be a point.",
               line=[1]),
             B("The two numbers of that point get the names x one and y one. The second point works in the same way.",
               line=[1]),
             B("The word `when` adds a condition: the two x values must be equal.",
               "The word when adds a condition: the two x values must be equal.", line=[2, 3]),
             B("Make a guess: which case does a line from zero zero to two two fit? Only the last one, the diagonal.",
               line=[6, 7, 10]),
             B("With `var`, the compiler takes the type from the record. You can also write the type, such as int.",
               "With var, the compiler takes the type from the record. You can also write the type, such as int.", line=[1]),
             B("A wrong type does not compile: int cannot be converted to String.", line=[12, 13]),
         ]},
        {"part": 1, "title": "Kotlin reads the labels by place, not by name",
         "chips": ["Smart casts and destructuring", "`val (pages, title) = ...`", "Swapped names, no warning"],
         "show": shop("drill"),
         "set": {"tree": {"build": 1}, "drill": {"open": True}},
         "code": {"title": "Kotlin twin", "lines": [
             "val (pages, title) = Book(\"Dune\", 412)", "// the header: title first, then pages", "",
             "swapped names: pages=Dune title=412", "", "-Xname-based-destructuring=name-mismatch",
             "  // a warning for each name"]},
         "beats": [
             B("The order of the names is the order of the header, and the names are free. With `var`, you can mix up two parts of one type.",
               "The order of the names is the order of the header, and the names are free. With var, you can mix up two parts of one type.",
               mark=["gilda"]),
             B("Kotlin has no record patterns. It has smart casts, and destructuring that takes the components in their order.",
               mark=["sheet"], line=[0]),
             B("In the demo, the header has the title first. The code asked for pages first, and it compiled with no warning.",
               mark=["drill"], line=[0, 1]),
             B("The line said: pages is Dune, and title is four hundred twelve.",
               mark=["gilda"], line=[3], notes=[["right", "swapped names: pages=Dune", "danger"]]),
             B("An option of the Kotlin compiler gave a warning for each name. The option is experimental.",
               mark=["sheet"], line=[5, 6]),
             B("So look at the header of the record when you write the names. A floor is in the tree now.",
               mark=["tree"], set={"tree": {"build": 1}}),
         ]},
        # ---- part 2: the first case wins
        {"part": 2, "title": "The new long saw fits two lines",
         "chips": ["Two lines with a condition", "The first line that fits wins", "Ron must come back early"],
         "show": shop("both"),
         "set": {"tree": {"build": 1}},
         "beats": [
             B("Now Ron wants a long saw. A long saw stays out for many days.", mark=["both"], move=[["bs", "req", 300]]),
             B("But a new tool does not, because all people want it. And this long saw is new.", mark=["both"]),
             B("Two lines fit, and the sheet does not tell you. Gilda takes the first line that fits.",
               mark=["sheet"], set={"sheet": {"hot": 1}}, notes=[["left", "long first: many days", "sand"]]),
             B("A helper changes the places of the two lines. Now Ron must come back much earlier.",
               mark=["gilda"], set={"sheet": {"hot": 2}}, notes=[["right", "new first: few days", "danger"]]),
             B("Nothing stopped the helper. The printer printed the sheet, as before.", mark=["copier"]),
         ]},
        {"part": 2, "title": "No compiler compares two guards",
         "chips": ["`when` in Java, `if` in Kotlin", "42 days or 7 days", "A test for a value that fits two"],
         "show": shop("both"),
         "set": {"tree": {"build": 1}, "sheet": {"hot": 1}},
         "code": {"title": "GuardsDemo.java", "lines": [
             "case Book(var format, var isNew)", "  when format == LARGE_PRINT -> 42;  // 1",
             "case Book(var format, var isNew)", "  when isNew -> 7;                   // 2",
             "case Book(var format, var isNew) -> 21; // 3"]},
         "beats": [
             B("In the code, the long saw is a book of the library. The condition after `when` is a guard.",
               "In the code, the long saw is a book of the library. The condition after when is a guard.",
               mark=["sheet"], line=[1, 3]),
             B("A new book in large print fits case one and case two. It got forty-two days, because large print is at the top.",
               mark=["sheet"], line=[0, 1, 2, 3]),
             B("Then cases one and two changed places. The same book got seven days, and the other four items got the same number.",
               mark=["sheet"], set={"sheet": {"hot": 2}}, line=[2, 3]),
             B("The Java compiler accepted both orders with no warning. A guard can be any condition, so it cannot compare two guards.",
               mark=["copier"]),
             B("So write a test for a value that fits two cases. With the wrong order, seven tests passed, and that one failed.",
               mark=["both"], notes=[["low", "a test: rule order matters", "sand"]]),
             B("Do not put the type test in a guard. Then the compiler sees only a condition, and it cannot count the case.",
               mark=["sheet"], line=[0]),
         ]},
        # ---- part 3: the general case last
        {"part": 3, "title": "The general line is at the top, and the printer refuses",
         "chips": ["A case with no guard", "Lines that can never run", "`dominated by a preceding case`"],
         "show": shop("copier"),
         "set": {"tree": {"build": 1}},
         "beats": [
             B("A helper moves one line to the top: each saw, three weeks. It looks tidy.",
               mark=["sheet"], set={"sheet": {"hot": 1}}),
             B("Now no saw ever comes to the lines below it. The printer sees that, and it prints nothing.",
               mark=["copier"], move=[["ps", "kill", 300]], notes=[["left", "this case label is dominated", "danger"]]),
             B("With no general line at all, it stops too. The conditions on a line can leave a saw with no line.",
               mark=["copier"], set={"sheet": {"gap": 3}}),
             B("So end each group with one line that has no condition, and put it last in its group.",
               mark=["sheet"], set={"sheet": {"hot": 3, "gap": None}}, notes=[["right", "the general line: last", "mint"]]),
         ]},
        {"part": 3, "title": "javac refuses it at the top, and kotlinc does not",
         "chips": ["Last, first or not there", "21 days for each book in Kotlin", "A pair with no case"],
         "flat": {"code": {"title": "GuardsDemo, the general case", "lines": [
             "the case with no guard   javac       kotlinc",
             "last                     compiles    compiles",
             "first                    an error    compiles",
             "not there                an error    an error",
             "",
             "error: this case label is dominated by a preceding",
             "       case label",
             "",
             "case String s  after case CharSequence cs: an error",
             "case 1         after case Integer i:       an error",
             "",
             "Pair(Red a, Red b), Pair(Green a, Light b):",
             "  red first and green second has no case"]}},
         "beats": [
             B("A case with no guard takes each book, so the lines below it can never run. Java calls such a case dominated.",
               line=[5, 6]),
             B("Here are the three places of the general case. Last compiles in the two languages.", line=[0, 1]),
             B("At the top, the Java compiler refuses it. The Kotlin compiler accepts it with no warning, and each book got twenty-one days.",
               line=[2]),
             B("So in Kotlin, the test for the order is more important. With no general case, the two compilers give an error.",
               line=[3]),
             B("Two more pairs gave the same error in Java: a string after a char sequence, and the number one after an integer.",
               line=[8, 9]),
             B("Can you say before the compiler what is missing? Write the list of the subtypes, and remove each one with a case with no guard.",
               line=[0]),
             B("With nested patterns, think in pairs. A pair of two lights, red or green, did not compile: red first and green second has no case.",
               line=[11, 12]),
         ]},
        # ---- part 4: null
        {"part": 4, "title": "Nothing in his hands is not a kind of tool",
         "chips": ["The scanner gives null", "`default` takes no null", "A `NullPointerException`"],
         "show": shop("none"),
         "set": {"tree": {"build": 1}},
         "beats": [
             B("Ron comes to the desk with nothing in his hands. He lost the ticket, and he cannot say what he wants.",
               mark=["none"], move=[["ns", "req", 300]]),
             B("The last line says: all other things. Nothing is not a thing, so the sheet falls from the wall.",
               mark=["sheet"], set={"sheet": {"rows": 4, "other": True}}, move=[["ns", "kill", 300]],
               notes=[["left", "no case null: an exception", "danger"]]),
             B("In the code, the scanner gives null for the section of a book. A Java `default` does not take a null.",
               "In the code, the scanner gives null for the section of a book. A Java default does not take a null.",
               mark=["sheet"], set={"sheet": {"rows": 4, "other": True}}),
             B("Write a line for it, or refuse it at the door. Then you hear at once who came with nothing.",
               mark=["gilda"], set={"sheet": {"rows": 4, "other": True}}),
         ]},
        {"part": 4, "title": "A null needs its own case",
         "chips": ["`case null -> \"missing\"`", "`Objects.requireNonNull`", "A nested pattern takes no null"],
         "show": shop("none"),
         "set": {"tree": {"build": 1}, "sheet": {"rows": 4, "other": True}},
         "code": {"title": "NullDemo.java", "lines": [
             "return switch (section) {", "  case null -> \"missing\";", "  case \"FIC\" -> \"fiction\";",
             "  default -> \"other\";", "};", "", "case Line(Point from, Point to) -> ...",
             "other line null -> Point[x=1, y=1]"]},
         "beats": [
             B("With `case null`, the answer was missing. Without it, the switch threw a null pointer exception, although it had a default.",
               "With case null, the answer was missing. Without it, the switch threw a null pointer exception, although it had a default.",
               mark=["sheet"], line=[1, 3]),
             B("In Kotlin, `else` takes the null too. The answer was other, and the type with a question mark tells you that null can come.",
               "In Kotlin, else takes the null too. The answer was other, and the type with a question mark tells you that null can come.",
               mark=["sheet"], line=[3]),
             B("The OpenJDK team prefers a check before the switch. Then the error is at the place where the wrong value comes in.",
               mark=["gilda"], notes=[["right", "requireNonNull at the door", "mint"]]),
             B("Inside a record pattern, the rule is different. One line has no start: its first point is null.",
               mark=["none"], line=[6]),
             B("The type pattern `Point from` only gives a name, so it takes the null.",
               "The type pattern Point from only gives a name, so it takes the null.", mark=["sheet"], line=[6, 7]),
             B("A nested record pattern must open the point, so it does not take a null. With one, that line fit no case, and the program stopped with a match exception.",
               mark=["sheet"]),
         ]},
        # ---- part 5: a new subtype
        {"part": 5, "title": "The sheet is from yesterday, and the ladder is from today",
         "chips": ["A new jar from a different team", "An old switch, a new subtype", "A `MatchException`"],
         "show": shop("lift"),
         "set": {"tree": {"build": 1}, "sheet": {"rows": 3}},
         "beats": [
             B("Ron finds the ticket in his shoe. It says ladder, and that is a word of this morning.", mark=["ron"]),
             B("The company sent the ladder this morning. The sheet is from yesterday, and it was complete then.",
               mark=["lift"], move=[["ls", "kill", 300]]),
             B("Gilda does not guess. She says loudly that this kind is new, and you are glad.",
               mark=["gilda"], notes=[["left", "java.lang.MatchException", "danger"]]),
             B("In the code, a library gives you a sealed status with two kinds. Then the library gets a third kind, frozen.",
               mark=["sheet"]),
             B("You take the new jar file, and you do not compile your own class again.", mark=["sheet"]),
         ]},
        {"part": 5, "title": "The compiler checked the old list, not the new one",
         "chips": ["A hidden case from `javac`", "A `MatchException` at run time", "Compile again"],
         "show": shop("lift"),
         "set": {"tree": {"build": 1}, "sheet": {"rows": 3}},
         "code": {"title": "The old Client meets Frozen", "lines": [
             "active, priority 1", "sealed switch: java.lang.MatchException", "enum switch:   java.lang.MatchException",
             "", "javap: new java/lang/MatchException", "", "compiled again: 2 errors, does not cover",
             "  all possible input values"]},
         "beats": [
             B("The old client met frozen, and the two switches threw a match exception. The second switch is over an enum.",
               mark=["lift"], line=[0, 1, 2]),
             B("You did not write that exception. The Java compiler adds a hidden case at the end of each switch, for values that it did not know.",
               mark=["sheet"], line=[4]),
             B("An old Kotlin `when` did the same. Its exception was no when branch matched exception.",
               "An old Kotlin when did the same. Its exception was no when branch matched exception.", mark=["sheet"]),
             B("A `default` is not better. It gives an answer that nobody chose, and the exception says where the problem is.",
               "A default is not better. It gives an answer that nobody chose, and the exception says where the problem is.",
               mark=["gilda"]),
             B("Compile the client again, and the compiler gives two errors, one for each switch. Then you write the cases.",
               mark=["sheet"], set={"sheet": {"rows": 4, "hot": 4}}, move=[["gs", "write", 300]], line=[6, 7]),
             B("So exhaustive has a limit: it covers each value that the compiler saw. Build and test again after each new jar.",
               mark=["sheet"], set={"sheet": {"rows": 4}}, notes=[["right", "a new jar: build again", "mint"]]),
         ]},
        {"part": 5, "title": "At night, the house stands in the tree",
         "chips": ["A sealed switch, a printed sheet", "Narrow lines first, the general line last", "A general case at the top"],
         "show": shop("lift"),
         "set": {"sheet": {"rows": 4}},
         "beats": [
             B("The ladder goes out, and at night the house stands in the tree.",
               mark=["tree"], set={"tree": {"build": 3}}, move=[["sr", "back", 300], ["rt", "back", 1300]]),
             B("Gilda reads a printed sheet now. The printer checks that each kind has a line.", mark=["sheet"]),
             B("The narrow lines come first, the general line comes last, and a test checks a tool that fits two lines.",
               mark=["sheet"], set={"sheet": {"rows": 4, "hot": 1}}),
             B("In your code, which switch has its general case at the top? And which switch met a new jar with no new build?",
               mark=["sheet"], set={"tree": {"build": 3}}, notes=[["left", "a general case at the top?", "sand"], ["right", "a new jar, no build?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/dop-03.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
