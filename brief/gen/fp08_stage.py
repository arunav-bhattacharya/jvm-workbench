"""The stage of lesson fp-08: one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/fp-08.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your school canteen, where the menu hangs on a board.
  The people      Hilda, the cook, and Roy, a boy who must not eat nuts.
  The stake       Roy read the menu in the morning. At noon, the menu is different, and the cake has nuts.
  The search      he read the correct board. Who changed it after that?
  The first fix   a sign that says "do not touch". The sign does not stop the cook.
  The turn        Roy gets a printed copy. And each new menu is a new version, so the old one stays true.
  The return      noon, Roy eats soup, and his copy and his plate agree. Which list in your code can a different person change?

What each object is in code: the board is a mutable list, the printed copy is an immutable value, Hilda is the code that holds the same list,
the kitchen book with its versions is a persistent list, the fridge is the world outside, and you are the pure core.
Each number in the text below is a number of the lesson text.

How code is said: `val` is "val", `tailrec` is "tail rec", `toList` is "to list".

You are in the middle, the board at the upper left, Roy at the lower left, the fridge or the book at the upper right, the copy at the lower right.
"""

# "req" is a menu or a dish, "kill" is a change that nobody saw, "mine" is a copy

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric school canteen. A cook stands at her pan in the middle. A board with the menu is at the left side, "
           "a boy waits in front, and a fridge stands at the right side. A printed menu is next to it.",
    "legend": [["a menu or a dish", "req"], ["a change that nobody saw", "kill"], ["a copy", "mine"]],
    "view": {"wide": [-350, -206, 700, 444], "phone": [-170, -220, 340, 470]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
    },
    "things": {
        "board": {"kind": "NoteCard", "at": [-13, 0], "phone": [-8, 0], "name": "Menu board", "tag": "over", "opts": {"title": "menu", "rows": ["soup", "", ""], "color": "#b9dfb0"}},
        "hilda": {"kind": "WorkTable", "at": [0, 0], "phone": [0, 0], "name": "Hilda", "opts": {"shirt": "orange", "skin": "light", "hair": "#8d8d93", "bun": True, "item": "pan"}},
        "roy": {"kind": "Person", "at": [0, -13], "phone": [0, -9], "name": "Roy", "opts": {"shirt": "blue", "skin": "deep", "hair": "#2a211b", "face": "right"}},
        "copy": {"kind": "NoteCard", "at": [13, 0], "phone": [9, 0], "name": "Roy's copy", "opts": {"title": "menu", "rows": ["soup", "", ""], "color": "#a9c9ea"}},
        "fridge": {"kind": "Fridge", "at": [0, 13], "phone": [-1, 10], "name": "Fridge", "tag": "over"},
        "line": {"kind": "Crowd", "at": [0, 13], "phone": [0, 8], "name": "The line", "tag": "over", "opts": {"people": 5}},
    },
    "links": {
        "bh": ["hilda", "board"],
        "rh": ["roy", "hilda"],
        "hc": ["hilda", "copy"],
        "hf": ["hilda", "fridge"],
        "hl": ["hilda", "line"],
    },
    "steps": [
        {   # chapter 1, part 1: a read-only list
            "part": 0,
            "title": "Roy read soup in the morning, and at noon the board says pie",
            "chips": ["`Menu(\"week-7\", backing)`", "List is only a view", "Other code changes your list"],
            "show": ["board", "hilda", "roy", "fridge"],
            "beats": [
                {"say": "Roy must not eat nuts. So each morning he reads the menu board in your school canteen, and today it says soup.",
                 "mark": ["roy"]},
                {"say": "Then Hilda, the cook, finds some apples. She writes a pie on the board, and it has nuts.",
                 "mark": ["board"], "move": [["bh", "kill", 2600]], "set": {"board": {"rows": ["soup", "nut pie", ""]}}, "notes": [["left", "after backing += \"pie\": [soup, pie]", "danger"]]},
                {"say": "A sign on the board says: do not touch. It stops Roy, and not Hilda.", "mark": ["hilda"]},
                {"say": "So you print the menu for him, and his copy stays as it is.", "mark": ["copy"], "add": ["copy"], "move": [["hc", "mine", 300]],
                 "notes": [["right", "backing.toList(): [soup]", "mint"]]},
                {"say": "In the code, a read-only `List` is that sign. Copy a list when it comes into your object.",
                 "voice": "In the code, a read-only list is that sign. Copy a list when it comes into your object.",
                 "mark": ["board", "copy"]},
            ],
        },
        {   # chapter 2, part 2: persistent collections
            "part": 1,
            "title": "A new version is the old book with one new page",
            "chips": ["`v1.adding(\"cream butter\")`", "Old version and new one share", "The new list that is lost"],
            "show": ["board", "hilda", "roy", "fridge", "copy"],
            "set": {"board": {"title": "v1", "rows": ["step", "", ""], "name": "Version 1"}, "copy": {"title": "v2", "rows": ["step", "new step", ""], "name": "Version 2"}},
            "beats": [
                {"say": "A full copy is expensive for a thick book. The recipe book of Hilda grows by one step each week.",
                 "mark": ["hilda"]},
                {"say": "She does not write a new book. She makes one new page, and a note: for the rest, see the old one.",
                 "mark": ["copy"], "move": [["hc", "mine", 2200]], "notes": [["right", "100,000 steps: adding, 608 bytes", "mint"]]},
                {"say": "The old book is still true, and who reads it sees no change.", "mark": ["board"], "notes": [["left", "100,000 steps: copy, 800,064 bytes", "danger"]]},
                {"say": "In the code, this is a persistent list. `adding` gives you a new version, so keep the result.",
                 "voice": "In the code, this is a persistent list. The function adding gives you a new version, so keep the result.",
                 "mark": ["copy"]},
                {"say": "For a short list, a plain copy is good enough. Then noon comes.", "mark": ["roy"]},
            ],
        },
        {   # chapter 3, part 3: tailrec
            "part": 2,
            "title": "The slip with the sum goes along, and nobody must wait",
            "chips": ["`tailrec fun sumTo(n, acc)`", "The last call becomes a loop", "A stack that is full"],
            "show": ["board", "hilda", "roy", "line"],
            "set": {"board": {"title": "sum", "rows": ["0", "", ""], "name": "Slip"}},
            "beats": [
                {"say": "Hilda wants the sum of all meals. The first child asks the second, the second asks the third, and each one waits.",
                 "mark": ["line"], "move": [["hl", "ping", 1200]]},
                {"say": "A long line fills the room.", "mark": ["line"], "set": {"line": {"people": 8}}, "notes": [["left", "1 to 1,000,000: StackOverflowError", "danger"]]},
                {"say": "So you give them a slip. Each child adds a number, gives it on, and goes to eat.",
                 "mark": ["board"], "set": {"board": {"rows": ["0", "+ 1", "+ 2"]}, "line": {"people": 2}}, "notes": [["right", "with acc: 500000500000", "mint"]]},
                {"say": "In the code, the slip is an extra parameter. With `tailrec`, the compiler makes a loop, if the call to itself is the last thing.",
                 "voice": "In the code, the slip is an extra parameter. With tail rec, the compiler makes a loop, if the call to itself is the last thing.", "mark": ["hilda"]},
                {"say": "For a list, `fold` does it in one line. After lunch, look into the fridge.",
                 "voice": "For a list, fold does it in one line. After lunch, look into the fridge.", "mark": ["line"]},
            ],
        },
        {   # chapter 4, part 4: core and shell
            "part": 3,
            "title": "You decide from a list, and Hilda opens the fridge",
            "chips": ["`decideFridge(leftovers, now)`", "The core decides, the shell acts", "A rule that sits in the shell"],
            "callout": ["next", "Rule", "The shell reads and acts. The core gets plain values, and gives decisions back as values."],
            "show": ["board", "hilda", "roy", "fridge"],
            "set": {"board": {"title": "leftovers", "rows": ["soup, 4 d", "rice, 30 h", ""], "name": "List"}},
            "beats": [
                {"say": "Food stays there for three days, and not longer. Hilda opens the door, and she writes down what is in it, and how old.",
                 "mark": ["fridge"], "set": {"fridge": {"open": True}}, "move": [["hf", "req", 2600, "back"], ["bh", "req", 4400]]},
                {"say": "You sit in your office with the list only. You write: the soup goes, the rice stays.",
                 "mark": ["board"], "set": {"board": {"rows": ["soup: out", "rice: keep", ""]}}, "notes": [["right", "ThrowOut(l1), Keep(l2, 42 hours)", "mint"]]},
                {"say": "Then she does it. She has no rule, and you have no cold hands.", "mark": ["hilda"], "set": {"fridge": {"food": 2}}, "move": [["hf", "req", 500]]},
                {"say": "In the code, you are the pure core, and the time is a parameter. Hilda is the shell: she reads, calls and acts.",
                 "mark": ["hilda"], "notes": [["left", "no clock in the core", "plain"]]},
                {"say": "How do you know that your list is right?", "mark": ["roy"]},
            ],
        },
        {   # chapter 5, part 5: test with values, and the return
            "part": 4,
            "title": "2.50 and 2.5 are the same money, and not equal",
            "chips": ["`BigDecimal(text).setScale(2)`", "equals compares the digits too", "Two prices for one butter"],
            "show": ["board", "hilda", "roy", "fridge", "copy"],
            "set": {"board": {"title": "butter", "rows": ["2.50", "", ""], "name": "Old plan"}, "copy": {"title": "butter", "rows": ["2.5", "", ""], "name": "New plan"}},
            "beats": [
                {"say": "You test it: you compare the plan that you expect with the plan that you got.", "mark": ["board", "copy"]},
                {"say": "But the butter fails. On the old plan it is two fifty, and on the new one two point five.",
                 "mark": ["copy"], "set": {"copy": {"mark": "bad"}}, "notes": [["left", "same price? false", "danger"]]},
                {"say": "In the code, `equals` of `BigDecimal` also compares the number of digits. So give each price two digits when you read it.",
                 "voice": "In the code, equals of big decimal also compares the number of digits. So give each price two digits when you read it.",
                 "mark": ["board", "copy"], "set": {"copy": {"rows": ["2.50", "", ""], "mark": "ok"}}, "notes": [["right", "readPrice: the two are equal", "mint"]]},
                {"say": "It is noon again. Roy has soup on his plate, and soup on his printed menu.",
                 "mark": ["roy", "copy"], "set": {"board": {"title": "menu", "rows": ["soup", "nut pie", ""], "name": "Menu board"}, "copy": {"title": "menu", "rows": ["soup", "", ""], "name": "Roy's copy"}}, "move": [["rh", "req", 900, "back"]]},
                {"say": "In your code, which object holds a list that somebody else can still change?", "mark": ["board"]},
            ],
        },
    ],
}
