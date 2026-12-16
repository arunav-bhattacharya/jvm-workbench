"""The stage of lesson dop-02: one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/dop-02.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your game library, in a small town with much rain.
  The people      Rhoda, who sits at the desk with a sheet, and Lionel, who brings a game of a new kind.
  The stake       Lionel's club starts at six, and Rhoda must say for how long he can keep each game.
  The search      a thing lies on the desk, and no line of the sheet fits. Who can put a new kind on the shelf?
  The first fix   one grey line at the end: all other things, zero days. It gives an answer, and the answer is wrong.
  The turn        a lock on the shelf, and no grey line. Then each new kind shows the empty lines of the sheet.
  The return      Lionel goes home in time, with the right card. Where does a default of yours answer for something that you do not know?

What each object is in code: the shelf is a sealed type, a place on it is a permitted subtype, the sheet is a switch,
a line is a case, and the grey line is the default.
Each number in the text below is a number of the lesson text.

The sheet is in the middle, between Rhoda and Lionel. The shelf is at the upper right, and the thing of the chapter is in front.
"""

# "req" is a thing that somebody brings, "back" is a good answer, "kill" is a thing that does not pass, "write" is a new line

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric game library. A large sheet with one line for each kind of game stands in the middle. A woman with glasses, a young man and a wooden shelf with games are around it.",
    "legend": [["a thing comes", "req"], ["a good answer", "back"], ["it does not pass", "kill"], ["a new line", "write"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-190, -186], "phone": [0, -202]},
        "right": {"wide": [190, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "rhoda": {"kind": "Visitor", "at": [-13, 0], "phone": [-8, 0], "name": "Rhoda", "tag": "over", "opts": {"shirt": "green", "skin": "deep", "hair": "#2a211b", "bun": True, "glasses": True, "face": "right"}},
        "sheet": {"kind": "ClerkSheet", "at": [0, 0], "phone": [0, 0], "name": "Sheet", "opts": {"rows": 3}},
        "lionel": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Lionel", "opts": {"shirt": "yellow", "skin": "light", "hair": "#a5632f", "face": "left"}},
        "wall": {"kind": "GameWall", "at": [0, 13], "phone": [0, 8], "name": "Shelf", "tag": "over", "opts": {"kinds": 3}},
        "box": {"kind": "GameBox", "at": [0, -13], "phone": [0, -8], "name": "New game", "opts": {"fresh": True}},
        "guest": {"kind": "Parcel", "at": [0, -13], "phone": [0, -8], "name": "From a friend"},
        "plain": {"kind": "GameBox", "at": [0, -13], "phone": [0, -8], "name": "White box", "opts": {"plain": True}},
        "van": {"kind": "Van", "at": [0, -13], "phone": [0, -8], "name": "Van of a friend"},
        "sick": {"kind": "GameBox", "at": [0, -13], "phone": [0, -8], "name": "Broken game", "opts": {"broken": True}},
    },
    "links": {
        "rs": ["rhoda", "sheet"],
        "sl": ["sheet", "lionel"],
        "ws": ["wall", "sheet"],
        "bs": ["box", "sheet"],
        "gs": ["guest", "sheet"],
        "ps": ["plain", "sheet"],
        "vs": ["van", "sheet", {"variant": "dashed"}],
        "ks": ["sick", "sheet"],
    },
    "steps": [
        {   # chapter 1, part 1: a sealed type closes the list of its subtypes. The stake
            "part": 0,
            "title": "Lionel brings a kind that no line knows",
            "chips": ["`sealed interface Request`", "Anybody can add a kind", "A lock closes the list"],
            "show": ["rhoda", "sheet", "lionel", "wall", "box"],
            "beats": [
                {"say": "Lionel's club starts at six. He puts a box on the desk, and asks how long he can keep it.",
                 "mark": ["lionel", "box"], "move": [["bs", "req", 900]]},
                {"say": "Rhoda goes down her sheet: board, cards, dice. No line fits.",
                 "mark": ["rhoda"], "set": {"sheet": {"rows": 4, "gap": 4}}},
                {"say": "Yesterday, a helper put a new kind on the shelf. Nobody told Rhoda.",
                 "mark": ["wall"]},
                {"say": "So you put a lock on the shelf. Only the kinds on your list have a place.",
                 "mark": ["wall"], "set": {"wall": {"lock": True}, "sheet": {"rows": 3, "gap": 0}}, "move": [["bs", "kill", 1700]],
                 "notes": [["left", "Donate: not allowed to extend Request", "danger"]]},
                {"say": "In the code, the shelf is a type that is sealed. But your friend from the next town has games too.",
                 "mark": ["wall"]},
            ],
        },
        {   # chapter 2, part 2: each branch is final, sealed or non-sealed
            "part": 1,
            "title": "One green place is open for the friend",
            "chips": ["`permits Book, PartnerItem`", "Choose a word for each branch", "Open only where you must"],
            "show": ["rhoda", "sheet", "lionel", "wall", "guest"],
            "set": {"wall": {"lock": True}},
            "beats": [
                {"say": "His games come in boxes that you never saw. If you lock them out, Lionel has nothing for tonight.",
                 "mark": ["guest"]},
                {"say": "So one place of the shelf gets a green frame. What your friend sends goes there, whatever it is.",
                 "mark": ["wall"], "set": {"wall": {"kinds": 4, "guest": True}}, "move": [["gs", "req", 900]]},
                {"say": "And the sheet gets one line for the green place. It is complete again.",
                 "mark": ["sheet"], "set": {"sheet": {"rows": 4, "hot": 4}}, "move": [["rs", "write", 600]]},
                {"say": "In the code, you say it for each branch. It is final, or sealed again, or open with the word non-sealed.",
                 "mark": ["wall"],
                 "notes": [["left", "partner city-archive", "sand"]]},
                {"say": "Behind the parcels stands a white box. It has no name at all.",
                 "mark": ["guest"]},
            ],
        },
        {   # chapter 3, part 3: a parent that is not abstract is a value too
            "part": 2,
            "title": "The white box is a game, and it is no kind of game",
            "chips": ["`sealed class Extension`", "The parent can be an object", "So make it abstract"],
            "show": ["rhoda", "sheet", "lionel", "wall", "plain"],
            "set": {"wall": {"lock": True}},
            "beats": [
                {"say": "Rhoda has a line for each place of the shelf. And still the sheet says that something is missing.",
                 "mark": ["sheet"], "set": {"sheet": {"rows": 4, "gap": 4}}},
                {"say": "It is the white box. Somebody made a game that is only a game, and not one of your kinds.",
                 "mark": ["plain"], "move": [["ps", "kill", 900]],
                 "notes": [["left", "new Extension(): no rule", "danger"]]},
                {"say": "You can give it a line of its own. But what does the line say?",
                 "mark": ["rhoda"]},
                {"say": "It is better that nobody can make such a box. In the code, the parent is then abstract, or an interface.",
                 "mark": ["plain"], "set": {"sheet": {"rows": 3, "gap": 0}},
                 "notes": [["right", "Extension is abstract", "mint"]]},
                {"say": "Lionel looks at the clock, and a van stops at the door.",
                 "mark": ["lionel"]},
            ],
        },
        {   # chapter 4, part 4: one package, or one module
            "part": 3,
            "title": "The list is good only in one house",
            "chips": ["`module-info.java`", "One house, one full list", "Keep the family together"],
            "show": ["rhoda", "sheet", "lionel", "wall", "van"],
            "set": {"wall": {"lock": True}},
            "beats": [
                {"say": "Your friend wants a place on your list, and he wants to keep the games at his house.",
                 "mark": ["van"]},
                {"say": "Rhoda says no. When he adds one at night, her sheet is old in the morning.",
                 "mark": ["rhoda"], "move": [["vs", "kill", 900]]},
                {"say": "In the code, the list and its kinds live in one package, or in one module. The compiler must see all of them at one time.",
                 "mark": ["wall"],
                 "notes": [["left", "in unnamed module cannot extend", "danger"]]},
                {"say": "So his games stay behind the green frame. Yours are small, and they stand in one room.",
                 "mark": ["wall"]},
                {"say": "Then a child gives back a game with a crack in it.",
                 "mark": ["lionel"]},
            ],
        },
        {   # chapter 5, part 5: a switch with no default finds the new subtype. The return
            "part": 4,
            "title": "No grey line at the end, so the sheet shows what is missing",
            "chips": ["`default -> 0` hides the problem", "A new kind: which code is old?", "Without default, you get a list"],
            "callout": ["next", "Rule", "Leave the default out, and let the compiler look."],
            "show": ["rhoda", "sheet", "lionel", "wall", "sick"],
            "set": {"wall": {"lock": True}},
            "beats": [
                {"say": "One old sheet has a grey line at the end: all the rest, zero days. And nobody looks at the broken game again.",
                 "mark": ["sheet"], "set": {"sheet": {"rows": 4, "other": True, "hot": 4}},
                 "notes": [["left", "reminder in 0 days", "danger"]]},
                {"say": "So you cut the grey line off. Now the place for repair is new, and the sheet shows an empty line.",
                 "mark": ["sheet"], "set": {"sheet": {"rows": 4, "other": False, "hot": 0, "gap": 4}, "wall": {"kinds": 4}},
                 "notes": [["right", "StatusSwitches.java:21 and :30", "sand"]]},
                {"say": "In the code, the compiler stops at each switch with a missing case. That is your list of work.",
                 "mark": ["rhoda"], "set": {"sheet": {"gap": 0}}},
                {"say": "Lionel gets the right card, and he is at the club before six.",
                 "mark": ["lionel"], "move": [["sl", "back", 500]]},
                {"say": "Where does a default of yours answer for something that you do not know?",
                 "mark": ["sheet"]},
            ],
        },
    ],
}
