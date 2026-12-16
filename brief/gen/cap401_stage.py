"""The stage of lesson cap4-01, one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cap4-01.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your music festival on a field, on the morning before the first concert.
  The people      Carla, who builds it up, and Elton, who has the electricity.
  The stake       the concert starts in the evening, and the stage needs sound, light and power before that.
  The search      who tells Carla what each part needs, and in which order must the parts come?
  The first fix   a helper brings to each part all that it needs. He remembers nothing, and two generators stand on the field.
  The turn        Carla reads all the cards first, then she walks from the stage down to the power, and each shared thing has one place with a lock.
  The return      one generator gives power to all, and the band plays. Which shared object does your code build two times?

What each object is in code: Carla is the container, the stage and its parts are components, a card is a constructor, the one generator is a
singleton, and the drawers are a map with bins.
Each number in the text below is a number of the lesson text.

How code is said: `@Inject` is "inject", `computeIfAbsent` is "compute if absent", `get` is "get", C12 is "C twelve".

Carla is in the middle, the helpers are at the upper left, and the stage is at the lower right. The cards or the drawers are at the upper right, and the generator is at the lower left.
"""

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric music festival on a field. A woman at a desk with papers is in the middle. An open stage with loudspeakers is on one side, and a yellow generator is on the other side.",
    "legend": [["a request", "req"], ["a finished part", "back"], ["a problem", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186], "phone": [0, -202]}, "right": {"wide": [196, -186], "phone": [0, -171]}, "low": {"wide": [0, 196], "phone": [0, 206]}},
    "things": {
        "help": {"kind": "Crowd", "at": [-13, 0], "phone": [-9, 1], "name": "Helpers", "opts": {"people": 3}},
        "car": {"kind": "NoteReader", "at": [0, 0], "phone": [0, 0], "name": "Carla", "opts": {"papers": 3, "shirt": "purple", "skin": "mid", "hair": "#3b2a20", "bun": True}},
        "stage": {"kind": "MusicStage", "at": [13, 0], "phone": [9, -1], "name": "Stage", "opts": {"sign": "music"}},
        "gen": {"kind": "Generator", "at": [0, -13], "phone": [1, -9], "name": "Elton's generator"},
        "card": {"kind": "NoteCard", "at": [0, 13], "phone": [-1, 9], "name": "Card of the stage", "tag": "over", "opts": {"title": "needs", "rows": ["sound", "light", "power"]}},
        "draw": {"kind": "CardCabinet", "at": [0, 13], "phone": [-1, 9], "name": "Drawers", "tag": "over"},
    },
    "links": {
        "hc": ["help", "car"],
        "cs": ["car", "stage"],
        "cg": ["car", "gen"],
        "cc": ["card", "car"],
        "cd": ["car", "draw"],
    },
    "steps": [
        {   # chapter 1, part 1
            "part": 0,
            "title": "A helper with no memory brings two generators",
            "chips": ["`build(type)`, ten lines", "The constructor says the needs", "A shared part, made two times"],
            "show": ["help", "car", "stage", "gen", "card"],
            "set": {"gen": {"n": 1}},
            "beats": [
                {"say": "It is the morning before your music festival. Carla builds it up, and each part has a card with its needs.",
                 "mark": ["card"], "move": [["cc", "req", 4000]]},
                {"say": "The stage needs sound and light, and these two need power. A helper runs and brings all of it.",
                 "mark": ["help"], "move": [["hc", "req", 2500], ["cs", "back", 4800]]},
                {"say": "He remembers nothing. For the sound he brings a generator, and for the light he brings one more.",
                 "mark": ["gen"], "set": {"gen": {"n": 2}}, "notes": [["left", "new SeatingPlan: 2 times", "danger"]]},
                {"say": "In the code, Carla is a container, and a card is a constructor. What two parts share must come one time.",
                 "mark": ["car"], "notes": [["right", "with a memory: 1 time", "mint"]]},
                {"say": "First, who is a part of the festival at all?",
                 "mark": ["help"]},
            ],
        },
        {   # chapter 2, part 2
            "part": 1,
            "title": "Carla reads the badges, and she wakes nobody up",
            "chips": ["`Class.forName(name, false, ...)`", "Load the class, run nothing", "Start-up code that runs too early"],
            "show": ["help", "car", "stage", "gen", "card"],
            "beats": [
                {"say": "All the parts lie in boxes on the field. She walks from box to box, and looks for a badge.",
                 "mark": ["car"], "move": [["cs", "req", 2500], ["cg", "req", 3500]]},
                {"say": "On her first walk, she turned on each machine that she touched. A speaker played, and a pump ran.",
                 "mark": ["gen"], "notes": [["left", "true: two classes start to work", "danger"]]},
                {"say": "Now she only reads the badge. In the code, the walk is a class path scan, and the word is `false`.",
                 "voice": "Now she only reads the badge. In the code, the walk is a class path scan, and the word is false.",
                 "mark": ["car"], "notes": [["right", "false: no start-up code runs", "mint"]]},
                {"say": "The walk costs time each morning. And a box with no visible badge is not in her list, with no error.",
                 "mark": ["help"]},
                {"say": "Then she finds a part with two cards.",
                 "mark": ["card"]},
            ],
        },
        {   # chapter 3, part 3
            "part": 2,
            "title": "Two cards on one part, and Carla does not guess",
            "chips": ["`@Inject PriceList(...)`", "One constructor, or a mark", "A second one that nobody wrote"],
            "show": ["help", "car", "stage", "gen", "card"],
            "beats": [
                {"say": "One card says: needs power. The other one says: needs power and a key.",
                 "mark": ["card"], "set": {"card": {"rows": ["power", "or power", "+ key"], "mark": "bad"}}},
                {"say": "If she takes the first one, it is only luck. So she asks for a mark on one card, or she stops.",
                 "mark": ["car"], "move": [["cc", "kill", 900]], "notes": [["left", "2 public constructors: refused", "mint"]]},
                {"say": "And sometimes the printer adds a card that nobody wrote.",
                 "mark": ["card"]},
                {"say": "In the code, a card is a constructor, and Kotlin makes a second one for default values. So mark one with `@Inject`.",
                 "voice": "In the code, a card is a constructor, and Kotlin makes a second one for default values. So mark one with inject.",
                 "mark": ["car"], "set": {"card": {"rows": ["power", "", ""], "mark": "ok"}}, "notes": [["right", "a default value: 1 more constructor", "sand"]]},
                {"say": "The cards are clear. What comes first?",
                 "mark": ["stage"]},
            ],
        },
        {   # chapter 4, part 4
            "part": 3,
            "title": "Carla walks down to the power, and builds on the way back",
            "chips": ["`visit(type)`, then `order.add`", "The deepest part comes first", "Three parts in a circle"],
            "show": ["help", "car", "stage", "gen", "card"],
            "beats": [
                {"say": "She starts at the stage, and asks what it needs. Then she asks the sound the same, down to the power.",
                 "mark": ["stage"], "move": [["cs", "req", 1500], ["cg", "req", 4400]]},
                {"say": "The power needs nothing. So it comes first, then the sound and the light, and the stage is last.",
                 "mark": ["gen"], "move": [["cg", "back", 1500, "back"], ["cs", "back", 4800]]},
                {"say": "One plan had a circle. The lamp needs power, the power needs fuel, and the fuel truck needs the lamp.",
                 "mark": ["card"], "set": {"card": {"title": "circle", "rows": ["lamp", "power", "fuel"], "mark": "bad"}}, "notes": [["left", "A -> B -> C -> A: refused", "danger"]]},
                {"say": "In the code, this is a depth-first walk. It finds each circle at the start, before one part is built.",
                 "mark": ["car"], "notes": [["right", "it stops before the first object", "mint"]]},
                {"say": "Now all the helpers start at the same time.",
                 "mark": ["help"]},
            ],
        },
        {   # chapter 5, part 5
            "part": 4,
            "title": "Eight helpers look into one drawer, and bring eight generators",
            "chips": ["`map.computeIfAbsent(...)`", "Look, and then build", "A map that changes in its own call"],
            "show": ["help", "car", "stage", "gen", "draw"],
            "set": {"gen": {"n": 1}},
            "beats": [
                {"say": "Each helper opens the drawer for power, and it is empty. So each one brings a generator.",
                 "mark": ["help"], "set": {"help": {"people": 8}, "draw": {"open": [[1, ""]]}, "gen": {"n": 2}}, "notes": [["left", "constructor ran 8 times", "danger"]]},
                {"say": "The next rule: who opens a drawer also locks it, until the part is there.",
                 "mark": ["draw"], "move": [["cd", "req", 1500]]},
                {"say": "But to build the sound, a helper needs the drawer for power. If that is the same drawer, he stands before his own lock.",
                 "mark": ["draw"], "move": [["cd", "kill", 4300]], "notes": [["right", "287 of 1,000: Recursive update", "danger"]]},
                {"say": "In the code, the drawers are the bins of a map. With `computeIfAbsent`, the function must not change the same map.",
                 "voice": "In the code, the drawers are the bins of a map. With compute if absent, the function must not change the same map.",
                 "mark": ["car"]},
                {"say": "So what is a safe place for one generator?",
                 "mark": ["gen"], "set": {"gen": {"n": 1}}},
            ],
        },
        {   # chapter 6, part 6
            "part": 5,
            "title": "Each shared part has its own box, with its own lock",
            "chips": ["`SingletonCell.get()`", "Look, lock, look again", "A field that is not volatile"],
            "callout": ["next", "Rule", "Look, take the lock, and look again."],
            "show": ["help", "car", "stage", "gen", "card"],
            "beats": [
                {"say": "Now each shared part has its own box. The first helper finds it empty, takes the lock, and builds.",
                 "mark": ["gen"], "move": [["cg", "req", 3500]]},
                {"say": "The others wait. When one gets the lock, he looks again, and the generator is there.",
                 "mark": ["help"], "set": {"help": {"people": 8}}, "move": [["hc", "slow", 500]], "notes": [["left", "constructor ran 1 time", "mint"]]},
                {"say": "In the code, the box is a cell, with two looks and a volatile field. And with no circle of parts, no two locks wait for each other.",
                 "mark": ["car"]},
                {"say": "It gets dark. Elton's one generator hums on the field, the lamps go on, and the band plays.",
                 "mark": ["stage"], "set": {"stage": {"band": True, "lit": True}}, "move": [["cg", "back", 2000, "back"]]},
                {"say": "In your code, which shared object is built two times?",
                 "mark": ["gen"]},
            ],
        },
    ],
}
