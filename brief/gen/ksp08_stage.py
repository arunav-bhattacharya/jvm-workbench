"""The stage of lesson ksp-08: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/ksp-08.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your umbrella factory, with a small test room.
  The people      Phil, who tests the umbrellas, and Beth, who stands in the rain with one.
  The stake       Beth has one umbrella, and it must not have a hole.
  The search      the light is green and the name is right, and Beth is wet.
  The first fix   Phil looks at the light two times. It is still green.
  The turn        he compares the umbrella with a golden one, and then he stands in the rain with it.
  The return      it rains, and the hair of Beth is dry. Which test calls the code that your build wrote?

What each object is in code: the machine is the processor, an umbrella is a generated file, the test room is a compile in memory, the golden umbrella
is a golden file, standing in the rain is a call of the generated code, and the truck is the real build.
Each number in the text below is a number of the lesson text.

How code is said: KSP is "K S P", `null` is "null".

Phil is in the middle, the machine at the upper left, Beth at the lower left, the umbrella at the lower right, the golden one or the report at the upper right.
"""

# "req" is a new umbrella, "ping" is a look, "kill" is a bad umbrella

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric umbrella factory. A man tests umbrellas at a table in the middle. A machine is at the left side, "
           "a large open umbrella stands on a test stand at the right, and a woman waits in front.",
    "legend": [["a new umbrella", "req"], ["a look", "ping"], ["a bad umbrella", "kill"]],
    "view": {"wide": [-350, -206, 700, 454], "phone": [-170, -220, 340, 480]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
    },
    "things": {
        "machine": {"kind": "LabelMachine", "at": [-13, 0], "phone": [-8, 0], "name": "Machine", "opts": {"label": "ready"}},
        "phil": {"kind": "WorkTable", "at": [0, 0], "phone": [0, 0], "name": "Phil", "opts": {"shirt": "green", "skin": "mid", "hair": "#3b2a20", "glasses": True, "item": "papers"}},
        "beth": {"kind": "Person", "at": [0, -13], "phone": [0, -9], "name": "Beth", "opts": {"shirt": "orange", "skin": "light", "hair": "#a5632f", "face": "right"}},
        "umbrella": {"kind": "TestUmbrella", "at": [13, 0], "phone": [9, 0], "name": "Umbrella", "opts": {"label": "new"}},
        "gold": {"kind": "TestUmbrella", "at": [0, 13], "phone": [-1, 9], "name": "Golden one", "tag": "over", "opts": {"gold": True, "label": "gold"}},
        "report": {"kind": "NoteCard", "at": [0, 13], "phone": [-1, 10], "name": "The report", "tag": "over", "opts": {"title": "report", "rows": ["", "", ""], "blank": True}},
        "truck": {"kind": "Van", "at": [0, 13], "phone": [0, 8], "name": "Truck", "tag": "over", "opts": {"mat": "orange"}},
    },
    "links": {
        "mp": ["machine", "phil"],
        "bp": ["beth", "phil"],
        "pu": ["phil", "umbrella"],
        "pg": ["phil", "gold"],
        "pr": ["phil", "report"],
        "pt": ["phil", "truck"],
    },
    "steps": [
        {   # chapter 1, part 1: compile in memory
            "part": 0,
            "title": "Phil does not wait for rain, he makes his own",
            "chips": ["`bench.run(lamp, processors)`", "A compile in memory", "The first test is slow"],
            "show": ["machine", "phil", "beth", "umbrella", "report"],
            "beats": [
                {"say": "Beth walks to work in all weather, with an umbrella from your factory. Phil must know today if it is good.", "mark": ["beth"]},
                {"say": "He does not wait for rain. He builds a small test room, with one stand and a shower.",
                 "mark": ["umbrella"], "set": {"umbrella": {"rain": True}}, "move": [["mp", "req", 900], ["pu", "req", 2300]]},
                {"say": "In the code, a library compiles some lines of source code in memory, with your processor. It needs no project.",
                 "mark": ["phil"], "notes": [["left", "the first two: 3 s, the third: 0.3 s", "plain"]]},
                {"say": "It gives you a result, the messages, the new files, and the classes. So a test can call the new class.",
                 "mark": ["report"], "set": {"report": {"rows": ["result", "messages", "new files"]}}, "notes": [["right", "run.exitCode, run.generated", "mint"]]},
                {"say": "Which of them shows a hole?", "mark": ["phil"]},
            ],
        },
        {   # chapter 2, part 2: four checks
            "part": 1,
            "title": "The light is green, the name is right, and Beth is wet",
            "chips": ["`shade(null)` in the test", "Four checks, two find the bug", "A green test proves little"],
            "show": ["machine", "phil", "beth", "umbrella", "gold"],
            "beats": [
                {"say": "The light of the machine is green, and the umbrella has the correct name. Two checks pass.",
                 "mark": ["machine"], "notes": [["left", "exit code OK, the name is there: pass", "plain"]]},
                {"say": "But it has a hole. Phil sees it when he puts it next to a good one.",
                 "mark": ["umbrella", "gold"], "set": {"umbrella": {"hole": True}}, "move": [["pg", "ping", 1900], ["pu", "ping", 2900]]},
                {"say": "And Beth finds it in a different way: she stands under it in the shower.",
                 "mark": ["beth"], "set": {"umbrella": {"rain": True}}, "notes": [["right", "golden file and call: FAIL", "danger"]]},
                {"say": "In the code, a builder that lost a question mark is still correct Kotlin. Only the comparison and a real call find it.", "mark": ["phil"]},
                {"say": "So call it with difficult values, such as null. On a dry day, each umbrella is good.", "mark": ["umbrella"], "set": {"umbrella": {"rain": False}}},
            ],
        },
        {   # chapter 3, part 3: a golden file
            "part": 2,
            "title": "The golden umbrella finds each change, also a small one",
            "chips": ["`LampBuilder.kt.golden`", "A correct copy to compare with", "It also fails for one space"],
            "show": ["machine", "phil", "beth", "umbrella", "gold"],
            "beats": [
                {"say": "The good one stands in the test room, and nobody sells it. Phil compares each new umbrella with it, line for line.",
                 "mark": ["gold"], "move": [["pg", "ping", 3400], ["pu", "ping", 4600]]},
                {"say": "One day you move a button, and the test fails. The umbrella is good, and only different.",
                 "mark": ["umbrella"], "set": {"umbrella": {"color": "#e07060"}}, "notes": [["left", "one more space: FAILS at line 16", "danger"]]},
                {"say": "Phil looks at the difference. If you wanted it, he makes a new golden one.", "mark": ["phil"], "notes": [["right", "UPDATE_GOLDEN=true, then read the diff", "mint"]]},
                {"say": "In the code, the golden file tells you that something changed. The call tells you if it is important.", "mark": ["gold"]},
                {"say": "And what if the machine must say no?", "mark": ["machine"]},
            ],
        },
        {   # chapter 4, part 4: an error by file and line
            "part": 3,
            "title": "A stick with no cloth must get a clear no",
            "chips": ["`Message('e', \"Shape.kt\", 6)`", "The result, the text, the line", "The line that people forget"],
            "show": ["machine", "phil", "beth", "umbrella", "report"],
            "beats": [
                {"say": "Somebody puts a stick with no cloth into the machine. It must stop, and tell you why.",
                 "mark": ["machine"], "set": {"machine": {"label": "no", "off": True}}, "move": [["mp", "kill", 2200]]},
                {"say": "Phil checks three things: it stopped, the reason is right, and it names the correct shelf.",
                 "mark": ["report"], "set": {"report": {"rows": ["stopped", "no cloth", "shelf 6"]}}, "notes": [["right", "Shape.kt:6: Shape is an interface", "mint"]]},
                {"say": "Most people forget the shelf. Without it, you look through the full store.", "mark": ["beth"]},
                {"say": "In the code, check the exit code, the text, and the file with its line. An exception gives a different code, so you see that too.",
                 "mark": ["phil"], "notes": [["left", "an exception: INTERNAL_ERROR", "danger"]]},
                {"say": "Now all ten tests are green, and the telephone rings.", "mark": ["phil"]},
            ],
        },
        {   # chapter 5, part 5: the real build
            "part": 4,
            "title": "Ten green tests, and no umbrella in the shop",
            "chips": ["`GradleRunner.create()`", "Some bugs need a real build", "The services file is not tested"],
            "callout": ["next", "Rule", "Test the logic in memory. Test the services file, each option and each list of all classes with a real build."],
            "show": ["machine", "phil", "beth", "umbrella", "truck"],
            "beats": [
                {"say": "It is the shop: no umbrella came. The address on the truck had one wrong word.",
                 "mark": ["truck"], "move": [["pt", "kill", 1500]], "notes": [["left", "Provider ... BuilderProvider not found", "danger"]]},
                {"say": "The test room has no truck, so no test finds it.", "mark": ["umbrella"]},
                {"say": "In the code, the test gets the provider directly, and nobody reads the services file. A second build after an edit is not there too.",
                 "mark": ["phil"]},
                {"say": "So keep many quick tests in the room, and add a small number with the real truck.",
                 "mark": ["truck"], "move": [["pt", "req", 2300]], "notes": [["right", "many in memory, some with Gradle", "mint"]]},
                {"say": "And when a test is red, where does Phil look first?", "mark": ["phil"]},
            ],
        },
        {   # chapter 6, part 6: read the file first, and the return
            "part": 5,
            "title": "He picks up the umbrella before he opens the machine",
            "chips": ["`build/kctfork/`", "Read the generated file first", "logger.info shows nothing"],
            "show": ["machine", "phil", "beth", "umbrella", "report"],
            "set": {"umbrella": {"hole": True}, "report": {"title": "order", "rows": ["1 the file", "2 a log", "3 debug"]}},
            "beats": [
                {"say": "Not into the machine. He picks up the umbrella, and you can see the hole from the door.",
                 "mark": ["umbrella"], "move": [["pu", "ping", 1700]]},
                {"say": "In the code, read the generated file first. Then write a message from the processor, and use the debugger last.",
                 "mark": ["report"], "notes": [["left", "logger.warn, and not logger.info", "plain"]]},
                {"say": "Before he repairs the machine, he writes a test, and he looks at it fail. A test that never failed does not prove much.",
                 "mark": ["phil"], "notes": [["right", "red first, then repair", "mint"]]},
                {"say": "It rains. Beth stands under your umbrella, and her hair is dry.",
                 "mark": ["beth"], "set": {"umbrella": {"hole": False, "rain": True}}, "move": [["bp", "req", 600, "back"]]},
                {"say": "In your project, which test calls the code that the build wrote?", "mark": ["umbrella"]},
            ],
        },
    ],
}
