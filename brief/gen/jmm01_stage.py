"""The stage of lesson jmm-01: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/jmm01.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your chocolate factory, on a Friday evening.
  The people      Gina, the best packer, and Hank, who started today. You lead the factory: you are `main`.
  The stake       the store is full, you write "stop" on the board, and Gina still packs. The boxes grow to the ceiling.
  The search      where does Gina read her old word: on the board, on a photocopy, or on her notepad?
  The first fix   a sip of water after each box. She looks at the board again, for no reason, and one day the bottle is gone.
  The turn        a red frame round the board, and one rule book: each person must look at the framed board itself.
  The return      the next Friday, Gina looks at the board and goes home. Which loop in your code reads a plain flag?

What each object is in code: the board is the shared memory, the word on it is the field `stop`, Gina is the worker thread with the code
of the C2 compiler, Hank is the interpreter, the photocopy is a cache, the notepad is a register, the out tray is a store buffer, the
red frame is `volatile`, the sip of water is a call in the loop, and the rule book is the Java Memory Model.
Each number in the text below is a number of the lesson text.

How code is said: `volatile` is "volatile", C2 is "C two", `start()` is "start", `join()` is "join".

The board is in the middle. Gina and Hank are a mirror pair in front of it.
"""

# "write" is a change of the board, "ping" is a look at the board

GINA = {"shirt": "purple", "skin": "mid", "hair": "#2a211b", "bun": True, "face": "right"}
HANK = {"shirt": "blue", "skin": "deep", "hair": "#1f1a17", "face": "left"}
YOU = {"shirt": "green", "skin": "light", "hair": "#5a3a24", "face": "right"}
FRAME = {"top": "#f4a59c", "side": "#e5534b"}   # the red frame

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric floor of a chocolate factory. A board with one word stands in the middle. Two packers stand behind their tables "
           "in front of it, and you stand behind it.",
    "legend": [["a change", "write"], ["a look at the board", "ping"]],
    "view": {"wide": [-350, -214, 700, 428], "phone": [-170, -214, 340, 448]},
    "slots": {
        "left": {"wide": [-196, -192], "phone": [0, -196]},
        "right": {"wide": [196, -192], "phone": [0, -165]},
        "low": {"wide": [0, 190], "phone": [0, 216]},
    },
    "things": {
        "board": {"kind": "WallBoard", "at": [0, 0], "phone": [-2, 2], "name": "Board", "opts": {"rows": ["go"]}},
        "you": {"kind": "Person", "at": [-13, 0], "phone": [-11, 3], "name": "You (main)", "opts": YOU},
        "gina": {"kind": "PackDesk", "at": [0, -13], "phone": [1, -8], "name": "Gina", "opts": dict(GINA, pad="go", boxes=3)},
        "hank": {"kind": "PackDesk", "at": [13, 0], "phone": [8, -1], "name": "Hank", "opts": dict(HANK, boxes=1)},
        "store": {"kind": "Container", "at": [13, 0], "phone": [8, -1], "name": "Full store"},
        "copy": {"kind": "Docs", "at": [13, 0], "phone": [7, -1], "name": "Photocopy: stop"},
        "book": {"kind": "RecipeBook", "at": [-13, 0], "phone": [-11, 3], "name": "Rule book"},
        "second": {"kind": "House", "at": [13, 0], "phone": [7, 0], "name": "Second factory", "opts": {"smoke": True}},
    },
    "links": {
        "yb": ["you", "board"],
        "gb": ["gina", "board"],
        "hb": ["hank", "board"],
        "cb": ["board", "copy", {"variant": "dashed"}],
        "rb": ["book", "board", {"variant": "dashed"}],

    },
    "steps": [
        {   # chapter 1, part 1: a plain flag
            "part": 0,
            "title": "You write stop on the board, and Gina still packs",
            "chips": ["`while (!stop) spins++;`", "The worker reads an old value", "No exception, and no end"],
            "show": ["board", "you", "gina", "store"],
            "set": {"gina": {"pad": ""}},
            "beats": [
                {"say": "It is Friday evening in your chocolate factory. Gina packs box after box, until the board says stop.",
                 "mark": ["gina"], "move": [["gb", "ping", 3400]]},
                {"say": "The store is full, so you write stop. And 3 seconds later, Gina still packs.",
                 "voice": "The store is full, so you write stop. And three seconds later, Gina still packs.",
                 "mark": ["board"], "set": {"board": {"rows": ["!stop"]}, "gina": {"boxes": 6}}, "move": [["yb", "write", 900]],
                 "notes": [["low", "worker still running 3 s later? true", "danger"]]},
                {"say": "No alarm rings, and the boxes grow to the ceiling. In the code, the board is the shared memory, and Gina is a worker thread.",
                 "mark": ["gina"], "set": {"gina": {"boxes": 9}}},
                {"say": "So you paint a red frame: at this board, look before each box. That is `volatile`, and now she stops.",
                 "voice": "So you paint a red frame: at this board, look before each box. That is volatile, and now she stops.",
                 "mark": ["board"], "set": {"board": {"mat": FRAME}, "gina": {"boxes": 3, "pad": ""}}, "move": [["gb", "ping", 3000]],
                 "notes": [["low", "volatile: stopped in 3 runs of 3", "mint"]]},
                {"say": "But why did your best packer not look before?", "mark": ["gina"]},
            ],
        },
        {   # chapter 2, part 2: the compiler reads the flag one time
            "part": 1,
            "title": "The beginner stops, and the expert does not",
            "chips": ["`java -Xint`", "C2 reads the flag one time", "Fast code uses an old value"],
            "show": ["board", "you", "gina", "hank"],
            "set": {"gina": {"pad": ""}},
            "beats": [
                {"say": "To learn that, you remove the frame. Then Hank, who started today, does the same job.",
                 "mark": ["hank"]},
                {"say": "He reads his job card line by line: look, pack, look again. You write stop, and he stops.",
                 "mark": ["hank"], "set": {"board": {"rows": ["!stop"]}, "hank": {"boxes": 2}}, "move": [["hb", "ping", 1200], ["hb", "ping", 3400], ["hb", "ping", 5400]],
                 "notes": [["right", "the interpreter: stopped, 3 of 3", "mint"]]},
                {"say": "Gina is an expert. Nothing in her own work changes the board, so she looks one time.",
                 "mark": ["gina"], "set": {"gina": {"boxes": 9}},
                 "notes": [["left", "the C2 compiler: never stopped", "danger"]]},
                {"say": "In the code, Hank is the interpreter, and Gina is the C2 compiler. If she is alone, her way is correct.",
                 "voice": "In the code, Hank is the interpreter, and Gina is the C two compiler. If she is alone, her way is correct.",
                 "mark": ["gina", "hank"]},
                {"say": "But she is not alone. So where does she read that old word?", "mark": ["gina"]},
            ],
        },
        {   # chapter 3, part 3: cache, store buffer, register
            "part": 2,
            "title": "The photocopy says stop, and the notepad says go",
            "chips": ["`stop`, in a register", "The caches agree, the register is old", "You blame the cache"],
            "show": ["board", "you", "gina", "copy"],
            "set": {"board": {"rows": ["!stop"]}, "gina": {"boxes": 9, "pad": ""}},
            "beats": [
                {"say": "First, you blame her photocopy of the board. Each packer has one, and perhaps hers is old.",
                 "mark": ["copy"]},
                {"say": "It is not. When the board changes, the office replaces each copy, in 29,375 nanoseconds at most.",
                 "voice": "It is not. When the board changes, the office replaces each copy, in less than a millisecond.",
                 "mark": ["copy"], "move": [["cb", "write", 2200]],
                 "notes": [["right", "the write arrives: 709 to 29,375 ns", "mint"]]},
                {"say": "Then you see the notepad at her hand. She wrote the word go on it one time, and she reads only that.",
                 "mark": ["gina"], "set": {"gina": {"pad": "go"}},
                 "notes": [["low", "the register: stop = false", "danger"]]},
                {"say": "In the code, a photocopy is a cache, and the notepad is a register. No rule updates a notepad.",
                 "mark": ["gina"]},
                {"say": "But another thing on each table worries you: the out tray.",
                 "mark": ["gina"], "set": {"gina": {"boxes": 0, "tray": True}}},
            ],
        },
        {   # chapter 4, part 4: the store buffer test
            "part": 3,
            "title": "Both go to lunch, because each note is still in a tray",
            "chips": ["`x = 1; r1 = y;`", "Each thread reads 0", "A result that no order allows"],
            "show": ["board", "you", "gina", "hank"],
            "set": {"board": {"rows": ["", ""]}, "gina": {"pad": "", "boxes": 0, "tray": True}, "hank": {"boxes": 0, "tray": True}},
            "beats": [
                {"say": "One person must stay here at lunch. So each one writes a note for the board, and then looks for the other note.",
                 "mark": ["board"]},
                {"say": "The second person who looks must see the first note. So an empty factory is not possible, in any order.",
                 "mark": ["gina", "hank"], "move": [["gb", "ping", 1500], ["hb", "ping", 2600]]},
                {"say": "Then one day, the factory is empty. Each note was still in a tray when the other person looked.",
                 "mark": ["gina", "hank"], "set": {"gina": {"person": False}, "hank": {"person": False}},
                 "notes": [["low", "both read 0: 108,576 of 524,288 trials", "danger"]]},
                {"say": "In the code, the tray is a store buffer. With `volatile` fields, this never occurred.",
                 "voice": "In the code, the tray is a store buffer. With volatile fields, this never occurred.",
                 "mark": ["board"], "set": {"board": {"rows": ["!Gina", ""], "mat": FRAME}, "gina": {"person": False, "tray": False}, "hank": {"person": True}}, "move": [["gb", "write", 600]],
                 "notes": [["low", "volatile: 0 of 524,288 trials", "mint"]]},
                {"say": "So you want more red paint. But Hank knows a cheaper way.", "mark": ["hank"]},
            ],
        },
        {   # chapter 5, part 5: a call hides the bug. The fix that fails
            "part": 4,
            "title": "A sip of water hides the bug, until the bottle is gone",
            "chips": ["`Thread.yield();`", "C2 reads the flag again", "The loop stops only by luck"],
            "callout": ["warn", "Rule", "A loop that stops by luck is still wrong. Find its link."],
            "show": ["board", "gina", "hank", "you"],
            "set": {"gina": {"boxes": 3}, "hank": {"boxes": 3}},
            "beats": [
                {"say": "Hank says that Gina only needs water: one sip after each box. You try it, and you write stop.",
                 "mark": ["gina"], "set": {"gina": {"water": True}}, "move": [["yb", "write", 4600]]},
                {"say": "After the sip, she looks at the board, and she stops. So you buy no paint.",
                 "mark": ["gina"], "set": {"board": {"rows": ["!stop"]}, "gina": {"pad": ""}}, "move": [["gb", "ping", 900]],
                 "notes": [["low", "yield(): stopped after 8 million passes", "mint"]]},
                {"say": "In the code, the water is a call in the loop, such as a log line. But no rule says that she must look.",
                 "mark": ["gina"]},
                {"say": "It works for two years. Then somebody takes the bottle away, and the boxes grow to the ceiling again.",
                 "mark": ["gina"], "set": {"gina": {"water": False, "pad": "go", "boxes": 9}},
                 "notes": [["low", "no call: never stopped", "danger"]]},
                {"say": "So you need a rule, and not luck.", "mark": ["board"]},
            ],
        },
        {   # chapter 6, part 6: three layers and one contract, and the return
            "part": 5,
            "title": "Each factory has its habits, and one book has the rules",
            "chips": ["The Java Memory Model", "It names the links of two threads", "A test on one computer"],
            "show": ["board", "gina", "second"],
            "set": {"gina": {"boxes": 3}},
            "beats": [
                {"say": "Then you open a second factory, and its people have other habits. Your luck ends at its door.",
                 "mark": ["second"],
                 "notes": [["right", "new y, old x: 0 on x86, 0.68% on ARM", "danger"]]},
                {"say": "You cannot learn the habits of each person. So you write one rule book for all.",
                 "mark": ["book"], "add": ["book"], "move": [["rb", "write", 3800]]},
                {"say": "In the code, that is the Java Memory Model. It names each link between two threads: a `volatile` field, a lock, start and join.",
                 "voice": "In the code, that is the Java Memory Model. It names each link between two threads: a volatile field, a lock, start and join.",
                 "mark": ["book"], "set": {"board": {"mat": FRAME}, "gina": {"pad": ""}}},
                {"say": "It is Friday again, and you write stop in the red frame. Gina looks, and she goes home.",
                 "mark": ["board"], "set": {"board": {"rows": ["!stop"]}, "gina": {"person": False}}, "move": [["gb", "ping", 3600]],
                 "notes": [["low", "a volatile write, then a volatile read", "mint"]]},
                {"say": "In your code, which loop reads a plain flag, and what is its link?", "mark": ["board"]},
            ],
        },
    ],
}
