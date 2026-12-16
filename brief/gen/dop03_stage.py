"""The stage of lesson dop-03: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/dop-03.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your tool hire shop, on the last Saturday of the summer.
  The people      Gilda, the clerk with the sheet, and Ron, who builds a tree house for his daughter.
  The stake       it is her birthday tomorrow, and the tree has no house yet.
  The search      Ron needs three tools, and for each one Gilda must find the line that fits. Why does the sheet give a wrong answer?
  The first fix   Gilda keeps the rules in her head, as a chain of questions. One is missing, and she sees it only when Ron stands there.
  The turn        a printed sheet that the printer checks, with the special line at the top and the general one last.
  The return      the house stands in the tree. Which switch of yours has its general case at the top?

What each object is in code: the sheet is a switch, a line is a case, a tool is the value, its case with two small parts is a record,
the printer is the compiler, and a tool of a new kind is a new subtype.
Each number in the text below is a number of the lesson text.

The sheet is in the middle, between Gilda and Ron. The tree house is at the upper right, and the thing of the chapter is in front.
"""

# "req" is a tool that comes to the sheet, "back" is an answer, "kill" is a tool with no answer, "write" is a new line

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric tool hire shop. A large sheet with one line for each kind of tool stands in the middle. A woman in a yellow shirt, a man and a tree with a small house are around it.",
    "legend": [["a tool comes", "req"], ["an answer", "back"], ["no answer", "kill"], ["a new line", "write"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-190, -186], "phone": [0, -202]},
        "right": {"wide": [190, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "gilda": {"kind": "Visitor", "at": [-13, 0], "phone": [-8, 0], "name": "Gilda", "tag": "over", "opts": {"shirt": "yellow", "skin": "light", "hair": "#8d8790", "bun": True, "face": "right"}},
        "sheet": {"kind": "ClerkSheet", "at": [0, 0], "phone": [0, 0], "name": "Rule sheet", "opts": {"rows": 3}},
        "ron": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Ron", "opts": {"shirt": "purple", "skin": "deep", "hair": "#2a211b", "face": "left"}},
        "tree": {"kind": "TreeHouse", "at": [0, 13], "phone": [0, 8], "name": "Tree house", "tag": "over", "opts": {"build": 0}},
        "saw": {"kind": "ToolBench", "at": [0, -13], "phone": [0, -8], "name": "Saw", "opts": {"tool": "saw"}},
        "drill": {"kind": "ToolBench", "at": [0, -13], "phone": [0, -8], "name": "Drill", "opts": {"tool": "drill"}},
        "both": {"kind": "ToolBench", "at": [0, -13], "phone": [0, -8], "name": "New long saw", "opts": {"tool": "saw", "fresh": True}},
        "copier": {"kind": "CopyMachine", "at": [0, -13], "phone": [0, -8], "name": "Printer"},
        "none": {"kind": "ToolBench", "at": [0, -13], "phone": [0, -8], "name": "Empty hands", "opts": {"tool": "none"}},
        "lift": {"kind": "ToolBench", "at": [0, -13], "phone": [0, -8], "name": "Ladder", "opts": {"tool": "lift", "fresh": True}},
    },
    "links": {
        "gs": ["gilda", "sheet"],
        "sr": ["sheet", "ron"],
        "rt": ["ron", "tree"],
        "ss": ["saw", "sheet"],
        "ds": ["drill", "sheet"],
        "bs": ["both", "sheet"],
        "ps": ["copier", "sheet"],
        "ns": ["none", "sheet"],
        "ls": ["lift", "sheet"],
    },
    "steps": [
        {   # chapter 1, part 1: a switch is checked, and a chain is not. The stake
            "part": 0,
            "title": "Gilda keeps the rules in her head, and one is missing",
            "chips": ["`if (i instanceof Book b)`", "A chain: nobody checks it", "A switch: the compiler does"],
            "show": ["gilda", "sheet", "ron", "tree", "saw"],
            "set": {"sheet": {"rows": 1}},
            "beats": [
                {"say": "Tomorrow is the birthday of Ron's daughter, and her tree has no house yet. He needs a saw, now.",
                 "mark": ["ron"], "move": [["ss", "req", 900]]},
                {"say": "Gilda knows the rules by heart. She asks three questions, and then she has no answer.",
                 "mark": ["gilda"], "move": [["gs", "kill", 1200, "back"]],
                 "notes": [["left", "IllegalStateException: unreachable?", "danger"]]},
                {"say": "So you print a sheet, with one line for each kind. The printer stops when a line is missing.",
                 "mark": ["sheet"], "set": {"sheet": {"rows": 3, "gap": 3}},
                 "notes": [["right", "switch: does not compile", "mint"]]},
                {"say": "In the code, the sheet is a switch over a sealed type, and the printer is the compiler.",
                 "mark": ["sheet"], "set": {"sheet": {"gap": 0, "hot": 3}}},
                {"say": "Ron gets his saw. The next tool comes in a box.",
                 "mark": ["ron"]},
            ],
        },
        {   # chapter 2, part 2: a record pattern opens the record
            "part": 1,
            "title": "The line opens the box, and reads both labels",
            "chips": ["`case Line(Point(...), ...)`", "Open the record in the case", "The names are free: take care"],
            "show": ["gilda", "sheet", "ron", "tree", "drill"],
            "set": {"tree": {"build": 1}, "drill": {"open": True}},
            "beats": [
                {"say": "The drill comes in a red box. Gilda takes it out, and looks for the number.",
                 "mark": ["drill"], "move": [["ds", "req", 900]]},
                {"say": "Now a line of the sheet does it. Open the box, it says: first the size, then the weight.",
                 "mark": ["sheet"], "set": {"drill": {"open": True}, "sheet": {"hot": 2}}},
                {"say": "In the code, this is a record pattern. The parts of the record get names, and you call no accessor.",
                 "mark": ["drill"],
                 "notes": [["left", "Line(Point(x1, y1), Point(x2, y2))", "plain"]]},
                {"say": "But she can read the labels in the wrong order, and no printer sees it.",
                 "mark": ["gilda"],
                 "notes": [["right", "swapped names: pages=Dune", "danger"]]},
                {"say": "A floor is in the tree. Now Ron wants a long saw, and it is new too.",
                 "mark": ["tree"]},
            ],
        },
        {   # chapter 3, part 3: the first case that fits wins
            "part": 2,
            "title": "The new long saw fits two lines",
            "chips": ["`case Book b when b.isNew()`", "Two lines fit one value", "The one at the top wins"],
            "show": ["gilda", "sheet", "ron", "tree", "both"],
            "set": {"tree": {"build": 1}},
            "beats": [
                {"say": "A long saw stays out for many days. A new one does not, because all people want it.",
                 "mark": ["both"], "move": [["bs", "req", 900]]},
                {"say": "This one is long and new. Two lines fit, and the sheet does not tell you.",
                 "mark": ["sheet"], "set": {"sheet": {"hot": 1}},
                 "notes": [["left", "large print first: 42 days", "sand"]]},
                {"say": "Gilda takes the first line that fits. Change the two lines, and Ron must come back much earlier.",
                 "mark": ["gilda"], "set": {"sheet": {"hot": 2}},
                 "notes": [["right", "new first: 7 days", "sand"]]},
                {"say": "In the code, each condition after the word when is a guard. The compiler does not compare two guards.",
                 "mark": ["sheet"]},
                {"say": "So you test the thing that fits both. And then the printer stops, with a red lamp.",
                 "mark": ["both"]},
            ],
        },
        {   # chapter 4, part 4: the general case comes last
            "part": 3,
            "title": "The general line is at the top, and the printer refuses",
            "chips": ["`case Book b -> 21`", "No guard: it takes each book", "Last in its group, never first"],
            "callout": ["next", "Rule", "Put the special case first, and the general one last."],
            "show": ["gilda", "sheet", "ron", "tree", "copier"],
            "set": {"tree": {"build": 1}},
            "beats": [
                {"say": "A helper moved one line to the top: each saw, three weeks. It looks tidy.",
                 "mark": ["sheet"], "set": {"sheet": {"hot": 1}}, "move": [["ps", "kill", 900]]},
                {"say": "Now no saw ever comes to the lines below. The printer sees that, and prints nothing.",
                 "mark": ["copier"],
                 "notes": [["left", "this case label is dominated", "danger"]]},
                {"say": "With no general line at all, it stops too.",
                 "mark": ["copier"]},
                {"say": "In the code, the Java compiler checks both. The one of Kotlin does not see the first mistake, so there you need a test.",
                 "mark": ["sheet"]},
                {"say": "The line goes to the end of its group. Ron comes to the desk, and has nothing in his hands.",
                 "mark": ["ron"], "set": {"sheet": {"hot": 3}}},
            ],
        },
        {   # chapter 5, part 5: a null needs its own case
            "part": 4,
            "title": "Nothing on the desk is not a kind of tool",
            "chips": ["`case null -> \"missing\"`", "`default` does not take it", "Best: refuse it before"],
            "show": ["gilda", "sheet", "ron", "tree", "none"],
            "set": {"tree": {"build": 1}},
            "beats": [
                {"say": "He lost the ticket, and he cannot say what he wants. Gilda looks at an empty bench.",
                 "mark": ["none"]},
                {"say": "The last line says: all other things. Nothing is not a thing, so the sheet falls from the wall.",
                 "mark": ["sheet"], "set": {"sheet": {"rows": 4, "other": True}}, "move": [["ns", "kill", 900]],
                 "notes": [["left", "no case null: NullPointerException", "danger"]]},
                {"say": "In the code, the default of Java takes no null. Write a line for it, or refuse it at the door.",
                 "mark": ["sheet"],
                 "notes": [["right", "Kotlin, else: other", "sand"]]},
                {"say": "Gilda likes the door. Then you hear at once who came with nothing.",
                 "mark": ["gilda"]},
                {"say": "Ron finds the ticket in his shoe. It says ladder, and that is a word of this morning.",
                 "mark": ["ron"]},
            ],
        },
        {   # chapter 6, part 6: an old program can meet a new subtype. The return
            "part": 5,
            "title": "The sheet is from yesterday, and the ladder is from today",
            "chips": ["`Client` was not compiled again", "The old sheet, a new kind", "Build again after each update"],
            "show": ["gilda", "sheet", "ron", "tree", "lift"],
            "set": {"tree": {"build": 1}, "sheet": {"rows": 3}},
            "beats": [
                {"say": "The company sent a ladder this morning. The sheet is from yesterday, and it was complete then.",
                 "mark": ["lift"], "move": [["ls", "kill", 900]]},
                {"say": "Gilda does not guess. She says loudly that this kind is new, and you are glad.",
                 "mark": ["gilda"],
                 "notes": [["left", "java.lang.MatchException", "danger"]]},
                {"say": "In the code, the compiler checked the old list. So build again when the other team sends a new jar.",
                 "mark": ["sheet"], "set": {"sheet": {"rows": 4, "hot": 4}}, "move": [["gs", "write", 600]]},
                {"say": "The ladder goes out, and at night the house stands in the tree.",
                 "mark": ["tree"], "set": {"tree": {"build": 3}}, "move": [["sr", "back", 400], ["rt", "back", 1600]]},
                {"say": "Which switch of yours has its general case at the top?",
                 "mark": ["sheet"]},
            ],
        },
    ],
}
