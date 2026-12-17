#!/usr/bin/env python3
"""The story video of fp-01, "Pure functions: the idea everything else builds on": writes content/story/fp-01.json
(rules: brief/STORY.md).

The plan:
- The place: your ice cream parlour, on the day before the season opens. The cones need flour, and you must know how
  much flour to buy.
- The people: you (at the counter: the shell), Randy (he answers, but he also looks at the calendar and writes on the
  shopping list: an impure function) and Sylvia (she reads only the card: a pure function).
- The stake: the same question gives 1,000 g today and 2,000 g tomorrow, the shopping list fills with lines that nobody
  asked for, and a test that passes in March fails in April.
- The steps of the idea: one parameter and three inputs (a global, the date, a hidden output; tests that depend on
  their order); a pure function reads only its arguments and changes nothing (PureOrNot); a pure call and its value are
  the same (the eggs; save, retry, threads); if, when and try give a value in Kotlin; the core decides, and the shell
  reads and writes (the five parts of the lesson, in order).
- The first fix that fails: a fixed clock and a reset of the globals for each test (work around the function); a
  function that takes a Clock but still reads the cupboard.
- The turn: give each input as a parameter (gramsToBuy), and put the reads and the writes in a thin shell.
- The real thing: HiddenInputs, OrderDependentTests, PureOrNot, ReplaceTheCall, Expressions and CoreAndShell, with their
  real output.
- The cost or the limit: the core alone does nothing; the shell is still hard to test; no compiler tells you that a
  core function started to read a clock; a pure rule can still be a wrong rule.
- The return: the season opens, and each child gets a cone. In your code, take one short function and ask what it reads
  that is not on the card.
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


RANDY = ["card", "randy", "shop", "day", "list"]
SYLVIA = ["card", "sylvia", "shop", "day", "list"]
CARD3 = {"rows": ["1500 g", "bag 700", "April 1"]}

STORY = {
    "slug": "fp-01", "lesson": "fp-01", "section": 0,
    "title": "Read only the card: pure functions, hidden inputs and a thin shell",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric ice cream parlour. A person works at a table in the middle, with a card on a stand at the left "
           "and a calendar at the back. The counter with the ice cream is in front, and a shopping list hangs on a board.",
    "legend": [["a question or an answer", "req"], ["a hidden look", "kill"], ["a line on the list", "mine"]],
    "view": {"wide": [-350, -206, 700, 440], "phone": [-170, -220, 340, 470]},
    "slots": {
        "left": {"wide": [-196, -186]}, "right": {"wide": [196, -186]},
        "low": {"wide": [0, 200]},
    },
    "things": {
        "card": {"kind": "NoteCard", "at": [-13, 0], "name": "The card", "tag": "over", "opts": {"title": "flour", "rows": ["1500 g", "", ""]}},
        "randy": {"kind": "WorkTable", "at": [0, 0], "name": "Randy",
                  "opts": {"shirt": "orange", "skin": "light", "hair": "#a5632f", "item": "papers", "label": "?"}},
        "sylvia": {"kind": "WorkTable", "at": [0, 0], "name": "Sylvia",
                   "opts": {"shirt": "purple", "skin": "deep", "hair": "#2a211b", "bun": True, "item": "papers", "label": "?"}},
        "shop": {"kind": "IceCounter", "at": [0, -13], "name": "You", "opts": {"shirt": "blue", "skin": "mid", "hair": "#3b2a20"}},
        "day": {"kind": "DayLeaf", "at": [0, 13], "name": "Calendar", "tag": "over", "opts": {"month": "March", "day": "31"}},
        "list": {"kind": "WallBoard", "at": [13, 0], "name": "Shopping list", "opts": {"rows": ["", ""]}},
        # added for the deeper steps
        "eggs": {"kind": "EggTray", "at": [13, 0], "name": "Eggs", "opts": {"from": 0, "to": 6}},
        "chart": {"kind": "WallBoard", "at": [13, 0], "name": "Wall chart", "opts": {"rows": ["easy", "medium", "hard"]}},
    },
    "links": {
        "cr": ["card", "randy"], "rd": ["randy", "day"], "rl": ["randy", "list"], "sr": ["shop", "randy"],
        "cs": ["card", "sylvia"], "ss": ["shop", "sylvia"], "se": ["sylvia", "eggs"], "sh": ["sylvia", "chart", {"variant": "dashed"}],
    },
    "steps": [
        # ---- part 0: one parameter, and three inputs
        {"part": 0, "title": "The same question gets two answers",
         "chips": ["`flourToBuy(1500)`", "It reads the calendar too", "A test that fails in April"],
         "show": RANDY,
         "beats": [
             B("Tomorrow, your ice cream parlour opens for the season. You ask Randy how much flour to buy for the cones.",
               mark=["shop", "randy"], move=[["sr", "req", 0]]),
             B("The card says: one thousand five hundred grams of flour. Randy says: buy one thousand grams.",
               mark=["card", "randy"], set={"randy": {"label": "1000"}}, move=[["cr", "req", 0]],
               notes=[["left", "March 31: 1000", "plain"]]),
             B("The next morning, you ask again with the same card. Now he says: two thousand grams.",
               mark=["randy"], set={"randy": {"label": "2000"}, "day": {"month": "April", "day": "1"}},
               notes=[["left", "March 31: 1000", "plain"], ["left", "April 1: 2000", "danger"]]),
             B("Nobody changed the card, so what did he look at? He looked at the calendar.",
               mark=["day"], set={"randy": {"label": "2000"}, "day": {"month": "April", "day": "1"}}, move=[["rd", "kill", 0]]),
             B("And each time, he writes a line on the shopping list. Nobody asked him for that.",
               mark=["list"], set={"randy": {"label": "2000"}, "day": {"month": "April", "day": "1"}, "list": {"rows": ["flour", "flour"]}},
               move=[["rl", "mine", 0]], notes=[["right", "a line nobody asked for", "danger"]]),
         ]},
        {"part": 0, "title": "One parameter, two hidden inputs, one hidden output",
         "chips": ["`Cupboard.flour`, `LocalDate.now`", "Grams in, grams out", "A caller sees one input"],
         "show": RANDY, "set": {"day": {"month": "April", "day": "1"}, "randy": {"label": "2000"}, "list": {"rows": ["flour", "flour"]}},
         "code": {"title": "HiddenInputs.kt", "lines": [
             "fun flourToBuy(neededGrams: Int): Int {",
             "  val bag = Cupboard.flour  // a global",
             "  val today =",
             "      LocalDate.now(Today.clock)",
             "  // ... the rule: whole bags only",
             "  ShoppingList.lines.add(\"...\")",
             "  return toBuy",
             "}"]},
         "beats": [
             B("In the code, Randy is the function `flourToBuy`. The signature says: grams in, grams out.",
               "In the code, Randy is the function flour to buy. The signature says: grams in, grams out.",
               mark=["randy"], line=[0]),
             B("The body says more. It reads a global cupboard that each part of the program can change.",
               mark=["randy"], line=[1], notes=[["left", "hidden input 1: a global", "danger"]]),
             B("It reads the date from the clock. A caller does not see these two inputs, and a test cannot pass them in.",
               mark=["day"], line=[2, 3], notes=[["left", "hidden input 1: a global", "danger"], ["left", "hidden input 2: the date", "danger"]]),
             B("And it writes to a global list. That is a hidden output.",
               mark=["list"], line=[5], notes=[["right", "a hidden output", "danger"]]),
             B("The bag has seven hundred grams, and it is good until the thirty-first of March. After that day, the bag counts as empty.",
               mark=["card"], line=[4]),
         ]},
        {"part": 0, "title": "A test passes in March and fails in April",
         "chips": ["`HiddenInputs`, `OrderDependentTests`", "The order of the tests", "`FAIL (expected 800, got 0)`"],
         "show": RANDY, "set": {"day": {"month": "April", "day": "1"}, "randy": {"label": "2000"}, "list": {"rows": ["flour", "flour", "flour"]}},
         "code": {"title": "Output of HiddenInputs", "lines": [
             "on 2026-03-31: flourToBuy(1500) = 1000",
             "on 2026-04-01: flourToBuy(1500) = 2000",
             "lines on the shopping list: 3",
             "",
             "OrderDependentTests, reverse order:",
             "halfBag: FAIL (expected 800, got 0)"]},
         "beats": [
             B("The demo set the clock to two dates, and called the function with the same argument.",
               mark=["day"], line=[0, 1]),
             B("It gave one thousand grams on the thirty-first of March, and two thousand grams one day later. The code was the same.",
               mark=["randy"], line=[0, 1], notes=[["left", "1000, then 2000", "danger"]]),
             B("A test that expects one thousand passes in March and fails in April. And three calls left three lines on the list.",
               mark=["list"], line=[2]),
             B("The order of the tests is the second problem. One test put a new bag in the cupboard, and left it there.",
               mark=["card"], line=[4]),
             B("In the reverse order, the other test failed: expected eight hundred, got zero. The line that broke it is in a different test.",
               mark=["randy"], line=[5], notes=[["right", "expected 800, got 0", "danger"]]),
             B("The usual fixes add work around the function: a fixed clock, a reset of the cupboard, a clean list for each test.",
               mark=["shop"], notes=[["low", "work around the function", "plain"]]),
         ]},
        # ---- part 1: a pure function reads only its arguments, and changes nothing
        {"part": 1, "title": "Sylvia reads only the card",
         "chips": ["`gramsToBuy(needed, bag, today)`", "Only arguments in, one value out", "A right number, a side effect"],
         "show": SYLVIA, "set": {"day": {"month": "April", "day": "1"}, "card": CARD3, "list": {"rows": ["", ""]}},
         "beats": [
             B("Then you ask Sylvia. She wants the bag and the date on the card, and she does not look up.",
               mark=["sylvia", "card"], move=[["cs", "req", 0]], set={"sylvia": {"label": "2000"}}),
             B("Her answer is the same on each day of the year, and the shopping list stays as it is.",
               mark=["sylvia"], set={"sylvia": {"label": "2000"}}, notes=[["right", "the same card, the same answer", "mint"]]),
             B("In the code, Sylvia is a pure function. A pure function obeys two rules.",
               mark=["sylvia"], set={"sylvia": {"label": "2000"}}, notes=[["low", "a pure function", "sand"]]),
             B("First, its result depends only on its arguments. Second, the call changes nothing outside the function.",
               mark=["card", "sylvia"], set={"sylvia": {"label": "2000"}}, notes=[["left", "1: only the arguments", "sand"], ["left", "2: no change outside", "sand"]]),
             B("The calendar of Randy is a hidden input: a thing that a function reads, that can change, and that is not a parameter.",
               mark=["day"], set={"sylvia": {"label": "2000"}}),
             B("His line on the list is a side effect: a thing that a call does in addition to the return of its value.",
               mark=["list"], set={"sylvia": {"label": "2000"}}),
         ]},
        {"part": 1, "title": "Each input becomes a parameter",
         "chips": ["`gramsToBuy`", "A test with plain values", "A wrong rule stays wrong"],
         "show": SYLVIA, "set": {"day": {"month": "April", "day": "1"}, "card": CARD3, "sylvia": {"label": "2000"}},
         "flat": {"code": {"title": "CoreAndShell.kt", "lines": [
             "fun gramsToBuy(neededGrams: Int, bag: Bag, today: LocalDate)",
             "    : Int {",
             "    val usable = if (today.isAfter(bag.bestBefore)) 0",
             "                 else bag.leftGrams",
             "    val missing = maxOf(neededGrams - usable, 0)",
             "    val bags = (missing + bag.sizeGrams - 1) / bag.sizeGrams",
             "    return bags * bag.sizeGrams",
             "}",
             "",
             "gramsToBuy(1500, bag, april1)   // 2000, on each day"]}},
         "beats": [
             B("Here is the same rule, with each input as a parameter. The bag and the date are on the card now.",
               line=[0]),
             B("After the best-before date, the bag counts as empty. Then the function finds the missing grams.",
               line=[2, 3, 4]),
             B("The shop sells only whole bags, so the function rounds up to whole bags.",
               line=[5, 6]),
             B("A test now needs only plain values. With the date the first of April, the answer is two thousand on each day of the year.",
               line=[9]),
         ]},
        {"part": 1, "title": "Two equal answers are not a proof",
         "chips": ["`PureOrNot`: six functions", "Call two times, look outside", "3 and 6: right number, impure"],
         "show": SYLVIA, "set": {"day": {"month": "April", "day": "1"}, "card": CARD3, "sylvia": {"label": "?"}},
         "flat": {"code": {"title": "Output of PureOrNot", "lines": [
             "1 gramsFor(2):      240, 240",
             "2 isFresh(bag):     true on 2026-03-31,",
             "                    false on 2026-04-01",
             "3 totalGrams(list): 330, 330; the list was",
             "    [sugar, flour, eggs], and is now",
             "    [eggs, flour, sugar]",
             "4 newJarLabel():    two different labels",
             "5 shortName(name):  Sunday panca, Sunday panca",
             "6 portion(600):     150, 150;",
             "    Stats.portions went from 0 to 2"]}},
         "beats": [
             B("How do you find a hidden input or a side effect? Call the function two times with the same arguments, and look at the things outside it.",
               line=[0]),
             B("Make a guess: which of these six functions are pure?", line=[0, 1, 3, 6, 7, 8]),
             B("Number two reads the date, and number four reads a random source. Their answers change.",
               line=[1, 2, 6]),
             B("Only numbers one and five are pure.", line=[0, 7]),
             B("Now look at three and six. The number is correct two times, and the function is still impure.",
               line=[3, 8]),
             B("Number three sorts the list of the caller. Number six adds one to a shared counter.",
               line=[4, 5, 9]),
             B("The compiler gave no error for these six functions. So you must read the body.", line=[]),
         ]},
        # ---- part 2: a pure call and its value are the same
        {"part": 2, "title": "Keep her answer, or ask again",
         "chips": ["`batterGrams(8)`, `takeEgg()`", "A pure call is its value", "Two calls take two eggs"],
         "show": ["card", "sylvia", "shop", "eggs"], "set": {"card": {"title": "batter", "rows": ["8 cones", "", ""]}, "sylvia": {"label": "440"}},
         "code": {"title": "Output of ReplaceTheCall", "lines": [
             "batterGrams(8) + batterGrams(8) = 880",
             "val b = batterGrams(8); b + b   = 880",
             "",
             "val e = takeEgg(); listOf(e, e)",
             "  -> [egg_1, egg_1], eggs taken: 1",
             "listOf(takeEgg(), takeEgg())",
             "  -> [egg_1, egg_2], eggs taken: 2"]},
         "beats": [
             B("A pure function gives you less work. You can keep the answer of Sylvia on paper, or ask her two times.",
               mark=["sylvia"], move=[["ss", "req", 0, "back"]]),
             B("The batter for eight cones is eight hundred eighty grams in the two forms. Nothing is different.",
               mark=["sylvia"], line=[0, 1], notes=[["left", "880 in the two forms", "mint"]]),
             B("Now ask somebody for an egg, and one egg is gone. Ask again, and two eggs are gone.",
               mark=["eggs"], set={"eggs": {"to": 4}}, move=[["se", "kill", 0], ["se", "kill", 900]],
               notes=[["right", "two calls, two eggs", "danger"]]),
             B("`takeEgg` is impure: one saved value took one egg. Two calls took two eggs, with two different labels.",
               "Take egg is impure: one saved value took one egg. Two calls took two eggs, with two different labels.",
               mark=["eggs"], set={"eggs": {"to": 4}}, line=[3, 4, 5, 6]),
             B("This property has a name: referential transparency. You can replace a pure call with its value, and the program does the same thing.",
               mark=["sylvia"], set={"eggs": {"to": 4}}, notes=[["low", "referential transparency", "sand"]]),
         ]},
        {"part": 2, "title": "Save it, retry it, share it",
         "chips": ["Extract, inline, move a call", "8 threads, no lock", "A `println` is a side effect"],
         "show": ["card", "sylvia", "shop", "eggs"], "set": {"card": {"title": "batter", "rows": ["8 cones", "", ""]}, "sylvia": {"label": "440"}, "eggs": {"to": 4}},
         "code": {"title": "ReplaceTheCall.kt and CoreAndShell", "lines": [
             "fun batterGrams(pancakes: Int): Int {",
             "  // println(\"weighing batter\")",
             "  return pancakes * 55",
             "}",
             "",
             "8 threads, 100000 calls each:",
             "  0 wrong answers"]},
         "beats": [
             B("You make this change often: you extract a variable, you inline a variable, or you move a call out of a loop.",
               mark=["sylvia"], line=[0, 2]),
             B("Each of these is safe when the call is pure. Three more moves are safe for the same reason.",
               mark=["sylvia"]),
             B("You can keep the result and use it again. You can call again after a failure, because a call leaves nothing half done.",
               mark=["card"]),
             B("And you can call from many threads. Eight threads made one hundred thousand calls each, with no lock, and got zero wrong answers.",
               mark=["sylvia"], line=[5, 6], notes=[["right", "0 wrong answers", "mint"]]),
             B("A printed line is a side effect too. With a `println` in `batterGrams`, the demo printed the line three times, and not two times.",
               "A printed line is a side effect too. With a print line in batter grams, the demo printed the line three times, and not two times.",
               mark=["sylvia"], line=[1], notes=[["right", "0 wrong answers", "mint"], ["left", "weighing batter: 3 times", "danger"]]),
             B("So before you inline or extract a call, read its body. If it is impure, count how many times it runs.",
               mark=["eggs"], notes=[["low", "impure: count the calls", "sand"]]),
         ]},
        # ---- part 3: if, when and try give a value in Kotlin
        {"part": 3, "title": "One box for the answer, and each path fills it",
         "chips": ["`val level = when (stars)`", "Each branch gives a value", "A branch that you forgot"],
         "show": ["card", "sylvia", "shop", "chart"], "set": {"card": {"title": "recipe", "rows": ["1 star", "2 stars", "3 stars"]}, "sylvia": {"label": ""}},
         "code": {"title": "Expressions.kt", "lines": [
             "fun difficultyOf(stars: Int): Difficulty",
             "    = when (stars) {",
             "  1 -> Difficulty.EASY",
             "  2 -> Difficulty.MEDIUM",
             "  else -> Difficulty.HARD",
             "}",
             "// no else: 'when' expression must be",
             "//   exhaustive. Add an 'else' branch."]},
         "beats": [
             B("Sylvia has a wall chart for the recipes. One star is easy, two stars is medium, and all others are hard.",
               mark=["chart"], move=[["sh", "ping", 0]]),
             B("She goes down the chart, and she writes one word into one box. Randy writes, crosses out, and writes again.",
               mark=["sylvia"], set={"sylvia": {"label": "easy"}}, move=[["cs", "req", 0]]),
             B("In Kotlin, `if`, `when` and `try` give a value. An expression is code that gives a value.",
               "In Kotlin, if, when and try give a value. An expression is code that gives a value.",
               mark=["sylvia"], set={"sylvia": {"label": "easy"}}, notes=[["right", "an expression: a value", "sand"]]),
             B("So compute one `val` from a `when`. Do not declare a `var` and fill it in each branch.",
               "So compute one val from a when. Do not declare a var and fill it in each branch.",
               mark=["sylvia"], set={"sylvia": {"label": "easy"}}, line=[0, 1, 2, 3, 4, 5]),
             B("No later line can assign the result again, and each path has a value.",
               mark=["sylvia"], set={"sylvia": {"label": "easy"}}, line=[2, 3, 4]),
             B("Leave out the `else`, and the build stops: the `when` expression must be exhaustive.",
               "Leave out the else, and the build stops: the when expression must be exhaustive.",
               mark=["chart"], set={"sylvia": {"label": "easy"}, "chart": {"rows": ["easy", "medium", ""]}}, line=[6, 7],
               notes=[["left", "must be exhaustive", "danger"]]),
         ]},
        {"part": 3, "title": "An enum case and try also give a value",
         "chips": ["`when (level)` on an enum", "`try` gives a value", "Java: `illegal start of expression`"],
         "show": ["card", "sylvia", "shop", "chart"], "set": {"card": {"title": "recipe", "rows": ["250", "25O", ""]}, "sylvia": {"label": "-1"}},
         "code": {"title": "Expressions.kt", "lines": [
             "// a when on the enum, one case less:",
             "// Add the 'HARD' branch or an 'else'",
             "fun parseGrams(raw: String): Int = try {",
             "  raw.toInt()",
             "} catch (e: NumberFormatException) { -1 }",
             "  finally { println(\"finally ran\") }",
             "",
             "parseGrams(\"25O\") = -1"]},
         "beats": [
             B("A `when` on an enum with each case needs no `else`. Leave out one case, and the message names that case: hard.",
               "A when on an enum with each case needs no else. Leave out one case, and the message names that case: hard.",
               mark=["chart"], line=[0, 1]),
             B("So a new case in the enum gives an error at each `when` that does not know it.",
               "So a new case in the enum gives an error at each when that does not know it.",
               mark=["chart"], notes=[["left", "a new case: an error", "plain"]]),
             B("`try` gives the value of its `try` block, or of the `catch` block that ran. A `finally` block runs, and does not change the value.",
               "Try gives the value of its try block, or of the catch block that ran. A finally block runs, and does not change the value.",
               mark=["sylvia"], line=[2, 3, 4, 5]),
             B("The text two, five, letter O, with a letter in place of a zero, gave minus one, and the finally block ran.",
               mark=["card", "sylvia"], line=[7], notes=[["right", "parseGrams(\"25O\") = -1", "plain"]]),
             B("In Java, `if` and `try` are statements: they do something, and give no value. In the place of a value, they stopped the Java build.",
               "In Java, if and try are statements: they do something, and give no value. In the place of a value, they stopped the Java build.",
               mark=["sylvia"]),
             B("But who looks at the calendar now, if Sylvia never looks up?", mark=["sylvia"]),
         ]},
        # ---- part 4: the core decides, and the shell reads and writes
        {"part": 4, "title": "You look and you write, and Sylvia decides",
         "chips": ["A shell and a pure core", "Read, call, write", "A core that reads the clock"],
         "show": SYLVIA, "set": {"card": {"title": "flour", "rows": ["1500 g", "", ""]}, "day": {"month": "April", "day": "1"}, "sylvia": {"label": "?"}, "list": {"rows": ["", ""]}},
         "flat": {"code": {"title": "CoreAndShell.kt", "lines": [
             "fun flourToBuy(neededGrams: Int, clock: Clock): Int {",
             "    val bag = Cupboard.flour               // 1. read",
             "    val today = LocalDate.now(clock)",
             "    val grams = gramsToBuy(neededGrams, bag, today) // 2.",
             "    ShoppingList.lines.add(",
             "        shoppingLine(\"flour\", grams, today))  // 3. write",
             "    return grams",
             "}",
             "",
             "fun shoppingLine(ingredient: String, grams: Int,",
             "    today: LocalDate): String = \"$today: buy $grams g ...\""]}},
         "beats": [
             B("You do. You open the cupboard, you read the calendar, and you write the date and the bag on her card.",
               line=[1, 2]),
             B("She gives you a number, and you write it on the list. One line, and the right one.",
               line=[3, 4, 5]),
             B("In the code, Sylvia is the functional core: each decision is in a pure function.", line=[3]),
             B("You are the imperative shell: a thin function around the core, with three steps. Read, call the core, write.",
               line=[1, 3, 5]),
             B("The text of the line is a decision, so the pure function `shoppingLine` makes it. The `add` is an effect, so it stays in the shell.",
               "The text of the line is a decision, so the pure function shopping line makes it. The add is an effect, so it stays in the shell.",
               line=[9, 10, 4]),
         ]},
        {"part": 4, "title": "Most tests go to the core",
         "chips": ["Six core tests, three shell tests", "800,004 calls, 0 lines", "No compiler checks this"],
         "show": SYLVIA, "set": {"card": CARD3, "day": {"month": "April", "day": "1"}, "sylvia": {"label": "2000"}, "list": {"rows": ["2000 g", ""]}},
         "code": {"title": "Output of CoreAndShell", "lines": [
             "gramsToBuy(1500, bag, 2026-03-31) = 1000",
             "gramsToBuy(1500, bag, 2026-04-01) = 2000",
             "8 threads, 100000 calls each:",
             "  0 wrong answers",
             "lines on the shopping list after",
             "  the calls of the core: 0",
             "shopping list:",
             "  [2026-04-01: buy 2000 g flour]"]},
         "beats": [
             B("The core made eight hundred thousand and four calls, and it wrote zero lines.",
               mark=["sylvia"], line=[0, 1, 2, 3, 4, 5], move=[["cs", "req", 0]], notes=[["left", "the core: 0 lines", "mint"]]),
             B("The shell made one call, and it wrote one line on the list.",
               mark=["shop", "list"], line=[6, 7], notes=[["left", "the core: 0 lines", "mint"], ["right", "the shell: 1 line", "mint"]]),
             B("Most tests go to the core, because the branches are there. Of nine tests in the lab, six test the core with plain values.",
               mark=["sylvia"], notes=[["low", "6 core tests, 3 shell tests", "plain"]]),
             B("The three tests of the shell still need a fixed clock and a reset of two globals.",
               mark=["shop", "day"]),
             B("This design has limits. The core alone does nothing, and no compiler tells you that a core function started to read a clock.",
               mark=["sylvia"], notes=[["right", "no compiler check", "danger"]]),
             B("And a pure rule can still be a wrong rule. Purity makes it easy to test, and does not make it correct.",
               mark=["card"]),
         ]},
        {"part": 4, "title": "Ask what a function reads that is not on the card",
         "chips": ["A short function", "Its hidden inputs", "Its side effects"],
         "show": SYLVIA, "set": {"card": CARD3, "day": {"month": "April", "day": "1"}, "sylvia": {"label": "2000"}, "list": {"rows": ["2000 g", ""]}},
         "beats": [
             B("The season opens. The children stand in a line, and each of them gets a cone.",
               mark=["shop"], set={"shop": {"tubs": 4}}, notes=[["right", "a cone for each child", "mint"]]),
             B("A pure function reads only its arguments, and changes nothing outside. You can save it, repeat it, and test it with plain values.",
               mark=["sylvia", "card"]),
             B("The calendar and the list stay at the edge, in a thin shell that reads, calls and writes.",
               mark=["day", "list"]),
             B("In your code, take one short function. Ask what it reads that is not on the card, and what it changes outside.",
               mark=["card"], notes=[["low", "what is not on the card?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/fp-01.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
