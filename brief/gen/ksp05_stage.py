"""The stage of lesson ksp-05: one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/ksp-05.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your block of flats, on the day when somebody checks all smoke alarms.
  The people      Clark, who checks the alarms, and Paula, who lives at the top with a small baby.
  The stake       the alarm of Paula must work tonight.
  The search      Clark finds a problem, shouts and runs away, and you do not know what or where.
  The first fix   he writes "something is wrong". Now you know that, and nothing more.
  The turn        each line says what, where and what to do, and he walks on to the next door.
  The return      the alarm at the top is loud, and the baby is awake. Which line of your processor can throw?

What each object is in code: the flats are the classes, Clark is the processor, the shout is an exception, the report is the list of messages of the
logger, and the door with no key yet is a class with a type that does not exist yet.
Each number in the text below is a number of the lesson text.

How code is said: KSP is "K S P", `logger.error` is "the error function of the logger".

Clark is in the middle, the house at the upper right, Paula at the lower left, you at the upper left, the report at the lower right.
"""

# "req" is Clark on his way, "ping" is a shout, "mine" is a line of the report, "kill" is a bad end

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric block of flats with four floors. A man with a cap checks the smoke alarms, and a woman waits in front. "
           "The owner of the house has a table at the left side, and a report on a stand is at the right.",
    "legend": [["Clark goes", "req"], ["a shout", "ping"], ["a line of the report", "mine"], ["a bad end", "kill"]],
    "view": {"wide": [-350, -206, 700, 444], "phone": [-170, -220, 340, 470]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
    },
    "things": {
        "you": {"kind": "WorkTable", "at": [-13, 0], "phone": [-8, 0], "name": "You", "opts": {"shirt": "purple", "skin": "mid", "hair": "#3b2a20", "item": "lamp"}},
        "clark": {"kind": "Visitor", "at": [0, 0], "phone": [0, 0], "name": "Clark", "opts": {"shirt": "green", "skin": "light", "hair": "#a5632f", "cap": "#e0762f", "face": "right"}},
        "paula": {"kind": "Person", "at": [0, -13], "phone": [0, -9], "name": "Paula", "opts": {"shirt": "orange", "skin": "deep", "hair": "#2a211b", "bun": True, "face": "right"}},
        "flats": {"kind": "FlatBlock", "at": [0, 13], "phone": [-1, 9], "name": "Your house", "tag": "over"},
        "report": {"kind": "NoteCard", "at": [13, 0], "phone": [9, 0], "name": "The report", "opts": {"title": "report", "rows": ["", "", ""], "blank": True}},
    },
    "links": {
        "cy": ["clark", "you"],
        "pc": ["paula", "clark"],
        "cf": ["clark", "flats"],
        "cr": ["clark", "report"],
    },
    "steps": [
        {   # chapter 1, part 1: an exception
            "part": 0,
            "title": "Clark shouts and runs away, and nobody knows which door",
            "chips": ["`primaryConstructor!!`", "An exception hides the mistake", "No file, no line, no name"],
            "show": ["you", "clark", "paula", "flats", "report"],
            "beats": [
                {"say": "Paula lives on the top floor with a small baby. Today, Clark checks all smoke alarms in your house.",
                 "mark": ["paula"], "move": [["cf", "req", 3800]]},
                {"say": "Behind one door, there is no flat at all, only a wall. Clark throws his ladder down, shouts, and runs home.",
                 "mark": ["clark"], "set": {"flats": {"marks": ["ok", "bad"]}}, "move": [["cy", "ping", 4400]]},
                {"say": "You heard the shout. You do not know the floor or the door, and nobody saw the alarm of Paula.",
                 "mark": ["you"], "notes": [["left", "NullPointerException (no error message)", "danger"]]},
                {"say": "In the code, this is an exception in a processor. It also stops all other processors of the build.", "mark": ["clark"]},
                {"say": "What must he give you, in place of a shout?", "mark": ["report"]},
            ],
        },
        {   # chapter 2, part 2: what, where, what to do
            "part": 1,
            "title": "Something is wrong, and that is all that he writes",
            "chips": ["`logger.error(text, symbol)`", "What, where, and what to do", "A true text that helps nobody"],
            "show": ["you", "clark", "paula", "flats", "report"],
            "set": {"flats": {"marks": ["ok", "bad"]}},
            "beats": [
                {"say": "He comes back, and writes: something is wrong. That is true, and you still look behind each door.",
                 "mark": ["report"], "set": {"report": {"rows": ["something", "is wrong"]}}, "move": [["cr", "mine", 600]], "notes": [["left", "one vague text for all classes", "danger"]]},
                {"say": "So each line gets three parts: what is wrong, where it is, and what you must do.",
                 "mark": ["report"], "set": {"report": {"rows": ["no flat", "floor 2", "ask owner"]}}, "notes": [["right", "Crate.kt:6: no primary constructor", "mint"]]},
                {"say": "In the code, give the symbol to the error function of the logger. KSP then writes the file and the line.",
                 "voice": "In the code, give the symbol to the error function of the logger. K S P then writes the file and the line.", "mark": ["clark"]},
                {"say": "Write it for a person who never saw your processor. No word from the inside of KSP helps her.",
                 "voice": "Write it for a person who never saw your processor. No word from the inside of K S P helps her.", "mark": ["paula"]},
                {"say": "One line is ready, and Clark takes his coat.", "mark": ["clark"]},
            ],
        },
        {   # chapter 3, part 3: all problems
            "part": 2,
            "title": "One walk, one list, and all the problems on it",
            "chips": ["`if (!check(symbol)) continue`", "All mistakes in one build", "A return in the loop"],
            "show": ["you", "clark", "paula", "flats", "report"],
            "set": {"flats": {"marks": ["ok", "bad"]}, "report": {"rows": ["floor 2"]}},
            "beats": [
                {"say": "If he goes now, you repair one door, and call him again. Then he finds the next one, and goes home again.",
                 "mark": ["you"], "move": [["cy", "kill", 1600], ["cf", "req", 4200]]},
                {"say": "So he writes the line, and walks on. He checks each door, also after a bad one.",
                 "mark": ["flats"], "set": {"flats": {"marks": ["ok", "bad", "warn", "bad"]}, "report": {"rows": ["floor 2", "floor 3", "floor 4"]}}, "move": [["cf", "req", 900], ["cr", "mine", 2900]]},
                {"say": "In the evening, you have one paper with all problems.", "mark": ["report"], "notes": [["right", "one build: three errors, one warning", "mint"]]},
                {"say": "In the code, the difference is one word: `continue`, and not `return`. The error marks the build, and the loop goes on.",
                 "voice": "In the code, the difference is one word: continue, and not return. The error marks the build, and the loop goes on.", "mark": ["clark"],
                 "notes": [["left", "return: it found only Crate", "danger"]]},
                {"say": "But the third floor has a yellow mark. Is that an error?", "mark": ["flats"]},
            ],
        },
        {   # chapter 4, part 4: error or warning
            "part": 3,
            "title": "Red for a dead alarm, yellow for a surprise",
            "chips": ["`logger.warn(text, param)`", "An error stops the build", "logger.exception does not stop it"],
            "callout": ["warn", "Rule", "Report a caught exception with logger.error. The function logger.exception prints an error, and the build passes."],
            "show": ["you", "clark", "paula", "flats", "report"],
            "set": {"flats": {"marks": ["ok", "bad", "warn", "bad"]}, "report": {"rows": ["red: 2, 4", "yellow: 3"]}},
            "beats": [
                {"say": "No. That alarm works, but it is so quiet that you must know about it.", "mark": ["flats"]},
                {"say": "So Clark has two colours. Red is for a thing that does not work, and yellow for a surprise.",
                 "mark": ["report"], "move": [["cr", "mine", 600]]},
                {"say": "In the code, an error stops the build, and a warning does not. A default value that the builder cannot see is a warning.",
                 "mark": ["clark"], "notes": [["right", "PlantBuilder: waterEveryDays, the 7 is lost", "plain"]]},
                {"say": "One function of the logger is a trap. It prints a red line, and the build is green.", "mark": ["report"], "notes": [["left", "logger.exception: BUILD SUCCESSFUL", "danger"]]},
                {"say": "And then Clark stands at a door with no key.", "mark": ["clark"]},
            ],
        },
        {   # chapter 5, part 5: validate, and the return
            "part": 4,
            "title": "The key comes later, so Clark comes back",
            "chips": ["`symbol.validate(apiFeatures)`", "Not ready: try the next round", "A type that nobody writes"],
            "show": ["you", "clark", "paula", "flats", "report"],
            "set": {"flats": {"marks": ["ok", "ok", "ok", "wait"]}, "report": {"title": "later", "rows": ["floor 4"], "color": "#a9c9ea"}},
            "beats": [
                {"say": "Paula comes home with the key at noon. Clark writes no error: he puts the door on a small list.",
                 "mark": ["report"], "move": [["cr", "mine", 4200]]},
                {"say": "In the code, ask if all types exist. If not, give the symbol back, and KSP brings it in the next round.",
                 "voice": "In the code, ask if all types exist. If not, give the symbol back, and K S P brings it in the next round.",
                 "mark": ["clark"], "notes": [["right", "validate() is false: return later", "mint"]]},
                {"say": "If nobody ever writes this type, the compiler says which one it is.", "mark": ["you"], "notes": [["left", "Unresolved reference 'Sticker'.", "plain"]]},
                {"say": "At noon, the last alarm is loud, the baby is awake, and Paula is happy with one of them.",
                 "mark": ["paula", "flats"], "set": {"flats": {"marks": ["ok", "ok", "ok", "ok"]}, "report": {"rows": ["", "", ""]}}, "move": [["cf", "req", 200]]},
                {"say": "Which line of your processor can throw, with no file and no name?", "mark": ["clark"]},
            ],
        },
    ],
}
