#!/usr/bin/env python3
"""The story video of dop-02, "Sealed types": writes content/story/dop-02.json (rules: brief/STORY.md).

The plan:
- The place: your game library. Children borrow board games, and a shelf has one place for each kind of game.
- The people: Rhoda (at the desk, with a sheet that has one line for each kind: the switch) and Lionel (a boy whose
  club starts at six: the value that comes in).
- The stake: Lionel brings a box of a kind that no line on the sheet knows, and he must be at his club before six.
- The steps of the idea: a sealed type closes the list of its direct subtypes (permits, the same file, Kotlin); each
  branch is final, sealed or non-sealed (one open place for a partner); a parent that is not abstract is a value too;
  one package or one module; a switch with no default finds the new subtype (the five parts of the lesson, in order).
- The first fix that fails: a last line on the sheet for "all the rest" (an else, a default). It answers for a kind
  that nobody chose: a game in repair gets a reminder in zero days.
- The turn: a lock on the shelf (sealed), one green place for the friend (non-sealed), no white box (abstract), and
  no grey line at the end (no default), so the compiler lists each switch to change.
- The real thing: SealedBasics, NonSealedDemo, ConcreteParent, the sealed-packages folder and StatusSwitches, two UML
  class diagrams of the hierarchies, and the errors of javac and kotlinc.
- The cost or the limit: the list is only of direct subtypes; one package or one module; the check is at compile
  time only, so a program that you do not compile again can meet a new subtype.
- The return: Lionel is at his club before six. In your code, look for each default or else in a switch on a sealed
  type, and for each sealed class that is not abstract.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from flat import uml  # noqa: E402


def B(say, voice=None, **kw):
    b = {"say": say}
    if voice:
        b["voice"] = voice
    b.update(kw)
    return b


CORE = ["rhoda", "sheet", "lionel", "wall"]

REQUEST = uml(
    [{"id": "req", "name": "Request", "st": "sealed interface", "x": 400, "y": 70},
     {"id": "borrow", "name": "Borrow", "st": "record", "x": 170, "y": 300, "fields": ["isbn: String", "days: int"]},
     {"id": "renew", "name": "Renew", "st": "record", "x": 400, "y": 300, "fields": ["extraDays: int"]},
     {"id": "ret", "name": "Return", "st": "record", "x": 620, "y": 300},
     {"id": "donate", "name": "Donate", "st": "class", "x": 690, "y": 150, "n": 1}],
    [{"id": "l-borrow", "from": "borrow", "to": "req", "kind": "implements"},
     {"id": "l-renew", "from": "renew", "to": "req", "kind": "implements"},
     {"id": "l-ret", "from": "ret", "to": "req", "kind": "implements"},
     {"id": "l-donate", "from": "donate", "to": "req", "kind": "implements", "label": "not permitted", "n": 1}],
    label="A UML class diagram. Request is a sealed interface that permits three records: Borrow, Renew and Return. "
          "A fourth class, Donate, tries to implement it, and it is not permitted.")

ITEMS = uml(
    [{"id": "item", "name": "LibraryItem", "st": "sealed interface", "x": 400, "y": 45},
     {"id": "book", "name": "Book", "st": "record, final", "x": 130, "y": 185, "fields": ["title: String"]},
     {"id": "disc", "name": "Disc", "st": "sealed interface", "x": 400, "y": 185},
     {"id": "partner", "name": "PartnerItem", "st": "non-sealed interface", "x": 660, "y": 185, "methods": ["partnerId(): String"]},
     {"id": "dvd", "name": "Dvd", "st": "record", "x": 300, "y": 360, "fields": ["title: String"]},
     {"id": "cd", "name": "AudioCd", "st": "record", "x": 480, "y": 360, "fields": ["title: String"]},
     {"id": "box", "name": "ArchiveBox", "st": "record", "x": 680, "y": 360, "fields": ["partnerId: String"]}],
    [{"id": "l-book", "from": "book", "to": "item", "kind": "implements"},
     {"id": "l-disc", "from": "disc", "to": "item", "kind": "extends"},
     {"id": "l-partner", "from": "partner", "to": "item", "kind": "extends"},
     {"id": "l-dvd", "from": "dvd", "to": "disc", "kind": "implements"},
     {"id": "l-cd", "from": "cd", "to": "disc", "kind": "implements"},
     {"id": "l-box", "from": "box", "to": "partner", "kind": "implements"}],
    label="A UML class diagram. LibraryItem is a sealed interface with three branches: Book, a final record; Disc, a "
          "sealed interface with the records Dvd and AudioCd; and PartnerItem, a non-sealed interface. ArchiveBox, "
          "a record of a partner library, implements PartnerItem.")

STORY = {
    "slug": "dop-02", "lesson": "dop-02", "section": 0,
    "title": "A lock on the shelf and no grey line: sealed types the compiler can check",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric game library. Rhoda stands at the left side, and a sheet with one line for each kind of game "
           "stands in the middle. Lionel waits at the right side. A shelf with one place for each kind of game is at "
           "the back, and a game box, a parcel or a van is in front.",
    "legend": [["a game", "req"], ["a game with no line", "kill"], ["a look", "ping"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-190, -186]}, "right": {"wide": [190, -186]},
    },
    "things": {
        "rhoda": {"kind": "Visitor", "at": [-13, 0], "name": "Rhoda", "tag": "over",
                  "opts": {"shirt": "green", "skin": "deep", "hair": "#2a211b", "bun": True, "glasses": True, "face": "right"}},
        "sheet": {"kind": "ClerkSheet", "at": [0, 0], "name": "Sheet", "opts": {"rows": 3}},
        "lionel": {"kind": "Person", "at": [13, 0], "name": "Lionel",
                   "opts": {"shirt": "yellow", "skin": "light", "hair": "#a5632f", "face": "left"}},
        "wall": {"kind": "GameWall", "at": [0, 13], "name": "Shelf", "tag": "over", "opts": {"kinds": 3}},
        "box": {"kind": "GameBox", "at": [0, -13], "name": "New game", "opts": {"fresh": True}},
        "guest": {"kind": "Parcel", "at": [0, -13], "name": "From a friend"},
        "plain": {"kind": "GameBox", "at": [0, -13], "name": "White box", "opts": {"plain": True}},
        "van": {"kind": "Van", "at": [0, -13], "name": "Van of a friend"},
        "sick": {"kind": "GameBox", "at": [0, -13], "name": "Broken game", "opts": {"broken": True}},
    },
    "links": {
        "rs": ["rhoda", "sheet"], "sl": ["sheet", "lionel"], "ws": ["wall", "sheet"], "bs": ["box", "sheet"],
        "gs": ["guest", "sheet"], "ps": ["plain", "sheet"], "vs": ["van", "sheet", {"variant": "dashed"}],
        "ks": ["sick", "sheet"],
    },
    "steps": [
        # ---- part 0: a sealed type closes the list of its subtypes
        {"part": 0, "title": "Lionel brings a kind that no line knows",
         "chips": ["One line for each kind", "A new kind on the shelf", "No line fits"],
         "show": CORE + ["box"],
         "beats": [
             B("Lionel's club starts at six. He puts a game box on the desk of your game library, and he asks how long he can keep it.",
               mark=["lionel", "box"], move=[["bs", "req", 0]]),
             B("Rhoda goes down her sheet: board games, cards, dice. No line fits.",
               mark=["sheet"], set={"sheet": {"rows": 4, "gap": 4}}, notes=[["right", "no line fits", "danger"]]),
             B("Yesterday, a helper put a new kind of game on the shelf. Nobody told Rhoda.",
               mark=["wall"], move=[["ws", "kill", 0]]),
             B("Lionel looks at the clock. How can Rhoda know each kind before it comes?", mark=["lionel"]),
         ]},
        {"part": 0, "title": "A sealed type names each permitted subtype",
         "chips": ["`sealed interface Request permits ...`", "The compiler knows the full list", "`Donate` is not in it"],
         "show": CORE + ["box"],
         "flat": {"svg": REQUEST},
         "beats": [
             B("In the code, a member of a library can ask for three things: borrow a book, renew a loan, or return it.",
               hi=["borrow", "renew", "ret"], n=0),
             B("With an ordinary interface, each class in each package can add a fourth one. Your chain of if and else does not know it, so the last else gets it.",
               hi=["req"], n=0),
             B("So you put a lock on the shelf: only the kinds on your list have a place. In the code, that is a sealed type.",
               hi=["req"], n=0),
             B("`Request` names its permitted subtypes after the word `permits`: borrow, renew and return.",
               "Request names its permitted subtypes after the word permits: borrow, renew and return.",
               hi=["req", "borrow", "renew", "ret", "l-borrow", "l-renew", "l-ret"], n=0),
             B("The three are records, and a record is final. Nothing can extend them.", hi=["borrow", "renew", "ret"], n=0),
             B("Now a class that is not in the list, `Donate`, tries to implement `Request`. Make a guess: does it compile?",
               "Now a class that is not in the list, Donate, tries to implement Request. Make a guess: does it compile?",
               hi=["donate", "l-donate"], n=1),
             B("No. `javac` stopped: class is not allowed to extend sealed class Request.",
               "No. Java c stopped: class is not allowed to extend sealed class Request.", hi=["donate", "l-donate"], n=1),
         ]},
        {"part": 0, "title": "The list is of direct subtypes, in one place",
         "chips": ["No `permits` in one file", "`Renew.isSealed()`: false", "Kotlin: package and module"],
         "show": CORE + ["box"],
         "set": {"wall": {"lock": True}},
         "code": {"title": "SealedBasics.java, and the compiler", "lines": [
             "sealed interface Request",
             "    permits Borrow, Renew, Return {}",
             "static final class Donate implements Request",
             "// error: class is not allowed to extend",
             "//   sealed class: Request",
             "",
             "Renew.isSealed():   false",
             "// Kotlin: class Donate : Request compiles"]},
         "beats": [
             B("Now the shelf has a lock. A new place can come only when you change the list.",
               mark=["wall"], notes=[["left", "Donate: not permitted", "danger"]], line=[2, 3, 4]),
             B("Java has two more rules. If all subtypes are in the same file, you can leave `permits` out. Then `javac` found `Donate` by itself.",
               "Java has two more rules. If all subtypes are in the same file, you can leave permits out, and java c found Donate by itself.",
               mark=["sheet"], line=[0, 1]),
             B("And the list is about direct subtypes only. A record below it is not sealed: is sealed gave false for `Renew`.",
               "And the list is about direct subtypes only. A record below it is not sealed: is sealed gave false for Renew.",
               mark=["wall"], line=[6]),
             B("Kotlin has no `permits`. Its list is all direct subtypes in the same package and the same module.",
               "Kotlin has no permits. Its list is all direct subtypes in the same package and the same module.",
               mark=["sheet"], line=[7]),
             B("So in Kotlin, `Donate` compiled next to the others, and the list had four names. In a different package, it did not compile.",
               "So in Kotlin, Donate compiled next to the others, and the list had four names. In a different package, it did not compile.",
               mark=["sheet"], notes=[["right", "Kotlin: same package", "plain"]]),
             B("The list is also in the class file, so the JVM checks it too. Sealed types came with JDK seventeen.",
               mark=["wall"]),
         ]},
        # ---- part 1: final, sealed or non-sealed
        {"part": 1, "title": "One green place is open for the friend",
         "chips": ["`final`, `sealed` or `non-sealed`", "One open branch", "Games that nobody can lend"],
         "show": CORE + ["guest"],
         "set": {"wall": {"lock": True}},
         "beats": [
             B("Your friend from the next town has games too. His games come in boxes that you never saw.",
               mark=["guest"], move=[["gs", "req", 0]]),
             B("If you lock them out, Lionel has nothing for tonight.", mark=["lionel"]),
             B("So one place of the shelf gets a green frame. What your friend sends goes there, whatever it is.",
               mark=["wall"], set={"wall": {"kinds": 4, "guest": True}}, notes=[["right", "the green place: open", "mint"]]),
             B("And the sheet gets one line for the green place. It is complete again.",
               mark=["sheet"], set={"sheet": {"rows": 4, "hot": 4}}),
             B("Why does each place need a word? The lock stops at the direct subtypes, so each subtype must say what can come below it.",
               mark=["wall"], notes=[["left", "a word for each branch", "sand"]]),
         ]},
        {"part": 1, "title": "Final, sealed again, or open below",
         "chips": ["`Book`, `Disc`, `PartnerItem`", "Three words for three branches", "No word: no compile"],
         "show": CORE + ["guest"],
         "flat": {"svg": ITEMS},
         "beats": [
             B("A library lends books and discs. It also lends items of partner libraries, and the partners write their own classes.",
               hi=["item"]),
             B("`Book` is a record, so it is final: nothing comes below it.",
               "Book is a record, so it is final: nothing comes below it.", hi=["book", "l-book"]),
             B("`Disc` is sealed again, with its own list: a DVD and an audio CD.",
               "Disc is sealed again, with its own list: a DVD and an audio CD.",
               hi=["disc", "dvd", "cd", "l-disc", "l-dvd", "l-cd"]),
             B("`PartnerItem` is non-sealed: each class, in each package, can implement it. That is the green place.",
               "Partner item is non-sealed: each class, in each package, can implement it. That is the green place.",
               hi=["partner", "l-partner"]),
             B("A partner wrote `ArchiveBox`, which is not in the file of the library, and it compiled.",
               "A partner wrote Archive Box, which is not in the file of the library, and it compiled.",
               hi=["box", "l-box", "partner"]),
             B("With no word on `PartnerItem`, `javac` said: sealed or non-sealed modifiers expected.",
               "With no word on partner item, java c said: sealed or non-sealed modifiers expected.", hi=["partner"]),
             B("Kotlin has no non-sealed. A plain interface below a sealed one does the same.", hi=["partner"]),
         ]},
        {"part": 1, "title": "One open branch, and the switch is still complete",
         "chips": ["`case PartnerItem p`", "Three cases, no `default`", "Open types everywhere"],
         "show": CORE + ["guest"],
         "set": {"wall": {"lock": True, "kinds": 4, "guest": True}, "sheet": {"rows": 4, "hot": 4}},
         "code": {"title": "NonSealedDemo.java, and its output", "lines": [
             "return switch (item) {",
             "  case Book b -> \"book \" + b.title();",
             "  case Disc d -> \"disc \" + d;",
             "  case PartnerItem p ->",
             "    \"partner \" + p.partnerId();",
             "};",
             "",
             "partner city-archive"]},
         "beats": [
             B("Does one open branch make the full list useless? No, look at the switch.", mark=["sheet"], line=[0]),
             B("It has three cases and no `default`. One case covers the sealed branch: the DVDs and the audio CDs.",
               "It has three cases and no default. One case covers the sealed branch: the DVDs and the audio CDs.",
               mark=["sheet"], line=[1, 2]),
             B("The case for `PartnerItem` gets each partner class, also one that comes next year.",
               "The case for partner item gets each partner class, also one that comes next year.",
               mark=["guest"], line=[3, 4]),
             B("The demo gave it an archive box, and the line was: partner city archive.",
               mark=["sheet"], line=[7], notes=[["right", "partner city-archive", "mint"]]),
             B("So use non-sealed where other people must add types, and only there.",
               mark=["wall"], notes=[["left", "non-sealed: only where needed", "sand"]]),
         ]},
        # ---- part 2: a parent that is not abstract
        {"part": 2, "title": "The white box is a game, and no kind of game",
         "chips": ["`sealed static class Extension`", "Two cases are not enough", "A value with no meaning"],
         "show": CORE + ["plain"],
         "set": {"wall": {"lock": True}},
         "code": {"title": "ConcreteParent.java", "lines": [
             "sealed static class Extension",
             "    permits FixedDays, SameAgain {}",
             "// two cases only:",
             "// error: the switch expression does not",
             "//   cover all possible input values",
             "",
             "case Extension plain -> \"no rule\";",
             "new Extension():  no rule"]},
         "beats": [
             B("Behind the parcels stands a white box. Rhoda has a line for each place of the shelf, and still the sheet says that something is missing.",
               mark=["plain"], set={"sheet": {"rows": 4, "gap": 4}}, move=[["ps", "kill", 0]]),
             B("It is the white box. Somebody made a game that is only a game, and not one of your kinds.", mark=["plain"]),
             B("In the code, a renewal adds days: a fixed number, or the length of the loan again. The parent is a sealed class, and a person forgot the word abstract.",
               mark=["sheet"], line=[0, 1]),
             B("With only the two cases, `javac` said: the switch expression does not cover all possible input values.",
               "With only the two cases, java c said: the switch expression does not cover all possible input values.",
               mark=["sheet"], line=[2, 3, 4]),
             B("The message is correct. You can make an object of the parent, and it is neither of the two kinds.",
               mark=["plain"], notes=[["left", "new Extension(): legal", "danger"]]),
             B("With a third case, the switch compiles, and the program has a value with no meaning. Its line says: no rule.",
               mark=["sheet"], line=[6, 7], notes=[["left", "new Extension(): no rule", "danger"]]),
         ]},
        {"part": 2, "title": "Make the parent abstract, or an interface",
         "chips": ["`sealed abstract class` or an interface", "The third value cannot exist", "Kotlin: always abstract"],
         "show": CORE + ["plain"],
         "set": {"wall": {"lock": True}},
         "code": {"title": "ConcreteParent.java, the repair", "lines": [
             "sealed abstract static class Extension",
             "    permits FixedDays, SameAgain {}",
             "",
             "new Extension()",
             "// error: Extension is abstract;",
             "//   cannot be instantiated",
             "",
             "// Kotlin: Extension() does not compile"]},
         "beats": [
             B("It is better that nobody can make such a box. In the code, the parent is then abstract, or an interface.",
               mark=["sheet"], set={"sheet": {"rows": 3, "gap": 0}}, line=[0, 1]),
             B("With `abstract`, the white box cannot exist. `javac` said: Extension is abstract, and cannot be instantiated.",
               "With abstract, the white box cannot exist. Java c said: Extension is abstract, and cannot be instantiated.",
               mark=["plain"], line=[3, 4, 5], notes=[["right", "Extension is abstract", "mint"]]),
             B("Now two cases are sufficient. Use this way, and not the third case.", mark=["sheet"]),
             B("Kotlin does not have this problem. Its documentation says that a sealed class is always abstract.",
               mark=["sheet"], line=[7]),
             B("An interface is the safest parent, because no object can have only that type.",
               mark=["wall"], notes=[["left", "an interface: the safest", "sand"]]),
         ]},
        # ---- part 3: one package, or one module
        {"part": 3, "title": "The list is good only in one house",
         "chips": ["`permits library.book.Book`", "The unnamed module", "Subtypes in two packages"],
         "show": CORE + ["van"],
         "set": {"wall": {"lock": True, "kinds": 4, "guest": True}},
         "code": {"title": "javac/sealed-packages", "lines": [
             "package library.api;",
             "public sealed interface LibraryItem",
             "    permits library.book.Book {}",
             "// error: class LibraryItem in unnamed",
             "//   module cannot extend a sealed class",
             "//   in a different package",
             "",
             "+ module-info.java: it compiled"]},
         "beats": [
             B("A van stops at the door. Your friend wants a place on your list, and he wants to keep the games at his house.",
               mark=["van"], move=[["vs", "req", 0]]),
             B("Rhoda says no. When he adds one at night, her sheet is old in the morning.",
               mark=["rhoda"], notes=[["right", "the list must be complete", "plain"]]),
             B("In the code, the sealed type is in one package, and the record `Book` is in a different package.",
               "In the code, the sealed type is in one package, and the record Book is in a different package.",
               mark=["sheet"], line=[0, 1, 2]),
             B("`javac` refused the two files: a class in the unnamed module cannot extend a sealed class in a different package.",
               "Java c refused the two files: a class in the unnamed module cannot extend a sealed class in a different package.",
               mark=["van"], line=[3, 4, 5], notes=[["left", "in unnamed module cannot extend", "danger"]]),
             B("A module is a group of packages, with a file called module info at its root. Most programs do not have this file.",
               mark=["wall"]),
             B("Then all the code is in the unnamed module, and the rule is the same package. With a module file, the same two files compiled.",
               mark=["sheet"], line=[7]),
         ]},
        {"part": 3, "title": "The compiler must see the full list at once",
         "chips": ["Kotlin: same package, same module", "One promise, one place", "A list from a different project"],
         "show": CORE + ["van"],
         "set": {"wall": {"lock": True, "kinds": 4, "guest": True}},
         "code": {"title": "Kotlin, a subtype in package b", "lines": [
             "package b",
             "class Bad : a.Status()",
             "// a class can only extend a sealed class",
             "//   or interface declared in the same",
             "//   package"]},
         "beats": [
             B("The rule of Kotlin is the same package and the same module, also with Java modules.",
               mark=["sheet"], line=[0, 1, 2, 3, 4]),
             B("Why is there such a rule? The word sealed promises a full list, and the compiler can keep the promise only if it sees the full list at one time.",
               mark=["wall"]),
             B("A subtype in a different project has its own releases, so the list can be old when you read it.",
               mark=["van"], notes=[["left", "a list from far away: old", "danger"]]),
             B("In practice, the rule costs nothing. The subtypes are usually small records, and they can be inside the sealed interface itself.",
               mark=["wall"], notes=[["right", "keep them in one package", "mint"]]),
             B("So the games of your friend stay behind the green frame. Yours are small, and they stand in one room.",
               mark=["wall"]),
         ]},
        # ---- part 4: a switch with no default
        {"part": 4, "title": "A grey line answers for the broken game",
         "chips": ["`default -> 0`", "Two switches stop, one does not", "Reminder in zero days"],
         "show": CORE + ["sick"],
         "set": {"wall": {"lock": True}},
         "flat": {"code": {"title": "StatusSwitches.java", "lines": [
             "static boolean canLendToday(CopyStatus s) {",
             "    return switch (s) {          // exhaustive, no default",
             "        case OnShelf shelf -> true;",
             "        case OnLoan loan -> false;",
             "        case OnHold hold -> false;",
             "        case Missing missing -> false;",
             "    };",
             "}",
             "static int reminderDays(CopyStatus s) {",
             "    return switch (s) {",
             "        case OnLoan loan -> loan.daysLeft();",
             "        case OnHold hold -> 3;",
             "        default -> 0;            // and anything else",
             "    };"]}},
         "beats": [
             B("Then a child gives back a game with a crack in it. It goes to repair."),
             B("In the code, one copy of a book can be on the shelf, on loan, on hold, or missing. The library now adds a fifth status: in repair.",
               line=[2, 3, 4, 5]),
             B("A switch is exhaustive when its cases cover each possible value. For a sealed type, the compiler can check this.",
               line=[0, 1, 6]),
             B("`canLendToday` has one case for each status, and no `default`.",
               "Can lend today has one case for each status, and no default.", line=[1, 2, 3, 4, 5]),
             B("`reminderDays` ends with a grey line: `default`, zero days. It means: all the rest.",
               "Reminder days ends with a grey line: default, zero days. It means: all the rest.", line=[8, 12]),
             B("Make a guess: when you add the status for repair, which functions stop the build?", line=[0, 8]),
         ]},
        {"part": 4, "title": "No grey line, so the compiler lists the work",
         "chips": ["`Add the 'is InRepair' branch`", "A list of the code to change", "A default that nobody chose"],
         "show": CORE + ["sick"],
         "set": {"wall": {"lock": True, "kinds": 4}},
         "code": {"title": "The compilers, and the output", "lines": [
             "StatusSwitches.java:21: error: the switch",
             "  expression does not cover all possible",
             "  input values",
             "StatusSwitches.java:30: error: ...",
             "kotlinc: Add the 'is InRepair' branch",
             "  or an 'else' branch.",
             "",
             "in repair ...  reminder in 0 days"]},
         "beats": [
             B("`javac` stopped at two of the three functions: the label and the check for today.",
               "Java c stopped at two of the three functions: the label and the check for today.",
               mark=["sheet"], set={"sheet": {"rows": 4, "gap": 4}}, line=[0, 1, 2, 3]),
             B("`kotlinc` found the same two, and it named the branch that is missing.",
               "Kotlin c found the same two, and it named the branch that is missing.", mark=["sheet"], line=[4, 5]),
             B("The third function had the grey line, so it compiled. After the repair of the other two, a copy in repair got a reminder in zero days.",
               mark=["sick"], set={"sheet": {"rows": 4, "gap": 0, "other": True, "hot": 4}}, line=[7],
               notes=[["left", "reminder in 0 days", "danger"]]),
             B("But the repair has an end date too. The default gave an answer, and nobody chose it.", mark=["sick"]),
             B("So cut the grey line off, and write one case for each subtype. Then a new subtype gives you a list of the code to change.",
               mark=["sheet"], set={"sheet": {"other": False, "hot": 0}}, notes=[["right", "no default: a list of work", "mint"]]),
             B("A guide from the OpenJDK team says: by default, avoid default. Use it only if all other values is one real answer.",
               mark=["rhoda"]),
             B("One limit stays: the check is at compile time. A program that you do not compile again can meet a new subtype.",
               mark=["wall"]),
         ]},
        {"part": 4, "title": "Lionel is at his club before six",
         "chips": ["A sealed list of kinds", "One case for each subtype", "A default that answers for the unknown"],
         "show": CORE + ["box"],
         "set": {"wall": {"lock": True, "kinds": 4, "guest": True}, "sheet": {"rows": 4, "hot": 2}, "box": {"fresh": False}},
         "beats": [
             B("Back in your game library. Each kind has a place on the locked shelf, and the friend has his green place.",
               mark=["wall"]),
             B("Rhoda finds the line of the game at once. Lionel gets the right card, and he is at his club before six.",
               mark=["lionel"], move=[["sl", "req", 0]]),
             B("A sealed type closes the list. Each branch says final, sealed or non-sealed, the parent is abstract, and each switch has one case for each subtype.",
               mark=["sheet"], notes=[["right", "sealed, no default", "mint"]]),
             B("In your code, look for each default or else in a switch on a sealed type.",
               mark=["sheet"], notes=[["left", "a default on a sealed type?", "sand"]]),
             B("Where does a default of yours answer for something that you do not know?", mark=["rhoda"]),
         ]},
    ],
}

out = ROOT / "content/story/dop-02.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
