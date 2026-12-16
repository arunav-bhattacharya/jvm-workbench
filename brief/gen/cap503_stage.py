"""The stage of lesson cap5-03, one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cap5-03.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your treasure hunt in a forest, with two teams at the start.
  The people      Adele, whose team has a plan, and Cyril, whose team has only notes.
  The stake       the first team at the chest gets the treasure, and the start is at seven.
  The search      what does a plan save, and what can wait until somebody asks for it?
  The first fix   wake up everybody at the start, also the guide with the radio. Each start waits for him, also when nobody needs him.
  The turn        ask for each thing in the correct form: now, later, or a new one each time.
  The return      both teams find the chest, and Adele's team is there first. What does your program build at the start that nobody asks for?

What each object is in code: Adele's plan is the generated component, Cyril's notes are reflection, the guide is the slow object `GpsUnit`, a
torch is an object for each request, and the box with the cards is the folder of KSP.
Each number in the text below is a number of the lesson text.

How code is said: KSP is "K S P", `Lazy` is "lazy", `null` is not used.

The start is in the middle, Adele's team is at the upper left, and Cyril's team is at the lower right. The plan is at the upper right, and the guide or the chest is at the lower left.
"""

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric forest with the start of a treasure hunt. Two teams stand on two sides of a wide door. A card with a plan stands behind it, and a tent with a light stands in front.",
    "legend": [["a team or a question", "req"], ["an answer", "back"], ["a wait", "slow"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186], "phone": [0, -202]}, "right": {"wide": [196, -186], "phone": [0, -171]}, "low": {"wide": [0, 196], "phone": [0, 206]}},
    "things": {
        "ade": {"kind": "Crowd", "at": [-13, 0], "phone": [-9, 1], "name": "Adele's team", "opts": {"people": 3}},
        "gate": {"kind": "CountGate", "at": [0, 0], "phone": [0, 0], "name": "Start", "opts": {"count": "7", "open": False}},
        "cyr": {"kind": "Crowd", "at": [13, 0], "phone": [9, -1], "name": "Cyril's team", "opts": {"people": 3, "from": 3}},
        "plan": {"kind": "NoteCard", "at": [0, 13], "phone": [-1, 9], "name": "Adele's plan", "tag": "over", "opts": {"title": "plan", "rows": ["1 map", "2 bridge", "3 oak"]}},
        "guide": {"kind": "Tent", "at": [0, -13], "phone": [1, -9], "name": "Guide's tent"},
        "box": {"kind": "LetterTray", "at": [0, -13], "phone": [1, -9], "name": "Box of cards", "opts": {"letters": 3}},
        "chest": {"kind": "BigBox", "at": [0, -13], "phone": [1, -9], "name": "Chest", "opts": {"label": 0}},
    },
    "links": {
        "ag": ["ade", "gate"],
        "cg": ["cyr", "gate"],
        "pg": ["plan", "gate", {"variant": "dashed"}],
        "gg": ["gate", "guide"],
        "bg": ["box", "gate", {"variant": "dashed"}],
        "gc": ["gate", "chest"],
    },
    "steps": [
        {   # chapter 1, part 1
            "part": 0,
            "title": "Adele's team starts at once, and Cyril's team reads its notes",
            "chips": ["`StartupRace`, seven starts each", "Count the classes, not only the time", "One start in a week"],
            "show": ["ade", "gate", "cyr", "plan", "guide"],
            "beats": [
                {"say": "Two teams stand at the start of your treasure hunt. Adele wrote a plan last evening, and Cyril has a pile of notes.",
                 "mark": ["gate"], "move": [["ag", "req", 3000], ["cg", "req", 5000]]},
                {"say": "At seven, the door opens. Adele's team reads three lines and runs.",
                 "mark": ["ade"], "set": {"gate": {"open": True, "count": "go"}}, "move": [["ag", "req", 1900]], "notes": [["left", "generated: 838 classes", "mint"]]},
                {"say": "Cyril reads note after note, and finds out who needs whom. He starts too, but later, and he does it again each time.",
                 "mark": ["cyr"], "move": [["cg", "slow", 1700]], "notes": [["right", "reflection: 1031 classes", "danger"]]},
                {"say": "In the code, the plan is a generated component. After the start, the two are equally fast.",
                 "mark": ["plan"]},
                {"say": "But one thing also makes Adele slow.",
                 "mark": ["ade"]},
            ],
        },
        {   # chapter 2, part 2
            "part": 1,
            "title": "Nobody wakes the guide before somebody asks for the way",
            "chips": ["`Lazy<GpsUnit>`", "Build it on the first use", "A cost that moves to a customer"],
            "show": ["ade", "gate", "cyr", "plan", "guide"],
            "beats": [
                {"say": "A guide with a radio sleeps in his tent. He gets up slowly, and the old plan waits for him at each start.",
                 "mark": ["guide"], "move": [["gg", "slow", 2600]], "notes": [["left", "GpsUnit: ready after 314 ms", "danger"]]},
                {"say": "On most days, nobody asks him. So the new plan has only a bell at his tent.",
                 "mark": ["guide"], "notes": [["right", "Lazy: ready after 11 ms", "mint"]]},
                {"say": "The first team that rings must wait. The second team gets its answer at once, because he is awake.",
                 "mark": ["cyr"], "move": [["gg", "req", 900], ["gg", "back", 4300, "back"]]},
                {"say": "In the code, that is `Lazy`. It does not remove the cost, but moves it, and a mistake also comes later.",
                 "voice": "In the code, that is lazy. It does not remove the cost, but moves it, and a mistake also comes later.",
                 "mark": ["plan"]},
                {"say": "Adele says that her plan has no tricks in it. Is that true?",
                 "mark": ["ade"]},
            ],
        },
        {   # chapter 3, part 3
            "part": 2,
            "title": "You look into each card, and you change one",
            "chips": ["`Dirty / All: 29.41%`", "A claim, and a file to read", "A check that cannot fail"],
            "show": ["ade", "gate", "cyr", "plan", "box"],
            "beats": [
                {"say": "You open each card, and you look for six words that a plan must not have.",
                 "mark": ["box"], "move": [["bg", "req", 3200]]},
                {"say": "In her cards is not one of them. In Cyril's notes you find three, so your check can also say no.",
                 "mark": ["cyr"], "notes": [["left", "8 files: no reflection", "mint"]]},
                {"say": "Then a tree falls on the path, and you change one card. Only the cards that look at it are new.",
                 "mark": ["box"], "set": {"box": {"letters": 1}}, "notes": [["right", "17 source files: 5 are dirty", "plain"]]},
                {"say": "The plan itself is always new. In the code, that is the price of this design, and KSP writes it after each edit.",
                 "voice": "The plan itself is always new. In the code, that is the price of this design, and K S P writes it after each edit.",
                 "mark": ["plan"]},
                {"say": "Next, the children ask for torches.",
                 "mark": ["ade"]},
            ],
        },
        {   # chapter 4, part 4
            "part": 3,
            "title": "A child can ask for a thing now, later, or a new one each time",
            "chips": ["`val newTape: () -> TapeRoll`", "A type, and a form", "A new one that is the old one"],
            "callout": ["next", "Rule", "The type says what, and the form says when."],
            "show": ["ade", "gate", "cyr", "plan", "guide"],
            "beats": [
                {"say": "Three children say: a torch. But each of them means something different.",
                 "mark": ["ade"], "move": [["ag", "req", 1500]]},
                {"say": "One wants it now, and one wants it later, when it is dark. One wants a new torch at each cave.",
                 "mark": ["ade"], "move": [["ag", "back", 600, "back"], ["ag", "back", 2500, "back"], ["ag", "back", 4300, "back"]]},
                {"say": "What they want is the type, and when they want it is the form. To see if a torch is there, the type is sufficient.",
                 "mark": ["plan"], "notes": [["left", "T, Lazy<T>, () -> T", "plain"]]},
                {"say": "In the code, the last form is a provider. But if the box says one for all, each call gives the same torch.",
                 "mark": ["guide"], "notes": [["right", "a singleton: 3 rooms, roll #1", "sand"]]},
                {"say": "Then the tree is gone, and you take your change back.",
                 "mark": ["gate"]},
            ],
        },
        {   # chapter 5, part 5
            "part": 4,
            "title": "You undo a change, and the helper forgets all he knew",
            "chips": ["`Task :kspKotlin FROM-CACHE`", "The output comes back, not the notes", "A slow build with no reason"],
            "show": ["ade", "gate", "cyr", "plan", "box"],
            "beats": [
                {"say": "A helper gives you the old cards from the shelf. They are correct, and nobody writes anything.",
                 "mark": ["box"], "set": {"box": {"letters": 3}}, "move": [["bg", "back", 2300]]},
                {"say": "But his small book, with who looks at which card, was not on the shelf. So it is gone.",
                 "mark": ["box"], "notes": [["left", "FROM-CACHE: no notes of KSP", "sand"]]},
                {"say": "At the next change, he must write all the cards again. You think that your change is the reason, and it is not.",
                 "mark": ["plan"], "notes": [["right", "Dirty / All: 100.00%", "danger"]]},
                {"say": "In the code, that is the build cache. The result is correct, and it costs you one full run.",
                 "mark": ["gate"]},
                {"say": "And do other people play this game too?",
                 "mark": ["cyr"]},
            ],
        },
        {   # chapter 6, part 6
            "part": 5,
            "title": "Other clubs have good plans too, and you can read them now",
            "chips": ["Dagger, Hilt and two others", "The same job, with more tools", "A tool that you cannot explain"],
            "show": ["ade", "gate", "cyr", "plan", "chest"],
            "set": {"gate": {"open": True, "count": "go"}},
            "beats": [
                {"say": "They do, and they have bigger boxes than yours. For a real hunt, take one of them.",
                 "mark": ["gate"]},
                {"say": "You know now what to ask. When do they check the plan, and does the error name your line?",
                 "mark": ["plan"], "notes": [["left", "5 questions for each tool", "plain"]]},
                {"say": "In the code, Dagger is the nearest one. It has a component and a provider too.",
                 "mark": ["plan"]},
                {"say": "Adele's team is at the chest first. Cyril comes a little later, and all of them eat the chocolate.",
                 "mark": ["chest"], "move": [["ag", "req", 500], ["gc", "req", 1700], ["cg", "req", 2600]]},
                {"say": "In your program, what starts each time, and nobody asks for it?",
                 "mark": ["cyr"]},
            ],
        },
    ],
}
