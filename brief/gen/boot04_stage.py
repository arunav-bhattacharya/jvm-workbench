"""The stage of lesson boot-04: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/boot-04.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your coffee bar at a busy corner, with a magic camera from your grandfather.
  The people      Rosie, who makes the coffee, and Barney, who must be at work at eight.
  The stake       at seven, the machine is cold and the first coffee is slow. Barney is late for work.
  The search      why is the bar so quick at eleven, and so slow each morning?
  The first fix   you take a photo of the warm bar, to step into it the next day. The photo is black.
  The turn        before the click, Rosie ends each call. After the step into the photo, she calls again.
  The return      at seven, the bar is warm, and Barney is at work at eight. How often does your service start, and who waits for it?

What each object is in code: the bar is a JVM, the photo is a checkpoint, the step into it is a restore, a call is an open connection,
the paper with the rule is the hook, the apron of Rosie is a field, and a ticket number is an id that the service makes.
Each number in the text below is a number of the lesson text.

Rosie is in the middle, between the camera and Barney. The coffee machine is at the upper right, and the thing of the chapter is in front.
"""

# "req" is an order, "back" is a coffee, "mine" is the bar that goes into a photo or out of it, "ping" is a telephone call, "kill" is a thing that fails

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee bar. A woman stands behind a counter, with a large red coffee machine at the back. An old camera on three legs points at her, and a man waits in front.",
    "legend": [["a coffee", "back"], ["into the photo or out of it", "mine"], ["a telephone call", "ping"], ["a thing that fails", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-190, -186], "phone": [0, -202]},
        "right": {"wide": [190, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "camera": {"kind": "OldCamera", "at": [-13, 0], "phone": [-8, 0], "name": "Magic camera", "tag": "over"},
        "rosie": {"kind": "ServiceDesk", "at": [0, 0], "phone": [0, 0], "name": "Rosie", "opts": {"sign": "coffee", "shirt": "purple", "skin": "light", "hair": "#8a4b2a", "bun": True, "face": "left"}},
        "barney": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Barney", "opts": {"shirt": "blue", "skin": "deep", "hair": "#2a211b", "face": "left", "glasses": True}},
        "machine": {"kind": "CoffeeMachine", "at": [0, 13], "phone": [0, 8], "name": "Coffee machine", "tag": "over"},
        "clock": {"kind": "AlarmClock", "at": [0, -13], "phone": [0, -8], "name": "Seven in the morning"},
        "photo": {"kind": "BigPhoto", "at": [0, -13], "phone": [0, -8], "name": "Photo"},
        "phone": {"kind": "Telephone", "at": [0, -13], "phone": [0, -8], "name": "Milk shop", "opts": {"state": "up"}},
        "bin": {"kind": "Bin", "at": [0, -13], "phone": [0, -8], "name": "Waste bin"},
        "form": {"kind": "Form", "at": [0, -13], "phone": [0, -8], "name": "Your questions", "opts": {"rows": [{}, {}, {}, {}]}},
    },
    "links": {
        "cr": ["camera", "rosie"],
        "rb": ["rosie", "barney"],
        "rm": ["rosie", "machine"],
        "kr": ["clock", "rosie", {"variant": "dashed"}],
        "pr": ["photo", "rosie"],
        "hr": ["rosie", "phone"],
        "br": ["rosie", "bin", {"variant": "dashed"}],
        "fr": ["form", "rosie", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: a started JVM is still cold. The stake
            "part": 0,
            "title": "At seven the machine is cold, so the first coffee takes longer",
            "chips": ["The first calls in a new JVM", "The interpreter runs the code", "Each new JVM is cold again"],
            "show": ["rosie", "barney", "machine", "clock"],
            "beats": [
                {"say": "It is seven, and your coffee bar opens. Barney must be at work at eight.",
                 "mark": ["barney"], "move": [["rb", "req", 2300, "back"]]},
                {"say": "But the machine is cold, and Rosie reads each step from a card. The first coffee takes much too long.",
                 "mark": ["machine"],
                 "notes": [["left", "round 1: 14,001 us", "danger"]]},
                {"say": "At eleven, the machine is hot, and her hands know each step.",
                 "mark": ["rosie"], "set": {"machine": {"on": True, "cups": 2}}, "move": [["rb", "back", 1500], ["rb", "back", 2500]],
                 "notes": [["right", "round 10: 1,886 us", "mint"]]},
                {"say": "In the code, the card is the interpreter. The JIT compiler makes fast code later, for the methods with many calls.",
                 "voice": "In the code, the card is the interpreter. The jit compiler makes fast code later, for the methods with many calls.",
                 "mark": ["rosie"]},
                {"say": "Then you close the bar, and the next morning it is cold again. Barney is late each day.",
                 "mark": ["barney"], "set": {"machine": {"on": False, "cups": 0}}},
            ],
        },
        {   # chapter 2, part 2: CRaC saves a warm JVM to disk. The first fix
            "part": 1,
            "title": "You take a photo of the warm bar, to step into it the next day",
            "chips": ["`JDK.checkpoint`", "A restore goes on from there", "Only on Linux, with a special JDK"],
            "show": ["camera", "rosie", "barney", "machine"],
            "set": {"machine": {"on": True, "cups": 2}},
            "beats": [
                {"say": "Your grandfather left you a magic camera. You can step into its photos, and all is as it was at the click.",
                 "mark": ["camera"]},
                {"say": "So at eleven, with the machine hot, you press the button.",
                 "mark": ["rosie"], "add": ["photo"], "set": {"camera": {"flash": True}}, "move": [["cr", "mine", 900], ["pr", "mine", 2200, "back"]]},
                {"say": "In the code, the click is a checkpoint: the JVM writes its memory into a folder. The step into the photo is a restore.",
                 "mark": ["photo"], "set": {"camera": {"flash": False}},
                 "notes": [["left", "Spring Boot, normal start: 3,898 ms", "plain"], ["right", "restore: 38 ms", "mint"]]},
                {"say": "These times come from the project that makes the tool. Then you look at your own first photo.",
                 "mark": ["photo"]},
                {"say": "It is black.",
                 "mark": ["photo"], "set": {"photo": {"black": True}}},
            ],
        },
        {   # chapter 3, part 3: resources must let go before the checkpoint. The turn
            "part": 2,
            "title": "Rosie ends each call before the click, and calls again after it",
            "chips": ["`beforeCheckpoint`", "Close, take the photo, open again", "One open socket stops all of it"],
            "callout": ["next", "Rule", "Close each connection before the checkpoint, and open it again after the restore."],
            "show": ["camera", "rosie", "barney", "machine", "phone"],
            "set": {"machine": {"on": True, "cups": 2}},
            "beats": [
                {"say": "Rosie had the telephone in her hand. The milk shop was on the line, and it cannot be in your photo.",
                 "mark": ["phone"], "move": [["hr", "ping", 2200], ["hr", "kill", 4200]],
                 "notes": [["left", "checkpoint refused, still open: ...", "danger"]]},
                {"say": "So before the click, she takes no new order, and then she ends the call.",
                 "mark": ["rosie"], "set": {"phone": {"state": "down"}}},
                {"say": "After the step into the photo, the order turns around. She calls the milk shop first, and then she takes orders.",
                 "mark": ["phone"], "set": {"phone": {"state": "up"}}, "move": [["hr", "ping", 2600], ["rb", "req", 4600, "back"]],
                 "notes": [["right", "listener closes first, and opens last", "mint"]]},
                {"say": "In the code, a call is an open connection. Your resource has one method before the click, and one after it.",
                 "mark": ["rosie"]},
                {"say": "She writes this rule on a piece of paper.",
                 "mark": ["rosie"]},
            ],
        },
        {   # chapter 4, part 4: keep the hook in a field
            "part": 3,
            "title": "The paper goes into her apron, or the cleaner throws it away",
            "chips": ["`private final Resource hook`", "The field keeps the hook alive", "With no field, it never runs"],
            "show": ["camera", "rosie", "barney", "machine", "bin"],
            "set": {"machine": {"on": True, "cups": 2}},
            "beats": [
                {"say": "The paper lies on the counter, and nobody holds it. In the evening, the cleaner throws it away.",
                 "mark": ["bin"], "move": [["br", "kill", 3600]]},
                {"say": "The next click comes, and nobody ends the call. The photo is black again.",
                 "mark": ["camera"], "set": {"camera": {"flash": True}}, "move": [["cr", "mine", 600], ["cr", "kill", 2600]],
                 "notes": [["left", "after a collection: 1 of 2 hooks", "danger"]]},
                {"say": "In the code, the paper is your hook, and the cleaner is the garbage collector. The list holds the hook with a weak reference only.",
                 "mark": ["bin"], "set": {"camera": {"flash": False}}},
                {"say": "So Rosie puts the paper into her apron. The apron is a field of your own object.",
                 "mark": ["rosie"],
                 "notes": [["right", "the hook in a field: closed", "mint"]]},
                {"say": "Now the photo is good. You make ten bars from it.",
                 "mark": ["camera"], "set": {"camera": {"flash": True}}},
            ],
        },
        {   # chapter 5, part 5: each copy needs its own values
            "part": 4,
            "title": "All bars come from one photo, so each one gives ticket 42",
            "chips": ["An id or a `Random` in a copy", "All copies have the same memory", "Two events with one number"],
            "show": ["camera", "rosie", "barney", "machine", "photo"],
            "set": {"machine": {"on": True, "cups": 2}, "photo": {"n": 3}},
            "beats": [
                {"say": "The next morning, ten bars open at once, each one warm. And in each bar, Rosie thinks that the next ticket is 42.",
                 "voice": "The next morning, ten bars open at once, each one warm. And in each bar, Rosie thinks that the next ticket is forty-two.",
                 "mark": ["photo"], "move": [["pr", "mine", 700]]},
                {"say": "Barney goes to pay, and a stranger has the same number.",
                 "mark": ["barney"],
                 "notes": [["left", "copy 1, 2 and 3: event 0fb51b12-42", "danger"]]},
                {"say": "In the code, the copies have the same id, and even the same random numbers. All of it was in the memory.",
                 "mark": ["photo"]},
                {"say": "So each bar writes its own name in front of the number, at once after the step into the photo.",
                 "mark": ["rosie"],
                 "notes": [["right", "afterRestore: 12f72a77-42, 640ce690-42", "mint"]]},
                {"say": "It works. But is a magic camera the right tool for each shop?",
                 "mark": ["camera"]},
            ],
        },
        {   # chapter 6, part 6: choosing a start-up strategy. The return
            "part": 5,
            "title": "Ask who waits, and take the cheapest tool that is enough",
            "chips": ["Your own start-up time", "Measure first, then choose", "A costly tool for a small gain"],
            "show": ["camera", "rosie", "barney", "machine", "form"],
            "set": {"machine": {"on": True, "cups": 2}},
            "beats": [
                {"say": "The camera costs work. And each photo shows all, also the key of your safe.",
                 "mark": ["camera"],
                 "notes": [["left", "CRaC: Linux, and a folder with secrets", "sand"]]},
                {"say": "Many shops only need a good evening. They put the things ready, and the next start is much quicker.",
                 "mark": ["form"],
                 "notes": [["right", "AOT cache: 82 ms in place of 110", "mint"]]},
                {"say": "In the code, that is the AOT cache, and it changes no code. Try it first, and stop when it is enough.",
                 "voice": "In the code, that is the A O T cache, and it changes no code. Try it first, and stop when it is enough.",
                 "mark": ["form"], "set": {"form": {"rows": [{"mark": "ok"}, {}, {}, {}]}}},
                {"say": "But this bar must be warm at seven. Barney gets his coffee, and at eight he sits at his desk.",
                 "mark": ["barney"], "move": [["rb", "back", 2100]]},
                {"say": "How often does your service start, and who waits for it?",
                 "mark": ["rosie"]},
            ],
        },
    ],
}
