"""The stage of lesson perf-01: one story in seven chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/perf-01.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your pizzeria, in the first week of a new cook.
  The people      Connie, the new cook, and Cliff, who drives the pizzas out on a red scooter.
  The stake       Cliff waits, the guests wait longer, and a pizza that comes late costs nothing.
  The search      why is the same pizza so slow in the morning, and so quick at night?
  The first fix   you tell Connie to be quick. She is as slow as before, because she must read the card.
  The turn        Connie counts. After enough equal orders she writes a note, and later she knows the pizza by heart.
  The return      a second shop opens, with a cook who starts at zero. Who are the first users after your next release?

What each object is in code: Connie is the JVM, the card is the interpreter, a yellow note is code of C1, a pizza by heart is code of C2,
the marks are the counters of a method, and the wall with the notes is the code cache.
Each number in the text below is a number of the lesson text.

Connie is in the middle, between the oven and Cliff. The wall with the notes is at the upper right, and the thing of the chapter is in front.
"""

# "req" is an order, "back" is a pizza, "write" is a note for the wall, "kill" is an old note

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric pizzeria. A cook with a white hat stands behind a green counter. A round stone oven, a wall with yellow notes, and a man on a red scooter are around her.",
    "legend": [["an order", "req"], ["a pizza", "back"], ["a new note", "write"], ["an old note", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-190, -186], "phone": [0, -202]},
        "right": {"wide": [190, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "oven": {"kind": "PizzaOven", "at": [-13, 0], "phone": [-8, 0], "name": "Oven", "tag": "over"},
        "connie": {"kind": "PizzaCook", "at": [0, 0], "phone": [0, 0], "name": "Connie", "opts": {"mode": "card"}},
        "cliff": {"kind": "PizzaScooter", "at": [13, 0], "phone": [8, 0], "name": "Cliff", "opts": {"boxes": 0, "sad": True, "skin": "light"}},
        "wall": {"kind": "NoteWall", "at": [0, 13], "phone": [0, 8], "name": "Notes", "tag": "over", "opts": {"notes": 0}},
        "card": {"kind": "StepCard", "at": [0, -13], "phone": [0, -8], "name": "Recipe card"},
        "marks": {"kind": "Tally", "at": [0, -13], "phone": [0, -8], "name": "Orders", "opts": {"marks": 5}},
        "log": {"kind": "LogBook", "at": [0, -13], "phone": [0, -8], "name": "Your log", "opts": {"label": "log"}},
        "order": {"kind": "Form", "at": [0, -13], "phone": [0, -8], "name": "One long order", "opts": {"rows": [{}, {}, {}, {}, {}]}},
        "guest": {"kind": "Person", "at": [0, -13], "phone": [0, -8], "name": "New guest", "opts": {"shirt": "purple", "skin": "deep", "hair": "#2a211b", "face": "right"}},
        "bin": {"kind": "Bin", "at": [0, -13], "phone": [0, -8], "name": "Waste bin"},
        "parcel": {"kind": "Parcel", "at": [1, -12], "phone": [1, -8], "name": "New cook"},
    },
    "links": {
        "co": ["connie", "oven"],
        "cc": ["connie", "cliff"],
        "cw": ["connie", "wall"],
        "kc": ["card", "connie"],
        "mc": ["marks", "connie"],
        "lc": ["log", "connie", {"variant": "dashed"}],
        "oc": ["order", "connie"],
        "gc": ["guest", "connie"],
        "bc": ["bin", "connie", {"variant": "dashed"}],
        "pc": ["parcel", "connie"],
    },
    "steps": [
        {   # chapter 1, part 1: every method starts in the interpreter and climbs to C2. The stake
            "part": 0,
            "title": "Connie reads each line of the card, and Cliff waits outside",
            "chips": ["`readingSeconds(long words)`", "First slow, later fast", "The program changes, not your code"],
            "show": ["oven", "connie", "cliff", "wall", "card"],
            "beats": [
                {"say": "It is the first morning of your new cook. Connie reads the recipe card, one line at a time, for each pizza.",
                 "mark": ["connie"], "move": [["kc", "req", 1800]]},
                {"say": "Cliff sits on his scooter and waits. A late pizza costs the guest nothing, and you a lot.",
                 "mark": ["cliff"]},
                {"say": "You say: be quick. It does not help, because she must read.",
                 "mark": ["card"],
                 "notes": [["left", "batch 1: 503 us", "danger"]]},
                {"say": "At night, the same pizza is ready before Cliff has his helmet on. Nobody changed the recipe.",
                 "mark": ["cliff"], "set": {"connie": {"mode": "heart", "pizzas": 3}, "cliff": {"boxes": 2, "sad": False}}, "move": [["cc", "back", 1300]],
                 "notes": [["right", "batch 100: 17 us", "mint"]]},
                {"say": "In the code, she is the JVM, and the card is the interpreter. So what did she do in between?",
                 "mark": ["connie"]},
            ],
        },
        {   # chapter 2, part 2: how many calls a compiler waits for
            "part": 1,
            "title": "She marks each order, and after many marks she writes a note",
            "chips": ["One `if` in a method", "The JVM counts the calls", "First C1, and then C2"],
            "show": ["oven", "connie", "cliff", "wall", "marks"],
            "beats": [
                {"say": "She made a mark for each order. One pizza in a week gets no note.",
                 "mark": ["marks"], "move": [["mc", "req", 1200]]},
                {"say": "After many marks, she writes a short note, and puts it on the wall.",
                 "mark": ["wall"], "set": {"connie": {"mode": "note"}, "wall": {"notes": 1}}, "move": [["cw", "write", 900]],
                 "notes": [["left", "C1: call 256", "sand"]]},
                {"say": "She still counts, and she writes down what the guests change. After many more orders, she knows the pizza by heart.",
                 "mark": ["connie"], "set": {"connie": {"mode": "heart", "pizzas": 2}, "marks": {"marks": 10}},
                 "notes": [["right", "C2: call 5,376", "mint"]]},
                {"say": "In the code, the note is C1, with a profile. By heart is C2, and it uses the profile.",
                 "voice": "In the code, the note is C one, with a profile. By heart is C two, and it uses the profile.",
                 "mark": ["wall"]},
                {"say": "You want to know where she is tonight. So you read the log.",
                 "mark": ["marks"]},
            ],
        },
        {   # chapter 3, part 3: read one line of PrintCompilation
            "part": 2,
            "title": "One line in your log tells which way she cooks",
            "chips": ["`Hot::readingMillis`", "One line for each compile", "A small number shows the tier"],
            "show": ["oven", "connie", "cliff", "wall", "log"],
            "set": {"connie": {"mode": "note"}, "wall": {"notes": 3}},
            "beats": [
                {"say": "The log has one line for each note. It has the time, a number, and the name of the pizza.",
                 "mark": ["log"], "move": [["lc", "write", 1500, "back"]]},
                {"say": "One digit in it is important. A three is a note on the wall, and a four is by heart.",
                 "mark": ["log"],
                 "notes": [["left", "61 26 4 ...Hot::readingMillis (42 bytes)", "plain"]]},
                {"say": "In the code, you get this with one flag. The digit is the tier.",
                 "mark": ["connie"]},
                {"say": "Another night has other times. So do not compare two logs line by line.",
                 "mark": ["log"]},
                {"say": "One sign is strange: a percent. It comes from the night with the school.",
                 "mark": ["wall"]},
            ],
        },
        {   # chapter 4, part 4: OSR: new code in the middle of a loop
            "part": 3,
            "title": "In the middle of fifty pizzas, she puts the card down",
            "chips": ["`for (...)` with 50 million laps", "One call, and a very long loop", "The call changes over"],
            "show": ["oven", "connie", "cliff", "wall", "order"],
            "set": {"connie": {"mode": "card"}, "wall": {"notes": 3}},
            "beats": [
                {"say": "The school ordered fifty pizzas, in one order. It is only one mark, so there is no note yet.",
                 "mark": ["order"], "move": [["oc", "req", 1000]]},
                {"say": "Must she read the card all night? Connie counts the pizzas too, and not only the orders.",
                 "mark": ["connie"]},
                {"say": "Between two pizzas, she puts the card down, and goes on from the note.",
                 "mark": ["connie"], "set": {"connie": {"mode": "note", "pizzas": 3}},
                 "notes": [["left", "tier 3 at lap 60,416", "sand"], ["right", "tier 4 at lap 101,376", "mint"]]},
                {"say": "In the code, this is OSR. New machine code has a door at the top of the loop, and your call goes in there.",
                 "voice": "In the code, this is O S R. New machine code has a door at the top of the loop, and your call goes in there.",
                 "mark": ["order"]},
                {"say": "She is quick now. Then one guest asks a question.",
                 "mark": ["wall"]},
            ],
        },
        {   # chapter 5, part 5: why the JVM stops the use of compiled code
            "part": 4,
            "title": "A guest asks for a thing that she left out: back to the card",
            "chips": ["`b.millis()` with a new type", "C2 leaves out what never occurred", "Back to the interpreter"],
            "show": ["oven", "connie", "cliff", "wall", "guest"],
            "set": {"connie": {"mode": "heart", "pizzas": 2}, "wall": {"notes": 3}},
            "beats": [
                {"say": "For weeks, each guest wanted cheese. So Connie does not ask any more, she only throws the cheese on.",
                 "mark": ["connie"]},
                {"say": "Now a guest says: no cheese, please. She stops, and takes the card again.",
                 "mark": ["guest"], "set": {"connie": {"mode": "card", "pizzas": 1}}, "move": [["gc", "req", 500]]},
                {"say": "He gets the right pizza. It only took longer, and the old note goes away.",
                 "mark": ["wall"], "set": {"wall": {"notes": 3, "old": 1}}, "move": [["cw", "kill", 1500, "back"]],
                 "notes": [["left", "made not entrant: uncommon trap", "sand"]]},
                {"say": "In the code, that is a deoptimization. You lose milliseconds, and no result.",
                 "mark": ["connie"],
                 "notes": [["right", "at 74 ms: headings and quotes came", "plain"]]},
                {"say": "Soon she has a new note, with the question in it. But the wall gets full.",
                 "mark": ["wall"], "set": {"wall": {"notes": 12, "old": 1}}},
            ],
        },
        {   # chapter 6, part 6: the code cache
            "part": 5,
            "title": "The wall has a limit, and old notes make room",
            "chips": ["`jcmd <pid> Compiler.codecache`", "Machine code has its own memory", "Look at `used` first"],
            "show": ["oven", "connie", "cliff", "wall", "bin"],
            "set": {"connie": {"mode": "heart", "pizzas": 2}, "wall": {"notes": 12, "old": 4}},
            "beats": [
                {"say": "You plan to buy a larger wall. Wait, and count first.",
                 "mark": ["wall"]},
                {"say": "Connie takes down the notes for pizzas that nobody orders now. The others stay.",
                 "mark": ["bin"], "set": {"wall": {"notes": 8}}, "move": [["bc", "kill", 1200, "back"]]},
                {"say": "In the code, the wall is the code cache. It is memory outside the heap, and cold code makes room for new code.",
                 "mark": ["wall"],
                 "notes": [["left", "javac: 5 MB of 240 used", "plain"]]},
                {"say": "So ask your program how much it uses. If the wall is half empty, a larger one does not help.",
                 "mark": ["wall"],
                 "notes": [["right", "with 3 MB: about 850 methods stay", "sand"]]},
                {"say": "And on Saturday you open a second shop, with an empty wall.",
                 "mark": ["connie"]},
            ],
        },
        {   # chapter 7, part 7: why every new JVM starts cold. The return
            "part": 6,
            "title": "The second shop starts at zero, so Connie sends her notes ahead",
            "chips": ["Each new version, each restart", "Practice before the first user", "An AOT cache keeps the notes"],
            "callout": ["next", "Rule", "A new JVM is cold. Warm it up before your users come."],
            "show": ["oven", "connie", "cliff", "wall", "parcel"],
            "set": {"connie": {"mode": "card", "pizzas": 1}, "wall": {"notes": 0}},
            "beats": [
                {"say": "The new cook takes the card, and reads the first line. It is the first morning again.",
                 "mark": ["connie"]},
                {"say": "So let him make practice pizzas before the door opens, the same kinds that your guests order.",
                 "mark": ["connie"], "set": {"connie": {"mode": "note", "pizzas": 3}}},
                {"say": "And Connie sends a copy of her notes. He does not have to count first.",
                 "mark": ["parcel"], "set": {"wall": {"notes": 6}}, "move": [["pc", "write", 700]],
                 "notes": [["left", "batch 2, no file: 404 to 411 us", "sand"], ["right", "with an AOT cache: 68 to 83 us", "mint"]]},
                {"say": "In the code, an AOT cache keeps the profiles of an earlier run. It does not keep the machine code.",
                 "voice": "In the code, an A O T cache keeps the profiles of an earlier run. It does not keep the machine code.",
                 "mark": ["wall"]},
                {"say": "Cliff leaves on time with the first order. Who are the first users after your next release?",
                 "mark": ["cliff"], "set": {"cliff": {"boxes": 3, "sad": False}}, "move": [["cc", "back", 600]]},
            ],
        },
    ],
}
