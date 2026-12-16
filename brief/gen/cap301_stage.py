"""The stage of lesson cap3-01, one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cap3-01.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       the ranger station of your nature park, where notes from the forest come in.
  The people      Kit, who walks in the forest, and Yvonne, who has the desk.
  The stake       a bear is near the tents, and the warning board must show it tonight.
  The search      who must check the notes of Kit, and who must know each kind of news?
  The first fix   each desk reads the note in its own way. One desk acts, one desk falls over it, and one desk sees nothing.
  The turn        Yvonne checks each note one time, at the door, and from then on only good forms go to the desks.
  The return      the bear goes away, and the guests sleep well. Where does your code read raw text two times?

What each object is in code: Kit's note has the raw fields, Yvonne is the function `parseEvent`, a form is an event, the list of the forms is the
sealed type, and the three boards are handlers.
Each number in the text below is a number of the lesson text.

How code is said: `else` is "else", `init` is "init", `when` is "when".

Yvonne or the form is in the middle, Kit is at the upper left. The food list, the warning board and the tray are at the other corners.
"""

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric ranger station. A woman at a high desk reads a note with a lens. A walker from the forest stands on one side, and two boards stand on the other side.",
    "legend": [["a note", "req"], ["a good form", "mine"], ["a bad note", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186], "phone": [0, -202]}, "right": {"wide": [196, -186], "phone": [0, -171]}, "low": {"wide": [0, 196], "phone": [0, 206]}},
    "things": {
        "kit": {"kind": "Visitor", "at": [-13, 0], "phone": [-9, 1], "name": "Kit", "tag": "over", "opts": {"shirt": "green", "skin": "light", "hair": "#a5632f", "cap": "#5d8a4a", "face": "right"}},
        "note": {"kind": "OrderPaper", "at": [0, 0], "phone": [0, 0], "name": "Kit's note", "opts": {"lines": 2}},
        "yv": {"kind": "NoteReader", "at": [0, 0], "phone": [0, 0], "name": "Yvonne", "opts": {"papers": 2, "shirt": "orange", "skin": "deep", "hair": "#2a211b", "bun": True}},
        "form": {"kind": "ClipForm", "at": [0, 0], "phone": [0, 0], "name": "Form", "opts": {"main": ["seen", "where", "grams"]}},
        "map": {"kind": "WallBoard", "at": [0, 13], "phone": [-1, 9], "name": "Map", "tag": "over", "opts": {"rows": ["deer", "", ""]}},
        "food": {"kind": "WorkTable", "at": [13, 0], "phone": [9, -1], "name": "Food desk", "opts": {"label": "food", "item": "papers", "shirt": "blue", "skin": "mid", "hair": "#3b2a20", "face": "left"}},
        "warn": {"kind": "RuleCard", "at": [0, -13], "phone": [1, -9], "name": "Warning board", "opts": {"word": "all ok", "tone": "green", "lines": 0}},
        "tray": {"kind": "LetterTray", "at": [0, -13], "phone": [1, -9], "name": "Tray: back", "opts": {"letters": 0}},
    },
    "links": {
        "kn": ["kit", "note"],
        "nm": ["note", "map"],
        "nf": ["note", "food"],
        "nw": ["note", "warn"],
        "ky": ["kit", "yv"],
        "ym": ["yv", "map"],
        "yf": ["yv", "food"],
        "yt": ["yv", "tray"],
        "yw": ["yv", "warn"],
        "kf": ["kit", "form"],
        "fm": ["form", "map"],
        "ff": ["form", "food"],
        "fw": ["form", "warn"],
    },
    "steps": [
        {   # chapter 1, part 1
            "part": 0,
            "title": "One note goes to three desks, and the bear is not on the board",
            "chips": ["`onScan(type, id, \"2.5\")`", "Each desk checks for itself", "One acts, and the next one fails"],
            "show": ["kit", "note", "map", "food", "warn"],
            "beats": [
                {"say": "Kit walks in the forest of your nature park, and he writes notes. A bear is near the tents.",
                 "mark": ["kit"], "move": [["kn", "req", 2500]]},
                {"say": "His notes go from desk to desk. The map desk reads one, and puts in a pin.",
                 "mark": ["map"], "move": [["nm", "req", 1800]]},
                {"say": "The food desk reads a weight of 2.5, and wants a whole number. So it stops the full line.",
                 "voice": "The food desk reads a weight of two point five, and wants a whole number. So it stops the full line.",
                 "mark": ["food"], "move": [["nf", "kill", 900]], "notes": [["left", "NumberFormatException: 2.5", "danger"]]},
                {"say": "The warning desk waits for the words bear seen, and Kit wrote saw bear. The board says all ok.",
                 "mark": ["warn"], "move": [["nw", "kill", 1400]], "notes": [["right", "texts sent: 0", "danger"]]},
                {"say": "In the code, the note is raw text, and the desks are handlers. Who tells the guests?",
                 "mark": ["note"]},
            ],
        },
        {   # chapter 2, part 2
            "part": 1,
            "title": "The park prints one form for each kind of news, and no more",
            "chips": ["`sealed interface ParcelEvent`", "A closed list of facts", "An event that a desk changes"],
            "show": ["kit", "form", "map", "food", "warn"],
            "beats": [
                {"say": "You print forms. One is for an animal that somebody saw, one for food, and no other kind of news can exist.",
                 "mark": ["form"], "move": [["kf", "req", 2600]]},
                {"say": "Each form says what occurred: bear seen. That is a fact, so no desk can say no to it.",
                 "mark": ["form"], "set": {"form": {"main": ["bear", "seen", "camp"]}}},
                {"say": "And no desk can change it. If Kit was wrong, he writes a new form.",
                 "mark": ["kit"], "move": [["kf", "req", 1700]]},
                {"say": "In the code, the list is a sealed type, and each form is a data class. Now the compiler knows each kind.",
                 "mark": ["form"], "notes": [["left", "5 types: 2 close a list, 3 have values", "plain"]]},
                {"say": "Then one dry summer, you need a new form.",
                 "mark": ["map"]},
            ],
        },
        {   # chapter 3, part 3
            "part": 2,
            "title": "A desk with a box for other things loses the fire",
            "chips": ["`when (event) { ... }`", "The compiler lists the work", "An `else` that hides a kind"],
            "callout": ["next", "Rule", "Write no `else` over your own events."],
            "show": ["kit", "form", "map", "food", "warn"],
            "beats": [
                {"say": "The new form is for a fire in the forest. Which desks must learn it?",
                 "mark": ["form"], "set": {"form": {"main": ["fire", "seen", "hill"]}}},
                {"say": "Two desks have a line for each kind of form. They call at once: we have no line for a fire!",
                 "mark": ["map"], "move": [["fm", "req", 900]], "notes": [["left", "no else: a compile error", "mint"]]},
                {"say": "The food desk has a box for all other things. The form goes into it, and nobody reads it.",
                 "mark": ["food"], "move": [["ff", "kill", 900]], "notes": [["right", "else: a lost parcel is other", "danger"]]},
                {"say": "In the code, that box is an `else`. Without it, a `when` over a sealed type must have each kind.",
                 "voice": "In the code, that box is an else. Without it, a when over a sealed type must have each kind.",
                 "mark": ["form"]},
                {"say": "Even a correct form can have a wrong number in it.",
                 "mark": ["form"]},
            ],
        },
        {   # chapter 4, part 4
            "part": 3,
            "title": "Each box on the form has its unit, so Kit mixes no numbers",
            "chips": ["`class Weight(val grams: Long)`", "One type for each meaning", "Two plain numbers, mixed"],
            "show": ["kit", "form", "map", "food", "warn"],
            "beats": [
                {"say": "Kit writes two numbers for a box of food: 2500 and 40.",
                 "voice": "Kit writes two numbers for a box of food: two thousand five hundred and forty.",
                 "mark": ["kit"], "move": [["kf", "req", 2500]]},
                {"say": "On the old form, he can mix them. Then a small box is as long as a bus.",
                 "mark": ["food"], "notes": [["left", "40 grams, and 25 metres long", "danger"]]},
                {"say": "On the new form, the weight has its own box, with the word grams. No length fits in there.",
                 "mark": ["form"], "set": {"form": {"main": ["food", "grams", "length"]}}},
                {"say": "In the code, a weight is a type with one field. Its `init` block refuses a bad value.",
                 "voice": "In the code, a weight is a type with one field. Its init block refuses a bad value.",
                 "mark": ["form"], "notes": [["right", "in memory: field weight: long", "mint"]]},
                {"say": "But who looks at the form before it goes to the desks?",
                 "mark": ["warn"]},
            ],
        },
        {   # chapter 5, part 5
            "part": 4,
            "title": "Yvonne reads each note one time, at the door",
            "chips": ["`parseEvent(raw): Parsed`", "An event, or a reason", "An exception that stops the loop"],
            "show": ["kit", "yv", "map", "food", "tray"],
            "beats": [
                {"say": "Yvonne has a desk at the door, and a lens. Each note comes to her first.",
                 "mark": ["yv"], "move": [["ky", "req", 2300]]},
                {"say": "If it is good, she makes a form, and the form goes to the desks. They do not check it again.",
                 "mark": ["food"], "move": [["ym", "mine", 2500], ["yf", "mine", 2500]]},
                {"say": "If it is bad, she writes the reason on it, and she takes the next note. She never guesses.",
                 "mark": ["tray"], "set": {"tray": {"letters": 3}}, "move": [["yt", "kill", 1700]], "notes": [["left", "1 accepted, 5 rejected", "mint"]]},
                {"say": "In the code, she is one function at the edge. It returns an event or a reason, and it does not throw.",
                 "mark": ["yv"]},
                {"say": "Then a note comes from the park next door.",
                 "mark": ["kit"]},
            ],
        },
        {   # chapter 6, part 6
            "part": 5,
            "title": "A new kind of note comes too early, and Yvonne sends it back",
            "chips": ["`else -> Rejected(...)`", "An `else` only at the door", "A sender that is too new"],
            "show": ["kit", "yv", "map", "food", "warn"],
            "beats": [
                {"say": "It says: wolf seen. You do not have such a form yet.",
                 "mark": ["yv"], "move": [["ky", "req", 800]]},
                {"say": "Yvonne puts it on the pile of unknown notes, with the reason. So nothing breaks.",
                 "mark": ["yv"], "notes": [["left", "unknown event type: lost", "sand"]]},
                {"say": "In the code, this `else` is correct, because nobody can list all texts. Change the readers first, and then the sender.",
                 "voice": "In the code, this else is correct, because nobody can list all texts. Change the readers first, and then the sender.",
                 "mark": ["food"], "notes": [["right", "readers first, then the sender", "mint"]]},
                {"say": "Kit's note about the bear is a good form now, and the board is red. The guests stay inside, and the bear goes away.",
                 "mark": ["warn"], "set": {"warn": {"word": "bear", "tone": "red"}}, "move": [["yw", "mine", 1500]]},
                {"say": "In your code, which text do two places read, each in its own way?",
                 "mark": ["map"]},
            ],
        },
    ],
}
