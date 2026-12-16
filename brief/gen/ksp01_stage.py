"""The stage of lesson ksp-01: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/ksp-01.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your magic shop, where each trick is in a closed box with a card on it.
  The people      Carol, who writes the cards, and Wes, a magician.
  The stake       Wes has a show tonight, and the card does not say what he must bring.
  The search      somebody put a lamp into the box after Carol wrote the card.
  The first fix   Carol opens the box each time somebody asks. It is true, and it is slow.
  The turn        a machine looks into each box one time, before the shop opens, and prints the card.
  The return      the show, and the lamp goes on. Which list of names do you write by hand in your code?

What each object is in code: the box is a class, its parts are the properties, the card is the function that lists them, Carol with the open box is
reflection, the machine is an annotation processor, and the time before the shop opens is the build.
Each number in the text below is a number of the lesson text.

How code is said: KSP is "K S P".

Carol is in the middle, the box at the upper left, Wes at the lower left, the card at the lower right, the machine at the upper right.
"""

# "req" is a card, "ping" is a look into the box, "kill" is a card that is wrong, "mine" is a card from the machine

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric magic shop. A purple box with stars is at the left side, and a woman writes cards at a table in the middle. "
           "A magician waits in front, and a large card stands at the right.",
    "legend": [["a card", "req"], ["a look into the box", "ping"], ["a wrong card", "kill"], ["a printed card", "mine"]],
    "view": {"wide": [-350, -206, 700, 444], "phone": [-170, -220, 340, 470]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
    },
    "things": {
        "box": {"kind": "TrickBox", "at": [-13, 0], "phone": [-8, 0], "name": "The box"},
        "carol": {"kind": "WorkTable", "at": [0, 0], "phone": [0, 0], "name": "Carol", "opts": {"shirt": "purple", "skin": "light", "hair": "#a5632f", "glasses": True, "item": "papers"}},
        "wes": {"kind": "Person", "at": [0, -13], "phone": [0, -9], "name": "Wes", "opts": {"shirt": "blue", "skin": "deep", "hair": "#2a211b", "face": "right"}},
        "card": {"kind": "NoteCard", "at": [13, 0], "phone": [8, 0], "name": "The card", "opts": {"title": "lamp", "rows": ["name", "bulbs", "shade"]}},
        "machine": {"kind": "LabelMachine", "at": [0, 13], "phone": [0, 8], "name": "Machine", "opts": {"label": "card"}},
    },
    "links": {
        "bc": ["carol", "box"],
        "wc": ["wes", "carol"],
        "cc": ["carol", "card"],
        "mc": ["machine", "carol"],
    },
    "steps": [
        {   # chapter 1, part 1: a stale card
            "part": 0,
            "title": "The card says three parts, and the box has four",
            "chips": ["`fun Lamp.inventoryCard()`", "A list of names by hand", "A new property is missing"],
            "show": ["box", "carol", "wes", "card"],
            "beats": [
                {"say": "Wes has a show tonight. In your magic shop, each trick is in a closed box with a card.",
                 "mark": ["wes"]},
                {"say": "Carol writes the cards by hand. After that, somebody put one more part into the box, a lamp of 40 watts.",
                 "voice": "Carol writes the cards by hand. After that, somebody put one more part into the box, a lamp of forty watts.",
                 "mark": ["box"], "set": {"box": {"open": True}}},
                {"say": "Nobody told her. So Wes reads the card, and he brings no cable.", "mark": ["card"], "set": {"card": {"mark": "bad"}}, "move": [["wc", "kill", 700, "back"]],
                 "notes": [["left", "the lamp: watts=40, the card: nothing", "danger"]]},
                {"say": "In the code, the card is a function with a list of properties. The compiler finds a name that goes away, and not one that is missing.",
                 "mark": ["card"], "notes": [["right", "bulbs is gone: Unresolved reference", "plain"]]},
                {"say": "Who can give an answer that is always true?", "mark": ["carol"]},
            ],
        },
        {   # chapter 2, part 2: reflection
            "part": 1,
            "title": "Carol throws the cards away, and opens the box each time",
            "chips": ["`type.declaredFields`", "It reads the fields at run time", "Slow, and a late error"],
            "show": ["box", "carol", "wes", "card"],
            "set": {"card": {"title": "cards", "rows": [], "blank": True, "name": "No card"}},
            "beats": [
                {"say": "Carol does not trust cards now. When somebody asks, she opens the box and looks.",
                 "mark": ["carol"], "set": {"box": {"open": True}}, "move": [["wc", "ping", 400], ["bc", "ping", 2600]]},
                {"say": "Each answer is true. But before a show, many people ask, and she opens the same box again and again.",
                 "mark": ["box"], "move": [["bc", "ping", 1600], ["bc", "ping", 3200], ["bc", "ping", 4800]]},
                {"say": "In the code, this is reflection: the program looks at its own classes while it runs.",
                 "mark": ["carol"], "notes": [["right", "by hand 17 ns, reflection 221 ns", "danger"]]},
                {"say": "And a box with no note on it makes trouble only when somebody opens it. Tonight, that is on the stage.",
                 "mark": ["wes"], "notes": [["left", "Wardrobe has no @Inventory note", "danger"]]},
                {"say": "Can somebody look one time, before the shop opens?", "mark": ["box"]},
            ],
        },
        {   # chapter 3, part 3: a processor
            "part": 2,
            "title": "A machine looks into each box one time, and prints the card",
            "chips": ["`@Inventory class Lamp`", "The build writes a Kotlin file", "Your edit in it is lost"],
            "show": ["box", "carol", "wes", "card", "machine"],
            "beats": [
                {"say": "Yes: a machine. Early in the morning, it looks into each box and prints a card for it.",
                 "mark": ["machine"], "move": [["mc", "mine", 2600], ["cc", "mine", 4000]]},
                {"say": "Carol puts a new part into the box. After the next night, the new card has it, and nobody wrote it.",
                 "mark": ["card"], "set": {"card": {"rows": ["bulbs", "shade", "watts"], "mark": "ok"}}, "notes": [["right", "the new card: watts=$watts", "mint"]]},
                {"say": "In the code, the machine is an annotation processor, and KSP runs it in the build. The card is an ordinary Kotlin file.",
                 "voice": "In the code, the machine is an annotation processor, and K S P runs it in the build. The card is an ordinary Kotlin file.",
                 "mark": ["machine"]},
                {"say": "Do not write on a printed card. After the next print, your words are gone.", "mark": ["card"], "notes": [["left", "Generated by InventoryProcessor", "plain"]]},
                {"say": "When does this machine start?", "mark": ["carol"]},
            ],
        },
        {   # chapter 4, part 4: one task, before the compiler
            "part": 3,
            "title": "The cards are ready before the door opens",
            "chips": ["`./gradlew kspKotlin`", "KSP runs before the compiler", "Look in build, not in src"],
            "show": ["box", "carol", "wes", "card", "machine"],
            "set": {"card": {"rows": ["bulbs", "shade", "watts"]}},
            "beats": [
                {"say": "It starts before the door opens, and never after. Wes waits outside.", "mark": ["wes"]},
                {"say": "First, somebody builds the machine. Then it prints the cards, and only then Carol packs boxes and cards together.",
                 "mark": ["machine"], "move": [["mc", "mine", 2800], ["cc", "mine", 4200]]},
                {"say": "In the code, these are tasks of the build. KSP runs first, and the Kotlin compiler then takes your files and the cards.",
                 "voice": "In the code, these are tasks of the build. K S P runs first, and the Kotlin compiler then takes your files and the cards.",
                 "mark": ["carol"], "notes": [["left", "kspKotlin, then compileKotlin", "plain"]]},
                {"say": "The printed cards have their own drawer. Look for them in the build folder, and not between your own papers.",
                 "mark": ["card"], "notes": [["right", "build/generated/ksp/", "mint"]]},
                {"say": "But what can the machine see in a box?", "mark": ["box"]},
            ],
        },
        {   # chapter 5, part 5: limits
            "part": 4,
            "title": "It reads the names of the parts, and not the trick",
            "chips": ["`KSFunctionDeclaration`", "Names and types, no code", "It cannot change your class"],
            "show": ["box", "carol", "wes", "card", "machine"],
            "set": {"box": {"open": True}, "card": {"rows": ["bulbs", "shade", "watts"]}},
            "beats": [
                {"say": "It sees the names of the parts. It does not see how the trick works, and Wes is happy about that.", "mark": ["wes"]},
                {"say": "In the code, a processor sees names and types. It does not see the body of a function, or the value of a default.",
                 "mark": ["machine"], "notes": [["left", "heightCm: it has a default, and not the 60", "plain"]]},
                {"say": "And it cannot put a thing into your box. It can only lay a new card next to it.",
                 "mark": ["card"], "move": [["mc", "mine", 2400], ["cc", "mine", 3800]], "set": {"box": {"open": False}}},
                {"say": "So the card is an extension function in a new file, and your class stays as it was.",
                 "mark": ["box"], "notes": [["right", "lamp.inventoryCard()", "mint"]]},
                {"say": "Do you need this machine for each box?", "mark": ["carol"]},
            ],
        },
        {   # chapter 6, part 6: which of the three, and the return
            "part": 5,
            "title": "One box, a strange box, or a full shelf",
            "chips": ["by hand, reflection or KSP", "Who writes it, and when", "A machine for one card"],
            "callout": ["next", "Rule", "By hand for one class. Reflection for classes that you do not own. A processor when the same code repeats in many classes."],
            "show": ["box", "carol", "wes", "card", "machine"],
            "set": {"card": {"rows": ["bulbs", "shade", "watts"]}},
            "beats": [
                {"say": "No. For one box, Carol writes the card before the machine is warm.", "mark": ["carol"], "notes": [["left", "one class or two: by hand", "plain"]]},
                {"say": "If a visitor brings a strange box, she opens it and looks. That is reflection.", "mark": ["box"], "set": {"box": {"open": True}}, "move": [["bc", "ping", 900]]},
                {"say": "For a full shelf with the same type of card, take the machine.", "mark": ["machine"], "notes": [["right", "many classes: a processor", "mint"]]},
                {"say": "In the code, ask who writes it, and when. A mistake in the build stops you, and not your user.", "mark": ["card"]},
                {"say": "It is evening: Wes reads his card, takes a cable with him, and the lamp goes on. In your code, which list of names do you write by hand?",
                 "mark": ["wes"], "move": [["wc", "req", 1000, "back"]]},
            ],
        },
    ],
}
