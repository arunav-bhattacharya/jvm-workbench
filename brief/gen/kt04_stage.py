"""The stage of lesson kt-04: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/kt-04.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your wedding office, with a large form on a clipboard, some days before the party of Daphne.
  The people      Daphne, the bride, and Barry, your new helper, who wants to do everything right.
  The stake       the hall has two hundred and fifty guests, and the kitchen lays five plates.
  The search      who changed the number? Barry wrote on the sheet for the flowers, and not on the main sheet.
  The first fix   a cover on only one sheet. It stops nothing.
  The turn        a cover on each sheet of the form. Now Barry must say the name of the sheet, and he sees his mistake.
  The return      the wedding starts, and each guest has a plate. Which section of your own form has no cover?

What each object is in code: the clipboard is the DSL, a sheet is a builder, the sheet in the hand is the receiver, the cover is the
`@DslMarker` annotation, the seal is the end of `buildList`, and the lady from the hotel is a Java caller.
Each number in the text below is a number of the lesson text.

How code is said: DSL is "D S L", `this` is "this" with the word "word" next to it, `Unit` is "unit".

The clipboard is in the middle. Barry is at the upper left, Daphne at the lower left, and the table at the lower right.
"""

# "mine" is a line that Barry writes, "req" is a finished sheet, "kill" is a line on the wrong sheet

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric wedding office. A large form on a clipboard stands in the middle, with a smaller sheet on top of it. "
           "A helper sits at a desk, a bride waits, and a long table with a cake is at the right side.",
    "legend": [["a line that he writes", "mine"], ["a finished sheet", "req"], ["a line on the wrong sheet", "kill"]],
    "view": {"wide": [-350, -206, 700, 440], "phone": [-170, -220, 340, 464]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
    },
    "things": {
        "barry": {"kind": "ServiceDesk", "at": [-13, 0], "phone": [-8, 0], "name": "Barry", "opts": {"sign": "office", "shirt": "green", "skin": "deep", "hair": "#2a211b"}},
        "form": {"kind": "ClipForm", "at": [0, 0], "phone": [0, 0], "name": "The form", "opts": {"main": ["Daphne", "May", ""]}},
        "bride": {"kind": "Person", "at": [0, -13], "phone": [0, -9], "name": "Daphne", "opts": {"shirt": "#f5f1ea", "skin": "mid", "hair": "#5b3a24", "bun": True, "face": "right"}},
        "parcel": {"kind": "Parcel", "at": [0, 13], "phone": [0, 8], "name": "Parcel", "tag": "over", "opts": {"label": "P-19"}},
        "lady": {"kind": "Visitor", "at": [0, 13], "phone": [0, 8], "name": "Hotel lady", "tag": "over", "opts": {"shirt": "blue", "skin": "light", "hair": "#a5632f", "cap": "#7a5fc0", "face": "left"}},
        "table": {"kind": "WeddingTable", "at": [13, 0], "phone": [7, 1], "name": "The table", "opts": {"plates": 8}},
    },
    "links": {
        "bf": ["barry", "form"],
        "fd": ["form", "bride"],
        "fp": ["form", "parcel"],
        "lf": ["lady", "form"],
        "ft": ["form", "table"],
    },
    "steps": [
        {   # chapter 1, part 1: a lambda with a receiver
            "part": 0,
            "title": "Barry writes a name, and nobody asks on which sheet",
            "chips": ["`block: StringBuilder.() -> Unit`", "The lambda runs in an object", "A name with no object"],
            "show": ["barry", "form", "bride", "table"],
            "beats": [
                {"say": "Daphne marries on Saturday, and you plan her party. All of it is on one large form, on a clipboard.",
                 "mark": ["bride"]},
                {"say": "You give Barry, your new helper, the sheet for the flowers. He writes: roses, white.",
                 "mark": ["barry"], "set": {"form": {"head": "flowers", "top": ["roses", "white"]}}, "move": [["bf", "mine", 2800]]},
                {"say": "He does not write on which sheet. He has it in his hand.", "mark": ["form"]},
                {"say": "In the code, the sheet in his hand is the receiver. In the braces of the lambda, it is the word `this`, and you can leave it out.",
                 "voice": "In the code, the sheet in his hand is the receiver. In the braces of the lambda, it is the word this, and you can leave it out.",
                 "mark": ["form"], "notes": [["left", "the JVM sees a Function1: one parameter", "plain"]]},
                {"say": "That is comfortable. But who gives him the sheet, and who checks it?", "mark": ["barry"]},
            ],
        },
        {   # chapter 2, part 2: builder and entry function
            "part": 1,
            "title": "Each thing is light enough, and the parcel is too heavy",
            "chips": ["`parcel(\"P-17\") { ... }`", "Make, fill, then build()", "An error in the sum"],
            "show": ["barry", "form", "bride", "parcel"],
            "set": {"form": {"main": ["parcel", "", ""], "head": "things", "top": []}},
            "beats": [
                {"say": "You do both. You take an empty sheet, Barry fills it, and you make the order from it.",
                 "mark": ["form"], "move": [["bf", "mine", 2200], ["fp", "req", 4400]]},
                {"say": "Today it is a parcel with the menus. If one thing has a wrong weight, you stop him at that line.",
                 "mark": ["barry"], "set": {"form": {"top": ["menus", "900 g"]}}, "notes": [["left", "in the block: one value", "plain"]]},
                {"say": "But each thing can be right, and the parcel is too heavy all the same. You see that only at the end.",
                 "mark": ["parcel"], "set": {"form": {"top": ["menus 900", "1,400 g"]}}, "notes": [["right", "in build(): 2300 g, the limit is 2000 g", "danger"]]},
                {"say": "In the code, the sheet is a builder class, and you are the entry function. `build()` checks the sum.",
                 "voice": "In the code, the sheet is a builder class, and you are the entry function. The function build checks the sum.", "mark": ["form"]},
                {"say": "Then you go to lunch.", "mark": ["barry"]},
            ],
        },
        {   # chapter 3, part 3: the line that falls through
            "part": 2,
            "title": "Five roses, and now the table has five plates",
            "chips": ["`copies = 5` in `customer { }`", "The name goes to the outer form", "A wrong line that compiles"],
            "callout": ["warn", "Rule", "Put one marker annotation on each builder of the DSL, before somebody writes in the wrong block."],
            "show": ["barry", "form", "bride", "table"],
            "set": {"form": {"main": ["Daphne", "guests 250", ""], "head": "flowers", "top": ["roses", ""]}, "table": {"plates": 8}},
            "beats": [
                {"say": "Barry wants five roses. But the sheet for the flowers has no line for a number.", "mark": ["barry"]},
                {"say": "So he looks at the sheet below it. That sheet has such a line, and he writes his five there.",
                 "mark": ["form"], "move": [["bf", "kill", 1600]], "set": {"form": {"main": ["Daphne", "guests 5", ""], "bad": 1}},
                 "notes": [["left", "250 copies are now 5, with no error", "danger"]]},
                {"say": "It was the number of the guests. The kitchen lays five plates.",
                 "mark": ["table"], "move": [["ft", "kill", 900]], "set": {"table": {"plates": 5}}},
                {"say": "In the code, a name goes first to the nearest builder. If it is not there, Kotlin asks the outer one.",
                 "mark": ["form"]},
                {"say": "You put a cover on the sheet below. Now he must say its name first, and he sees his mistake.",
                 "mark": ["form"], "set": {"form": {"cover": True, "bad": -1}}, "notes": [["right", "@DslMarker: the line does not compile", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: where the marker works
            "part": 3,
            "title": "A cover on only one sheet stops nothing",
            "chips": ["`@FormDsl` on each builder", "Two markers hide the outer one", "One builder with no marker"],
            "show": ["barry", "form", "bride", "table"],
            "set": {"form": {"main": ["Daphne", "guests 250", ""], "head": "music", "top": ["band", ""], "cover": True}, "table": {"plates": 8}},
            "beats": [
                {"say": "Then the form gets a new sheet for the music. You forget the mark on it, and Barry makes his mistake again.",
                 "mark": ["form"], "move": [["bf", "kill", 4600]], "set": {"form": {"cover": False}}, "notes": [["left", "one marker: the wrong line compiles", "danger"]]},
                {"say": "The cover works only when the two sheets have the same mark.", "mark": ["form"], "set": {"form": {"cover": True}}},
                {"say": "So you buy paper with the mark already on it. Each new sheet has it from the start.",
                 "mark": ["barry"]},
                {"say": "In the code, this paper is a superclass with the marker, and all the builders extend it. On a function, the marker does nothing.",
                 "mark": ["form"], "notes": [["right", "a superclass: the marker is on all", "mint"]]},
                {"say": "And for a plain list of guests, do you need a form at all?", "mark": ["bride"]},
            ],
        },
        {   # chapter 5, part 5: buildList
            "part": 4,
            "title": "Daphne fills one list, and then it gets a seal",
            "chips": ["`buildList { add(...) }`", "Open in the block, closed after it", "A late line in a closed list"],
            "show": ["barry", "form", "bride", "table"],
            "set": {"form": {"main": ["guests", "", ""]}},
            "beats": [
                {"say": "No, because the shop sells ready lists. Daphne writes the names of her guests on one, and nobody disturbs her.",
                 "mark": ["bride"], "move": [["fd", "mine", 2600, "back"], ["fd", "mine", 4000, "back"]], "set": {"form": {"main": ["guests", "Aunt", "Uncle"]}}},
                {"say": "When she puts her pen down, you put a seal on the list. It is the same sheet, and you copy nothing.",
                 "mark": ["form"], "set": {"form": {"shut": True}}, "notes": [["right", "the same object: no copy", "mint"]]},
                {"say": "One hour later, she remembers a cousin. The seal says no.", "mark": ["bride"], "move": [["fd", "kill", 2200, "back"]],
                 "notes": [["left", "UnsupportedOperationException", "danger"]]},
                {"say": "In the code, `buildList` gives you an open list in the block, and closes it after the block. `buildMap` and `buildString` are ready too.",
                 "voice": "In the code, build list gives you an open list in the block, and closes it after the block. Build map and build string are ready too.",
                 "mark": ["form"]},
                {"say": "Then the hotel sends a lady.", "mark": ["bride"]},
            ],
        },
        {   # chapter 6, part 6: Java, and the return
            "part": 5,
            "title": "The lady from the hotel names each sheet",
            "chips": ["`return Unit.INSTANCE`", "Java names the builder", "A missing return value"],
            "show": ["barry", "form", "bride", "lady", "table"],
            "set": {"form": {"main": ["Daphne", "guests 250", ""], "head": "hotel", "top": []}},
            "beats": [
                {"say": "On each line, she writes the name of the sheet. At the end she gives a receipt back, also an empty one.",
                 "mark": ["lady"], "move": [["lf", "mine", 2600], ["lf", "mine", 4600]], "set": {"form": {"top": ["f: rooms", "f: keys"]}}},
                {"say": "In the code, she is Java. Her lambda names its parameter, and it must give back `Unit`.",
                 "voice": "In the code, she is Java. Her lambda names its parameter, and it must give back an object, the unit.",
                 "mark": ["lady"], "notes": [["left", "no return: bad return type in lambda", "danger"]]},
                {"say": "If she comes often, give her a second function, with a `Consumer`.",
                 "voice": "If she comes often, give her a second function, with a consumer.", "mark": ["form"], "notes": [["right", "parcelForJava: no return line", "mint"]]},
                {"say": "Saturday comes. Daphne walks into the hall, and each guest has a plate.", "mark": ["bride", "table"]},
                {"say": "In your own DSL, which block is in a different block? Write an outer name there, and look if it compiles.",
                 "voice": "In your own D S L, which block is in a different block? Write an outer name there, and look if it compiles.", "mark": ["form"]},
            ],
        },
    ],
}
