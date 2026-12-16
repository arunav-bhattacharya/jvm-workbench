"""The stage of lesson ksp-04: one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/ksp-04.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your tea house, where each tin gets a label.
  The people      Agnes, who writes the labels, and Ken, who wants to sleep.
  The stake       Ken drinks only mint tea at night. Black tea keeps him awake.
  The search      Agnes writes each name into the same sentence, and for some names the label is wrong.
  The first fix   she corrects each wrong label by hand, and she must learn all the rules for names.
  The turn        a label machine knows the rules. She tells it what she wants, and not how it looks.
  The return      a clean label can be on the wrong tea, so somebody must taste it. Who tastes your generated code?

What each object is in code: a tin with its label is a generated file, the sentence with a hole is a text template, the machine is KotlinPoet, what
Agnes tells it are the specs, the holes are the placeholders, and the cup that somebody drinks is a test that compiles and calls the code.
Each number in the text below is a number of the lesson text.

How code is said: KSP is "K S P", KotlinPoet is "Kotlin Poet", `%T` is "T".

Agnes is in the middle, the order card at the upper left, Ken at the lower left, the machine at the upper right, the tins at the lower right.
"""

# "req" is a label, "mine" is an order for the machine, "kill" is a wrong label

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric tea house. A woman writes labels at a table in the middle. A card with an order is at the left side, a man waits in front, "
           "and two large tins with tea stand at the right.",
    "legend": [["a label", "req"], ["an order", "mine"], ["a wrong label", "kill"]],
    "view": {"wide": [-350, -206, 700, 444], "phone": [-170, -220, 340, 470]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
    },
    "things": {
        "order": {"kind": "NoteCard", "at": [-13, 0], "phone": [-8, 0], "name": "The order", "tag": "over", "opts": {"title": "label", "rows": ["This is", "____", "tea."]}},
        "agnes": {"kind": "WorkTable", "at": [0, 0], "phone": [0, 0], "name": "Agnes", "opts": {"shirt": "purple", "skin": "light", "hair": "#8d8d93", "bun": True, "item": "labels"}},
        "ken": {"kind": "Person", "at": [0, -13], "phone": [0, -9], "name": "Ken", "opts": {"shirt": "blue", "skin": "mid", "hair": "#2a211b", "face": "right"}},
        "tins": {"kind": "TeaTins", "at": [13, 0], "phone": [8, 0], "name": "Tea tins", "opts": {"labels": ["mint", ""]}},
        "machine": {"kind": "LabelMachine", "at": [0, 13], "phone": [-1, 9], "name": "Label machine", "opts": {"label": "mint"}},
    },
    "links": {
        "oa": ["order", "agnes"],
        "ka": ["ken", "agnes"],
        "at": ["agnes", "tins"],
        "am": ["agnes", "machine"],
    },
    "steps": [
        {   # chapter 1, part 1: a text template
            "part": 0,
            "title": "One sentence with a hole, and the wrong label for some teas",
            "chips": ["`appendLine(\"class ${name}…\")`", "Text with a hole for the name", "It breaks on ordinary classes"],
            "show": ["order", "agnes", "ken", "tins"],
            "beats": [
                {"say": "Ken cannot sleep, so at night he drinks only mint tea. In your tea house, Agnes writes the label for each tin.",
                 "mark": ["ken"]},
                {"say": "She has one sentence with a hole, and she writes the name into it. For simple names it works.",
                 "mark": ["order"], "move": [["oa", "req", 1400], ["at", "req", 3000]]},
                {"say": "Then come names with a mark, and names in a name. Their labels are wrong.",
                 "mark": ["tins"], "set": {"tins": {"labels": ["mint", "mi?t?"], "bad": 2}}, "move": [["at", "kill", 2200]], "notes": [["left", "the template: two classes of five compile", "danger"]]},
                {"say": "In the code, this is a text template. KSP says nothing, and the compiler finds the error later, in the new file.",
                 "voice": "In the code, this is a text template. K S P says nothing, and the compiler finds the error later, in the new file.",
                 "mark": ["agnes"], "notes": [["right", "Unresolved reference 'Box'.", "danger"]]},
                {"say": "Who knows all the rules for names?", "mark": ["agnes"]},
            ],
        },
        {   # chapter 2, part 2: specs
            "part": 1,
            "title": "Agnes tells a machine what she wants, and it writes the label",
            "chips": ["`FunSpec.builder(\"greet\")`", "One object for each piece", "More lines than a template"],
            "show": ["order", "agnes", "ken", "tins", "machine"],
            "set": {"order": {"title": "order", "rows": ["a label", "a name", "two lines"]}},
            "beats": [
                {"say": "A label machine knows them. So Agnes writes no text now: she tells it what must be on the label.",
                 "mark": ["machine"], "move": [["am", "mine", 2800]]},
                {"say": "The machine prints a clean label for each tea, also for the difficult ones.",
                 "mark": ["tins"], "set": {"tins": {"labels": ["mint", "black"]}}, "move": [["am", "req", 100, "back"], ["at", "req", 1300]], "notes": [["right", "the specs: all five compile", "mint"]]},
                {"say": "In the code, the machine is the library KotlinPoet. What she tells it are specs: one for each class, function and property.",
                 "voice": "In the code, the machine is the library Kotlin Poet. What she tells it are specs: one for each class, function and property.",
                 "mark": ["agnes"]},
                {"say": "It writes the imports too, and nobody asked for them.", "mark": ["machine"], "notes": [["left", "import movemate.Box", "mint"]]},
                {"say": "But how does it know what is a name, and what is only a text?", "mark": ["order"]},
            ],
        },
        {   # chapter 3, part 3: placeholders
            "part": 2,
            "title": "A hole for each type of word",
            "chips": ["`%T %N %S %L`", "Each value has its placeholder", "A dollar sign in plain text"],
            "show": ["order", "agnes", "ken", "tins", "machine"],
            "set": {"order": {"title": "holes", "rows": ["a type", "a name", "a text"]}, "tins": {"labels": ["mint", "black"]}},
            "beats": [
                {"say": "Her order has holes of different shapes: one for a type, one for a name, and one for a text.", "mark": ["order"]},
                {"say": "One day she put a price into the hole for plain text. The machine took the dollar sign for an order.",
                 "mark": ["machine"], "move": [["am", "kill", 2400]], "notes": [["left", "%L: $room with no protection", "danger"]]},
                {"say": "In the code, these holes are placeholders: T is for a type, N for a name, S for a text.",
                 "mark": ["agnes"], "notes": [["right", "%T a type, %N a name, %S a text", "mint"]]},
                {"say": "With the correct hole, the machine adds the quotes, the marks and the imports itself.", "mark": ["machine"], "move": [["am", "req", 900, "back"]]},
                {"say": "And who tells the machine what is in a tin?", "mark": ["tins"]},
            ],
        },
        {   # chapter 4, part 4: from symbols to a file
            "part": 3,
            "title": "From the papers of the tin to a label, in three calls",
            "chips": ["`param.type.toTypeName()`", "KSP symbols become names", "No source file on the label"],
            "show": ["order", "agnes", "ken", "tins", "machine"],
            "set": {"order": {"title": "papers", "rows": ["the tea", "the house", "the box"], "name": "The papers"}, "tins": {"labels": ["mint", "black"]}},
            "beats": [
                {"say": "Each tin comes with papers in a different language. Three short sentences translate them for the machine.",
                 "mark": ["order"], "move": [["oa", "mine", 1900], ["am", "mine", 3700]]},
                {"say": "In the code, two functions change a class and a type into names. The third one writes the file.",
                 "mark": ["agnes"], "notes": [["right", "toClassName, toTypeName, writeTo", "mint"]]},
                {"say": "Agnes also writes on each label from which box the tea came. If this box changes, she prints one new label.",
                 "mark": ["tins"]},
                {"say": "In the code, name the source file. If you forget it, the first build is good, and a later one is not.",
                 "mark": ["machine"], "notes": [["left", "addOriginatingKSFile(file)", "plain"]]},
                {"say": "Now each label is beautiful. Is it also true?", "mark": ["ken"]},
            ],
        },
        {   # chapter 5, part 5: what it does not check, and the return
            "part": 4,
            "title": "A clean label on the wrong tea, and Ken is awake",
            "chips": ["`return bulbs` in a String", "Correct letters, no check of sense", "A default value that is lost"],
            "callout": ["next", "Rule", "In each test, compare the text, compile the new file, and call it."],
            "show": ["order", "agnes", "ken", "tins", "machine"],
            "set": {"tins": {"labels": ["mint", "mint"]}, "order": {"title": "order", "rows": ["a label", "a name", "two lines"]}},
            "beats": [
                {"say": "Ken takes a tin with a clean label: mint. He drinks one cup, and he is awake until the morning.",
                 "mark": ["ken"], "move": [["ka", "kill", 1700, "back"]]},
                {"say": "It was black tea. The machine knows each letter, and it never drinks tea.", "mark": ["tins"], "set": {"tins": {"bad": 2}}},
                {"say": "In the code, KotlinPoet writes a clean function that cannot work, and says nothing. Only the compiler finds it.",
                 "voice": "In the code, Kotlin Poet writes a clean function that cannot work, and says nothing. Only the compiler finds it.",
                 "mark": ["machine"], "notes": [["left", "fun wrong(): kotlin.String = bulbs", "danger"]]},
                {"say": "So Agnes drinks one sip from each tin before she sells it. Tonight, Ken sleeps.",
                 "mark": ["agnes"], "set": {"tins": {"labels": ["mint", "black"], "bad": 0}}, "notes": [["right", "compare, compile, call", "mint"]]},
                {"say": "Which text with a dollar sign in it writes code in your project, and who tastes it?", "mark": ["order"]},
            ],
        },
    ],
}
