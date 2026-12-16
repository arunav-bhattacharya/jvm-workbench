"""The stage of lesson ksp-06: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/ksp-06.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your riding stable, on the evening before the horse show.
  The people      Megan, who writes the horse passports, and Elmer, who makes the name plates.
  The stake       a horse with no passport or no plate cannot go to the show.
  The search      Elmer looks for the new passport, and does not see it on the same walk.
  The first fix   Elmer walks before Megan, or after her. It makes no difference.
  The turn        they walk again, and a foal that must wait comes back on the next walk.
  The return      the show, and each horse has a plate. Who reads the file that your processor writes last?

What each object is in code: a walk is a round, Megan is the processor that writes receipts, Elmer is the processor that writes cards, the foal is a
class that needs a type from the same build, the waiting list is the list that `process` returns, and the end of the evening is `finish()`.
Each number in the text below is a number of the lesson text.

How code is said: KSP is "K S P", `finish()` is "finish".

Megan is in the middle, the stable at the lower right, Elmer at the upper left, you at the lower left, the waiting list at the upper right.
"""

# "req" is a passport, "mine" is a plate, "ping" is a look, "kill" is a thing made twice

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric riding stable. A woman writes passports at a table in the middle, and a man makes name plates at the left side. "
           "A stable with a horse and a foal is at the right, and a list hangs on a stand.",
    "legend": [["a passport", "req"], ["a name plate", "mine"], ["a look", "ping"], ["made twice", "kill"]],
    "view": {"wide": [-350, -206, 700, 444], "phone": [-170, -220, 340, 470]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
    },
    "things": {
        "elmer": {"kind": "WorkTable", "at": [-13, 0], "phone": [-8, 0], "name": "Elmer", "opts": {"shirt": "green", "skin": "light", "hair": "#8d8d93", "item": "labels"}},
        "megan": {"kind": "WorkTable", "at": [0, 0], "phone": [0, 0], "name": "Megan", "opts": {"shirt": "purple", "skin": "deep", "hair": "#2a211b", "bun": True, "item": "papers"}},
        "you": {"kind": "Person", "at": [0, -13], "phone": [0, -9], "name": "You", "opts": {"shirt": "blue", "skin": "mid", "hair": "#3b2a20", "face": "right"}},
        "stable": {"kind": "HorseStall", "at": [13, 0], "phone": [9, -1], "name": "The stable", "opts": {"foal": True}},
        "list": {"kind": "NoteCard", "at": [0, 13], "phone": [-1, 10], "name": "Walks", "tag": "over", "opts": {"title": "walk 1", "rows": ["", "", ""], "blank": True}},
    },
    "links": {
        "me": ["megan", "elmer"],
        "ym": ["you", "megan"],
        "ms": ["megan", "stable"],
        "ml": ["megan", "list"],
    },
    "steps": [
        {   # chapter 1, part 1: rounds
            "part": 0,
            "title": "Elmer sees the new passport only on the next walk",
            "chips": ["`process()`, round by round", "Written now, read one round later", "The order does not help"],
            "show": ["elmer", "megan", "you", "stable", "list"],
            "beats": [
                {"say": "Tomorrow is the horse show. Each horse needs a passport from Megan, and a name plate from Elmer.",
                 "mark": ["megan", "elmer"]},
                {"say": "They walk through your stable together. Megan writes the passport of Luna, and Elmer does not see it.",
                 "mark": ["megan"], "set": {"list": {"rows": ["passport", "Luna"]}, "stable": {"marks": ["ok", ""]}}, "move": [["ms", "req", 3400]], "notes": [["left", "round 1: wrote [LampReceipt]", "plain"]]},
                {"say": "He looks only at papers that were there when the walk started. On the second walk, he finds it and makes the plate.",
                 "mark": ["elmer"], "set": {"list": {"title": "walk 2", "rows": ["plate", "Luna"]}, "stable": {"names": ["Luna", ""]}}, "move": [["me", "req", 3800], ["me", "mine", 6000, "back"]],
                 "notes": [["right", "round 2: wrote cards for [LampReceipt]", "mint"]]},
                {"say": "In the code, a walk is a round. What one processor writes, all processors can read in the next round.", "mark": ["list"]},
                {"say": "So how many walks do they need?", "mark": ["you"]},
            ],
        },
        {   # chapter 2, part 2: the empty round
            "part": 1,
            "title": "The last walk finds nothing, and so it is the last",
            "chips": ["`finish()` after the last round", "An empty round stops KSP", "A Resolver from the round before"],
            "show": ["elmer", "megan", "you", "stable", "list"],
            "set": {"stable": {"names": ["Luna", ""], "marks": ["ok", ""]}, "list": {"title": "walk 3", "rows": ["one more"]}},
            "beats": [
                {"say": "Nobody knows it before. After each walk with a new paper, they walk again.", "mark": ["megan"], "move": [["ms", "ping", 2200]]},
                {"say": "Then comes a walk where nobody writes a thing. They stop, and you get your tea.",
                 "mark": ["list"], "set": {"list": {"title": "walk 4", "rows": ["nothing"]}}, "move": [["ms", "ping", 600]], "notes": [["right", "three classes, four rounds", "plain"]]},
                {"say": "In the code, KSP stops after a round with no new file, and calls `finish`.",
                 "voice": "In the code, K S P stops after a round with no new file, and calls finish.", "mark": ["megan"]},
                {"say": "Megan is the same person on each walk, so she counts them in her head. But each walk has a new list.",
                 "mark": ["megan"], "notes": [["left", "private var round: it keeps its value", "mint"]]},
                {"say": "Keep names in fields, and not the resolver. And now, the small one at the second door.", "mark": ["stable"]},
            ],
        },
        {   # chapter 3, part 3: deferral
            "part": 2,
            "title": "The foal waits for the passport of its mother",
            "chips": ["`return later`", "A class that waits one round", "A chain of classes that wait"],
            "show": ["elmer", "megan", "you", "stable", "list"],
            "set": {"stable": {"names": ["Luna", "Kid"]}, "list": {"title": "wait", "rows": [""], "name": "Waiting list", "color": "#a9c9ea"}},
            "beats": [
                {"say": "The passport of a foal needs the number of its mother. But Luna has no passport yet.", "mark": ["stable"], "move": [["ms", "ping", 500]]},
                {"say": "Megan does not guess a number. She writes the foal on her waiting list, and goes on.",
                 "mark": ["list"], "set": {"list": {"rows": ["Kid"]}, "stable": {"marks": ["", "wait"]}}, "move": [["ml", "ping", 2800]], "notes": [["left", "round 1: set aside [Van]", "plain"]]},
                {"say": "On the next walk, Luna has her passport, and the foal gets one too.",
                 "mark": ["stable"], "set": {"list": {"rows": [""]}, "stable": {"marks": ["ok", "ok"]}}, "move": [["ms", "req", 2200]], "notes": [["right", "round 2: wrote [VanReceipt]", "mint"]]},
                {"say": "In the code, ask if the class is valid. If not, return it, and KSP gives it to you again in the next round.",
                 "voice": "In the code, ask if the class is valid. If not, return it, and K S P gives it to you again in the next round.", "mark": ["megan"]},
                {"say": "Each link in such a chain costs one more round. And who else reads that list?", "mark": ["list"]},
            ],
        },
        {   # chapter 4, part 4: the class comes back to each processor
            "part": 3,
            "title": "The foal comes back to Elmer too, and he makes a second plate",
            "chips": ["`if (!carded.add(name)) …`", "One waiting list for everybody", "A file that is written twice"],
            "show": ["elmer", "megan", "you", "stable", "list"],
            "set": {"stable": {"names": ["Luna", "Kid"], "marks": ["ok", "wait"]}, "list": {"title": "wait", "rows": ["Kid"], "name": "Waiting list", "color": "#a9c9ea"}},
            "beats": [
                {"say": "Everybody does. One list hangs on the wall, so on the next walk the foal comes back to Elmer too.",
                 "mark": ["list"], "move": [["me", "ping", 3000]]},
                {"say": "He made its plate on the first walk. Elmer is a careful man, so he makes a second one.",
                 "mark": ["elmer"], "move": [["me", "kill", 2800, "back"], ["ms", "kill", 4200]]},
                {"say": "Two plates do not fit on one door, and everything stops.", "mark": ["stable"], "set": {"stable": {"marks": ["ok", "bad"]}}, "notes": [["left", "FileAlreadyExistsException", "danger"]]},
                {"say": "In the code, a class that one processor returns comes back to all of them. Remember the names, and write each file one time.",
                 "mark": ["elmer"], "notes": [["right", "a set of names: no second file", "mint"]]},
                {"say": "It is late now, and one name is still on the list.", "mark": ["list"]},
            ],
        },
        {   # chapter 5, part 5: report in finish
            "part": 4,
            "title": "One horse still waits, and nobody says it",
            "chips": ["`override fun finish()`", "Report each class that waits", "A green build with no file"],
            "callout": ["tip", "Do this", "Keep the last list in a field. In finish, log one error for each class that is still on it."],
            "show": ["elmer", "megan", "you", "stable", "list"],
            "set": {"stable": {"names": ["Luna", "Rex"], "marks": ["ok", "wait"], "foal": False}, "list": {"title": "wait", "rows": ["Rex"], "name": "Waiting list", "color": "#a9c9ea"}},
            "beats": [
                {"say": "Rex waits for a paper from a different stable, and nobody writes that paper.", "mark": ["stable"]},
                {"say": "The last walk ends. Megan and Elmer take their coats, the light goes out, and you think that all is good.",
                 "mark": ["you"], "notes": [["left", "BUILD SUCCESSFUL, and no file", "danger"]]},
                {"say": "In the code, KSP does not report the classes that still wait. The documentation says that it does.",
                 "voice": "In the code, K S P does not report the classes that still wait. The documentation says that it does.", "mark": ["megan"]},
                {"say": "So Megan reads her list to you before she locks the door. One name, and the reason.",
                 "mark": ["list"], "move": [["ym", "mine", 1000, "back"]], "notes": [["right", "TrailerReceipt was never written", "mint"]]},
                {"say": "Then, at home, she has an idea.", "mark": ["megan"]},
            ],
        },
        {   # chapter 6, part 6: after the last round, and the return
            "part": 5,
            "title": "A passport from the kitchen table, and no plate for it",
            "chips": ["`finish()` is for a report", "No round comes after it", "Late.kt has no card"],
            "show": ["elmer", "megan", "you", "stable", "list"],
            "set": {"stable": {"names": ["Luna", ""], "marks": ["ok", ""], "foal": False}, "list": {"title": "the end", "rows": ["no walk"], "name": "Walks"}},
            "beats": [
                {"say": "She writes one more passport at her kitchen table. It is good, and the horse has no plate.",
                 "mark": ["stable"], "move": [["ms", "req", 800]]},
                {"say": "Elmer was in bed, and no walk comes after the last one.", "mark": ["elmer"], "notes": [["left", "Late.kt from finish(): no card", "danger"]]},
                {"say": "In the code, the compiler compiles a file from `finish`, and no processor reads it.",
                 "voice": "In the code, the compiler compiles a file from finish, and no processor reads it.", "mark": ["megan"]},
                {"say": "And after an error, KSP does not call it. Repair the first error, and build again.",
                 "voice": "And after an error, K S P does not call it. Repair the first error, and build again.", "mark": ["list"], "notes": [["right", "after an error: onError()", "plain"]]},
                {"say": "Luna and her foal walk into the show, each with a plate. In your build, who reads the file that a processor writes last?",
                 "mark": ["stable"], "set": {"stable": {"names": ["Luna", "Kid"], "marks": ["ok", "ok"], "foal": True}}},
            ],
        },
    ],
}
