"""The stage of lesson ksp-02: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/ksp-02.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       a small town with black chimneys, before the first cold night.
  The people      Otis, the chimney sweep, and Mona, who sends him from her office. You wait in your cold house.
  The stake       no house can light a fire before the sweep was there.
  The search      nobody comes. One letter in the phone book is wrong, and then the words of the note are wrong.
  The first fix   a man who cleans all houses again, and writes each paper two times.
  The turn        the exact words, one paper for each house, and a clear message for a house with no chimney.
  The return      night, and smoke goes up from each roof. Which line finds your processor?

What each object is in code: Otis is the processor, Mona is the provider, the phone book is the services file, the note at a door is the annotation,
the paper for a house is a generated file, and a walk through the town is a round.
Each number in the text below is a number of the lesson text.

How code is said: KSP is "K S P", and a name of a class is said as words.

Otis is in the middle, Mona at the upper left, you at the lower left, the houses at the lower right, the phone book or the paper at the upper right.
"""

# "req" is the sweep on his way, "ping" is a call or a question, "kill" is a thing that goes wrong, "mine" is a paper

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric small town. A chimney sweep with a tall hat and a brush stands in the middle. A woman in an office is at the left side, "
           "and a row of three houses with chimneys is at the right.",
    "legend": [["the sweep goes", "req"], ["a call", "ping"], ["it goes wrong", "kill"], ["a paper", "mine"]],
    "view": {"wide": [-350, -206, 700, 444], "phone": [-170, -220, 340, 470]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
    },
    "things": {
        "mona": {"kind": "WorkTable", "at": [-13, 0], "phone": [-8, 0], "name": "Mona", "opts": {"shirt": "orange", "skin": "deep", "hair": "#2a211b", "bun": True, "item": "papers", "label": "office"}},
        "otis": {"kind": "SweepMan", "at": [0, 0], "phone": [0, 0], "name": "Otis", "opts": {"shirt": "green", "skin": "light", "hair": "#a5632f"}},
        "you": {"kind": "Person", "at": [0, -13], "phone": [0, -9], "name": "You", "opts": {"shirt": "blue", "skin": "mid", "hair": "#3b2a20", "face": "right"}},
        "town": {"kind": "RoofRow", "at": [13, 0], "phone": [7, 0], "name": "The town", "opts": {"soot": True}},
        "book": {"kind": "LogBook", "at": [0, 13], "phone": [0, 9], "name": "Phone book", "tag": "over", "opts": {"label": "phone", "lines": 1}},
        "paper": {"kind": "NoteCard", "at": [0, 13], "phone": [-1, 10], "name": "The note", "tag": "over", "opts": {"title": "note", "rows": ["Inventory", "", ""]}},
    },
    "links": {
        "mo": ["mona", "otis"],
        "yo": ["you", "otis"],
        "ot": ["otis", "town"],
        "ob": ["otis", "book"],
        "op": ["otis", "paper"],
    },
    "steps": [
        {   # chapter 1, part 1: provider, processor, services file
            "part": 0,
            "title": "The sweep, the office, and one line in the phone book",
            "chips": ["`SymbolProcessorProvider`", "A line of text finds it", "One wrong letter, and no one comes"],
            "show": ["mona", "otis", "you", "town", "book"],
            "beats": [
                {"say": "The first cold night comes, and all chimneys of your town are black. No house can light a fire before the sweep was there.",
                 "mark": ["town"]},
                {"say": "Otis is the sweep. Nobody calls him directly: Mona gives him his brush, and sends him.",
                 "mark": ["mona"], "move": [["mo", "req", 2400]]},
                {"say": "And you find Mona only with one line in the phone book. One wrong letter, and nobody comes.",
                 "mark": ["book"], "notes": [["left", "InventoryProcessorProvidr not found", "danger"]]},
                {"say": "In the code, Otis is the processor, Mona is the provider, and the phone book is the services file.",
                 "mark": ["otis"], "notes": [["right", "provider, processor, services file", "plain"]]},
                {"say": "Now he is on his way. To which houses?", "mark": ["you"]},
            ],
        },
        {   # chapter 2, part 2: the full name
            "part": 1,
            "title": "Otis asks for the exact words on the door",
            "chips": ["`getSymbolsWithAnnotation(…)`", "The full name, with the package", "A short name finds nothing"],
            "show": ["mona", "otis", "you", "town", "paper"],
            "beats": [
                {"say": "Each house that wants him has a note at the door. Mona tells him which words he must look for.",
                 "mark": ["paper"], "move": [["mo", "ping", 2600]]},
                {"say": "But she says only the last word. Otis finds no such note, and comes back: nothing to do.",
                 "mark": ["otis"], "move": [["ot", "req", 900], ["ot", "kill", 3000, "back"]], "notes": [["left", "asked for \"Inventory\": found 0", "danger"]]},
                {"say": "That is no error, so nobody looks for one. The town stays cold.", "mark": ["town"]},
                {"say": "With the full words, he finds each house that has the note.",
                 "mark": ["paper"], "set": {"paper": {"rows": ["workbench", "ksp …", "Inventory"]}}, "move": [["ot", "req", 900]], "notes": [["right", "the full name: found 2", "mint"]]},
                {"say": "In the code, ask for the annotation with its package. And what does Otis leave at each door?", "mark": ["otis"]},
            ],
        },
        {   # chapter 3, part 3: one file for each class
            "part": 2,
            "title": "One paper for each house, with its address on it",
            "chips": ["`createNewFile(Dependencies…)`", "One new file for each class", "A dollar sign at the wrong time"],
            "show": ["mona", "otis", "you", "town", "paper"],
            "set": {"paper": {"title": "paper", "rows": ["house one", "clean", ""], "color": "#b9dfb0", "name": "The paper"}},
            "beats": [
                {"say": "He cleans the chimney, and then he writes one paper for this house. Its address is on it.",
                 "mark": ["town"], "set": {"town": {"clean": 1}}, "move": [["ot", "req", 100], ["op", "mine", 3000]]},
                {"say": "The next house gets its own paper. If one house changes later, only one paper is old.",
                 "mark": ["paper"], "set": {"town": {"clean": 2}}, "move": [["op", "mine", 600]]},
                {"say": "In the code, create one new file for each class, and name the source file that it comes from.",
                 "mark": ["otis"], "notes": [["right", "Dependencies(aggregating = false, file)", "mint"]]},
                {"say": "The text is Kotlin, and Otis is Kotlin too. So a dollar sign for the new file needs a backslash.",
                 "mark": ["paper"], "notes": [["left", "\"$it=\\$$it\" writes name=$name", "plain"]]},
                {"say": "After the last door, can he go home?", "mark": ["you"]},
            ],
        },
        {   # chapter 4, part 4: rounds
            "part": 3,
            "title": "He walks again, and finds nothing new",
            "chips": ["`process(resolver)`, again", "A new file starts a new round", "The same file, written twice"],
            "show": ["mona", "otis", "you", "town", "paper"],
            "set": {"town": {"clean": 2}, "paper": {"title": "paper", "rows": ["walk 1:", "two", ""], "color": "#b9dfb0", "name": "The paper"}},
            "beats": [
                {"say": "Not yet. A new paper can be a new job, so after each walk with papers he walks again.",
                 "mark": ["otis"], "move": [["ot", "req", 2400]]},
                {"say": "On the second walk he finds nothing new, and he goes home.", "mark": ["paper"], "set": {"paper": {"rows": ["walk 2:", "none", ""]}},
                 "notes": [["right", "round 2: @Inventory on []", "mint"]]},
                {"say": "His cousin does not read the notes. He cleans all houses again, and writes the same paper a second time.",
                 "mark": ["town"], "move": [["ot", "kill", 2200], ["op", "kill", 4200]], "notes": [["left", "FileAlreadyExistsException", "danger"]]},
                {"say": "In the code, each walk is a round. Write each file one time, also when the round comes again.", "mark": ["otis"]},
                {"say": "And what about a house with no chimney?", "mark": ["you"]},
            ],
        },
        {   # chapter 5, part 5: an error with a place
            "part": 4,
            "title": "A house with no chimney gets a clear message",
            "chips": ["`logger.error(text, symbol)`", "The file, the line and the reason", "Twelve errors, and one cause"],
            "callout": ["tip", "Rule", "Read the line with the full path first. Correct only that one, and build again."],
            "show": ["mona", "otis", "you", "town", "paper"],
            "set": {"town": {"clean": 2}, "paper": {"title": "report", "rows": ["", "", ""], "color": "#f2a48a", "name": "The report"}},
            "beats": [
                {"say": "The last house has the note at its door, and no chimney. Otis can throw his brush away, but then nobody knows why.",
                 "mark": ["town"], "set": {"town": {"bad": 3}}},
                {"say": "He does it better. He writes the street, the house and the reason, and goes on to the next one.",
                 "mark": ["paper"], "set": {"paper": {"rows": ["street", "house 3", "no chimney"]}}, "move": [["op", "mine", 900]]},
                {"say": "In the code, report it with the logger, and give it the symbol. Then you see the file and the line.",
                 "mark": ["otis"], "notes": [["right", "Shape.kt:6: Shape is an interface", "mint"]]},
                {"say": "Many messages come after it, and they all come from the missing paper. Correct only the first one.",
                 "mark": ["paper"], "notes": [["left", "12 errors: Unresolved reference", "danger"]]},
                {"say": "One question is left: where does Otis live?", "mark": ["you"]},
            ],
        },
        {   # chapter 6, part 6: own module, and the return
            "part": 5,
            "title": "Otis does not live in a house that waits for him",
            "chips": ["`ksp(project(\":processor\"))`", "The processor is its own module", "A circle that cannot start"],
            "show": ["mona", "otis", "you", "town", "book"],
            "set": {"town": {"clean": 2}},
            "beats": [
                {"say": "Not in the house that he cleans. He comes out only when it is ready, and it is ready only after he came.",
                 "mark": ["town"], "move": [["ot", "kill", 1600, "back"], ["ot", "kill", 3600]], "notes": [["left", "Circular dependency between the tasks", "danger"]]},
                {"say": "So he has his own house, and somebody builds that one first.", "mark": ["otis"]},
                {"say": "In the code, the processor has its own module. Your app names it for the build only, so it is not in your program.",
                 "mark": ["mona"], "notes": [["right", "annotations, processor, app", "mint"]]},
                {"say": "It is night. Smoke goes up from each roof, and your feet are warm.", "mark": ["town", "you"], "set": {"town": {"smoke": True, "soot": False, "clean": 3}}},
                {"say": "In your build, which single line finds your processor?", "mark": ["book"]},
            ],
        },
    ],
}
