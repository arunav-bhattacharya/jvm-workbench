"""The stage of lesson cls-01: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cls-01.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your opera house, on the evening of the first night, with a crown that the king needs.
  The people      Judith, who has the props table, and Basil, who sings the king.
  The stake       the curtain opens tonight, and the king has no crown.
  The search      where does Judith look for a crown, and when is it ready to wear?
  The first fix   she finds it and puts it on the table. It is there, and it is not ready, and then it is too small.
  The turn        the setup of a crown is a list that runs one time, from the top to the bottom. So the list must be short, and in the right order.
  The return      the curtain opens, and the king wears his crown. What does the static code of your classes read, and who else waits for it?

What each object is in code: Judith is the app loader, the house store is the loaders above it, the crown is a class, the place on the table is
linking, the stones are the static initializer, the card is the list of static lines, and the guest opera is a second loader.
Each number in the text below is a number of the lesson text.

Judith is in the middle, between the store of the house and Basil. The crown is at the upper right.
"""

# "req" is a question, "back" is a thing that comes, "write" is a line of the card, "kill" is a thing that fails

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric room behind an opera stage. A woman stands at a props table. A blue cabinet is behind her, a crown lies on a red cushion, and a singer in the robe of a king waits.",
    "legend": [["a question", "req"], ["a thing that comes", "back"], ["a line of the card", "write"], ["a thing that fails", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-190, -186], "phone": [0, -202]},
        "right": {"wide": [190, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "store": {"kind": "Cabinet", "at": [-13, 0], "phone": [-8, 0], "name": "House store", "tag": "over"},
        "judith": {"kind": "ServiceDesk", "at": [0, 0], "phone": [0, 0], "name": "Judith", "opts": {"sign": "props", "shirt": "green", "skin": "light", "hair": "#8d8790", "bun": True, "glasses": True, "face": "left"}},
        "basil": {"kind": "KingActor", "at": [13, 0], "phone": [8, 0], "name": "Basil"},
        "crown": {"kind": "CrownStand", "at": [0, 13], "phone": [0, 8], "name": "Crown", "tag": "over", "opts": {"stones": False}},
        "box": {"kind": "BigBox", "at": [1, -12], "phone": [1, -8], "name": "Judith's own box", "opts": {"label": 0, "goods": False}},
        "card": {"kind": "Form", "at": [0, -13], "phone": [0, -8], "name": "Setup card", "opts": {"rows": [{}, {}, {}]}},
        "helper": {"kind": "Person", "at": [0, -13], "phone": [0, -8], "name": "Robe helper", "opts": {"shirt": "blue", "skin": "deep", "hair": "#2a211b", "face": "right"}},
        "guest": {"kind": "Person", "at": [0, -13], "phone": [0, -8], "name": "Guest opera", "opts": {"shirt": "yellow", "skin": "mid", "hair": "#3b2a20", "face": "right"}},
    },
    "links": {
        "js": ["judith", "store"],
        "jb": ["judith", "basil"],
        "jc": ["crown", "judith"],
        "jx": ["box", "judith"],
        "kc": ["card", "judith", {"variant": "dashed"}],
        "hj": ["helper", "judith"],
        "gj": ["guest", "judith"],
    },
    "steps": [
        {   # chapter 1, part 1: three class loaders, and parent first. The stake
            "part": 0,
            "title": "Judith asks the house store first, and looks in her own box last",
            "chips": ["`getClassLoader()`", "Each loader asks its parent first", "Your jar cannot replace `String`"],
            "show": ["store", "judith", "basil", "box"],
            "beats": [
                {"say": "It is the first night in your opera house. The curtain opens soon, and Basil, the king, has no crown.",
                 "mark": ["basil"], "move": [["jb", "req", 3200, "back"]]},
                {"say": "He asks Judith at the props table. She does not open her own box, she asks the house store first.",
                 "mark": ["judith"], "move": [["js", "req", 1200]]},
                {"say": "Only when the store says no, she opens her box.",
                 "mark": ["store"], "move": [["js", "kill", 500, "back"], ["jx", "back", 2100]],
                 "notes": [["left", "String: from the bootstrap loader", "mint"]]},
                {"say": "A false crown in her box cannot win, when the store has the real one.",
                 "mark": ["box"]},
                {"say": "In the code, Judith is the app loader, and the store is the loaders above it.",
                 "mark": ["judith", "store"],
                 "notes": [["right", "your own class: from the app loader", "sand"]]},
            ],
        },
        {   # chapter 2, part 2: loading, linking and initialization
            "part": 1,
            "title": "The crown lies on the table, and nobody can wear it yet",
            "chips": ["`new Lazy[3]`", "Three steps, each one late", "A wrong class fails at its first use"],
            "show": ["store", "judith", "basil", "crown", "box"],
            "beats": [
                {"say": "She brings the crown. That is the first step, and the code calls it loading.",
                 "mark": ["crown"], "move": [["jc", "back", 700]]},
                {"say": "Then she checks it, and gives it a place on the table, with a label. The code calls that linking.",
                 "mark": ["judith"],
                 "notes": [["left", "new Lazy[3]: loaded, and no more", "sand"]]},
                {"say": "But the stones are still in a small bag. Judith sets them in only when somebody wears the crown for the first time.",
                 "mark": ["crown"]},
                {"say": "That last step is initialization, and only this step runs your own code.",
                 "mark": ["crown"],
                 "notes": [["right", "Lazy.touch(): linked and initialized", "mint"]]},
                {"say": "Basil reaches for the crown. So Judith takes out the setup card.",
                 "mark": ["basil"], "set": {"crown": {"stones": True}}},
            ],
        },
        {   # chapter 3, part 3: the static initializer runs from the top to the bottom
            "part": 2,
            "title": "The card uses the size one line before it gives the size",
            "chips": ["`static final` fields, in order", "A field below is still 0", "Two values of one final field"],
            "callout": ["next", "Rule", "Put each static field above the line that uses it."],
            "show": ["store", "judith", "basil", "crown", "card"],
            "beats": [
                {"say": "The card has three lines, and Judith follows them from the top to the bottom.",
                 "mark": ["card"], "move": [["kc", "write", 1300], ["kc", "write", 2500], ["kc", "write", 3700]]},
                {"say": "The second line says: bend the crown to the size of the king. The third line gives the size.",
                 "mark": ["card"]},
                {"say": "At the second line, the size is still zero. So the crown sits on Basil like a thimble.",
                 "mark": ["basil"], "set": {"basil": {"crown": "small"}, "crown": {"empty": True}},
                 "notes": [["left", "VIOLIN: 0, and the default is 60", "danger"]]},
                {"say": "In the code, the card is the static initializer. No line throws an exception, and the number is wrong.",
                 "mark": ["judith"]},
                {"say": "She moves one line up, and the crown fits. Then she drops the glue.",
                 "mark": ["judith"], "set": {"basil": {"crown": "ok"}},
                 "notes": [["right", "the default above its reader: 60", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: a static initializer that fails breaks the class for good
            "part": 3,
            "title": "The glue comes back, and the crown keeps its red tag",
            "chips": ["A file read in static code", "One failure, broken for good", "Later errors hide the cause"],
            "show": ["store", "judith", "basil", "crown", "card"],
            "set": {"crown": {"broken": True}},
            "beats": [
                {"say": "With no glue, the setup stops in the middle. The crown breaks, and Judith hangs a red tag on it.",
                 "mark": ["crown"], "move": [["jc", "kill", 2600]],
                 "notes": [["left", "first use: ExceptionInInitializerError", "danger"]]},
                {"say": "An hour later, the glue is there. But nobody touches a thing with a red tag.",
                 "mark": ["judith"]},
                {"say": "In the code, the first error has the cause. A later use says only that the class is broken.",
                 "mark": ["crown"],
                 "notes": [["right", "each later use: NoClassDefFoundError", "danger"]]},
                {"say": "So search the log for the first error, not for the most frequent one.",
                 "mark": ["card"]},
                {"say": "And keep the card short: no glue, no file, no setting. Tomorrow a new crown comes, and a helper too.",
                 "mark": ["crown"]},
            ],
        },
        {   # chapter 5, part 5: two static initializers can wait for each other for ever
            "part": 4,
            "title": "Two helpers wait for each other, and both look busy",
            "chips": ["Two classes in a circle", "Each thread waits for the other", "`RUNNABLE`, and no progress"],
            "show": ["store", "judith", "basil", "crown", "helper"],
            "beats": [
                {"say": "The helper sews the robe. He needs the size of the crown, and Judith needs the size of the robe.",
                 "mark": ["helper", "judith"], "move": [["hj", "req", 2600], ["hj", "req", 4100, "back"]]},
                {"say": "Each one holds one thing, and waits for the other. Ask them, and both say: I am at work.",
                 "mark": ["helper", "judith"], "move": [["hj", "kill", 700], ["hj", "kill", 1900, "back"]],
                 "notes": [["left", "both threads: state RUNNABLE", "danger"]]},
                {"say": "In the code, each thread runs one static initializer and waits for the second class.",
                 "mark": ["judith"],
                 "notes": [["right", "deadlock detector: found nothing", "danger"]]},
                {"say": "Only a thread dump shows it: the class initialization monitor.",
                 "mark": ["helper"]},
                {"say": "You break the circle with one fixed number on the wall. Then a guest opera arrives, with a box.",
                 "mark": ["judith"], "set": {"basil": {"crown": "ok"}, "crown": {"empty": True}}},
            ],
        },
        {   # chapter 6, part 6: the same class file with two loaders is two classes. The return
            "part": 5,
            "title": "Two crowns from one drawing are not the same crown",
            "chips": ["A plugin with its own loader", "One name, two loaders, two classes", "It `cannot be cast` to itself"],
            "show": ["store", "judith", "basil", "crown", "guest"],
            "set": {"crown": {"n": 2}},
            "beats": [
                {"say": "The guests bring a crown of their own. It comes from the same drawing, with the same name.",
                 "mark": ["crown"], "move": [["gj", "back", 900]]},
                {"say": "The list of your house refuses it. It is not your crown, because a different person made it.",
                 "mark": ["judith"], "move": [["gj", "kill", 600, "back"]],
                 "notes": [["left", "Counter cannot be cast to class Counter", "danger"]]},
                {"say": "In the code, a class is its name and its loader. Each one has its own static fields.",
                 "mark": ["crown"],
                 "notes": [["right", "hits: plugin-1=2, plugin-2=0, app=0", "sand"]]},
                {"say": "The curtain opens. Basil sings, and the right crown sits on his head.",
                 "mark": ["basil"], "set": {"basil": {"crown": "ok"}, "crown": {"n": 1}}},
                {"say": "In your code, which static line reads a file, or needs a second class?",
                 "mark": ["judith"]},
            ],
        },
    ],
}
