"""The stage of lesson boot-02: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/boot-02.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your fire station in a small town, with one fire engine.
  The people      Ross, who drives the engine, and Ivy, who leads the crew.
  The stake       a kitchen burns at the end of the town, and the engine stands in the station.
  The search      what does the crew do again at each alarm, and what can be ready before the bell?
  The first fix   a drill, and a plan of all that the crew did. But nobody opened the water in the drill.
  The turn        the drill uses real water, and it comes again for each new street plan.
  The return      the bell rings again, and the water reaches the kitchen in time. Which start in your build proves that the cache fits?

What each object is in code: an alarm is a start of the program, the engine from the factory is the archive of the JDK, the coats are your own
classes, the hooks are the AppCDS archive, the drill is the training run, the plan on the board is the AOT cache, and the street plan is the JAR.
Each number in the text below is a number of the lesson text.

The engine is in the middle, between the coats and the house. The plan of the crew is at the upper right.
"""

# "req" is the engine on its way, "mine" is the gear of the crew, "write" is a line in the plan, "kill" is a way that stops, "back" is water

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric fire station. A red fire engine stands in the middle. Coats and helmets are at the back, the leader of the crew stands in front, and a house with a fire is at the right.",
    "legend": [["the engine drives", "req"], ["the gear of the crew", "mine"], ["a line in the plan", "write"], ["a way that stops", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-190, -186], "phone": [0, -202]},
        "right": {"wide": [190, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "coats": {"kind": "CoatHooks", "at": [-13, 0], "phone": [-8, 0], "name": "Coats", "tag": "over", "opts": {"coats": 0}},
        "engine": {"kind": "FireEngine", "at": [0, 0], "phone": [0, 0], "name": "Ross's engine"},
        "fire": {"kind": "FireHouse", "at": [13, 0], "phone": [8, 0], "name": "Kitchen fire"},
        "ivy": {"kind": "Person", "at": [0, -13], "phone": [0, -8], "name": "Ivy", "opts": {"shirt": "blue", "skin": "deep", "hair": "#2a211b", "bun": True, "face": "right"}},
        "box": {"kind": "Parcel", "at": [0, 13], "phone": [0, 8], "name": "From the factory", "tag": "over"},
        "plan": {"kind": "Form", "at": [0, 13], "phone": [0, 8], "name": "Plan of the drill", "tag": "over", "opts": {"rows": [{}, {}, {}, {}]}},
        "street": {"kind": "StreetMap", "at": [0, 13], "phone": [0, 8], "name": "Street plan", "tag": "over"},
        "other": {"kind": "Car", "at": [0, 13], "phone": [0, 8], "name": "Other town", "tag": "over", "opts": {"mat": "blue"}},
    },
    "links": {
        "ce": ["coats", "engine"],
        "ef": ["engine", "fire"],
        "ie": ["ivy", "engine", {"variant": "dashed"}],
        "be": ["box", "engine"],
        "ep": ["engine", "plan"],
        "se": ["street", "engine", {"variant": "dashed"}],
        "oe": ["other", "engine", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: the archive of the JDK. The stake
            "part": 0,
            "title": "The engine comes packed from the factory, so one thing is ready",
            "chips": ["`classes.jsa` in the JDK", "1,500 classes come ready", "Static code still runs each time"],
            "show": ["coats", "engine", "fire", "ivy", "box"],
            "beats": [
                {"say": "It is night, and the bell rings in your fire station. A kitchen burns at the end of the town.",
                 "mark": ["fire"], "set": {"engine": {"lamp": True}}},
                {"say": "One thing is ready. The engine came from the factory with each hose in its place.",
                 "mark": ["engine", "box"], "move": [["be", "mine", 1200]],
                 "notes": [["left", "java -version: 383 of 383 from the archive", "mint"]]},
                {"say": "In the code, that is the archive of the JDK. The JVM does not look for these classes, and does not parse them.",
                 "voice": "In the code, that is the archive of the J D K. The JVM does not look for these classes, and does not parse them.",
                 "mark": ["box"]},
                {"say": "But Ross must still start the motor, at each alarm. That is your static code.",
                 "mark": ["engine"],
                 "notes": [["right", "static code: runs again at each start", "danger"]]},
                {"say": "And the coats of the crew lie in a box. Who hangs them up?",
                 "mark": ["coats"]},
            ],
        },
        {   # chapter 2, part 2: AppCDS puts your own classes in an archive
            "part": 1,
            "title": "After one drill, the coats of the crew hang ready too",
            "chips": ["`-XX:ArchiveClassesAtExit`", "Your own classes come ready too", "Only JAR files, in one order"],
            "show": ["coats", "engine", "fire", "ivy", "box"],
            "beats": [
                {"say": "Ivy does. She calls the crew to a drill, and she hangs up each coat that somebody used.",
                 "mark": ["ivy"], "set": {"coats": {"coats": 3}}, "move": [["ie", "write", 1500]]},
                {"say": "At the next alarm, nobody looks into a box.",
                 "mark": ["coats"], "move": [["ce", "mine", 600], ["ce", "mine", 1700]]},
                {"say": "In the code, the drill is a training run, and the hooks are a second archive. It is for your own classes, and its name is AppCDS.",
                 "voice": "In the code, the drill is a training run, and the hooks are a second archive. It is for your own classes, and its name is app C D S.",
                 "mark": ["coats"],
                 "notes": [["left", "JDK archive: 857 of 883 classes", "danger"], ["right", "AppCDS: 813 of 814 classes", "mint"]]},
                {"say": "You changed no code for this. You only ran the program one more time.",
                 "mark": ["engine"]},
                {"say": "The crew leaves sooner. But in the engine, each one still asks: what do I do first?",
                 "mark": ["engine"], "move": [["ef", "req", 700]]},
            ],
        },
        {   # chapter 3, part 3: the AOT cache: training, assembly, production
            "part": 2,
            "title": "After the drill, Ivy writes one plan for the full crew",
            "chips": ["`-XX:AOTCacheOutput=app.aot`", "It also keeps links and lambdas", "Only what the drill did is in it"],
            "show": ["coats", "engine", "fire", "ivy", "plan"],
            "set": {"coats": {"coats": 3}},
            "beats": [
                {"say": "So Ivy takes notes in the drill: who goes where, and who hands what to whom.",
                 "mark": ["ivy"], "move": [["ie", "write", 1300], ["ie", "write", 2600]]},
                {"say": "When the crew is in bed, she makes one plan from her notes. At the next alarm, it hangs on the wall.",
                 "mark": ["plan"], "set": {"plan": {"rows": [{"mark": "ok"}, {"mark": "ok"}, {"mark": "ok"}]}}, "move": [["ep", "write", 800]]},
                {"say": "In the code, the plan is the AOT cache. It keeps classes that are already linked, and the lambdas too.",
                 "voice": "In the code, the plan is the A O T cache. It keeps classes that are already linked, and the lambdas too.",
                 "mark": ["plan"],
                 "notes": [["left", "AOT cache: 945 of 945 classes", "mint"]]},
                {"say": "The drill, the notes, the alarm: that is training, assembly and production.",
                 "mark": ["engine"]},
                {"say": "The engine arrives early. And then the crew stands in front of the fire, and no water comes.",
                 "mark": ["fire"], "move": [["ef", "req", 300]]},
            ],
        },
        {   # chapter 4, part 4: train with real work. The turn
            "part": 3,
            "title": "The drill had no water, so the plan has no water",
            "chips": ["The requests of the training", "The cache knows only these", "A drill with no request"],
            "callout": ["next", "Rule", "Send the requests of your users in the training, and not only a start and a stop."],
            "show": ["coats", "engine", "fire", "ivy", "plan"],
            "set": {"coats": {"coats": 3}, "plan": {"rows": [{"mark": "ok"}, {"mark": "ok"}, {"mark": "ok"}]}},
            "beats": [
                {"say": "In the drill, they sat down in the engine, and got out again. Nobody opened the water.",
                 "mark": ["engine"]},
                {"say": "The plan knows only what the drill did. In the code, this is a training with a start and a stop, and no request.",
                 "mark": ["plan"],
                 "notes": [["left", "only a start: 1 to 6 ms shorter", "danger"]]},
                {"say": "So the next drill has real hoses and real water, in an old house outside the town.",
                 "mark": ["engine"], "set": {"engine": {"water": True, "lamp": True}, "plan": {"rows": [{"mark": "ok"}, {"mark": "ok"}, {"mark": "ok"}, {"mark": "ok"}]}}, "move": [["ep", "write", 1800]],
                 "notes": [["right", "with requests: 18 to 39 ms shorter", "mint"]]},
                {"say": "In your service, use a test system for it, and not the real database.",
                 "mark": ["ivy"]},
                {"say": "Now the plan has all of it. Then the town closes a bridge.",
                 "mark": ["plan"]},
            ],
        },
        {   # chapter 5, part 5: a new JAR needs a new cache
            "part": 4,
            "title": "The new street plan looks like the old one, so Ivy keeps the old",
            "chips": ["Size and time of the JAR", "Both equal: the old code runs", "No warning at all"],
            "show": ["coats", "engine", "fire", "ivy", "street"],
            "set": {"coats": {"coats": 3}, "engine": {"water": True}},
            "beats": [
                {"say": "The town prints a new street plan. It has the same size and the same date on its cover.",
                 "mark": ["street"]},
                {"say": "Ivy looks at the cover only. She sees no difference, and the old plan stays on the wall.",
                 "mark": ["ivy"], "move": [["se", "write", 1500]]},
                {"say": "So Ross drives to the closed bridge, with the lamp on, very fast.",
                 "mark": ["engine"], "set": {"engine": {"lamp": True, "water": True}, "street": {"closed": True}}, "move": [["ef", "kill", 700]],
                 "notes": [["left", "same size and time: version ONE runs", "danger"]]},
                {"say": "In the code, the street plan is your JAR. The JVM compares its size and its time, and then it runs your old code.",
                 "voice": "In the code, the street plan is your jar. The JVM compares its size and its time, and then it runs your old code.",
                 "mark": ["street"]},
                {"say": "With a different cover, the JVM refuses the cache. That is slow, but it is correct.",
                 "mark": ["street"],
                 "notes": [["right", "another size: 0 classes from the cache", "sand"]]},
            ],
        },
        {   # chapter 6, part 6: a cache fits one JDK and one set of flags. The return
            "part": 5,
            "title": "The plan fits one engine, and Ivy proves it before an alarm",
            "chips": ["`-XX:AOTMode=on` in the build", "The cache fits, or nothing fits", "Only a short warning"],
            "show": ["coats", "engine", "fire", "ivy", "other"],
            "set": {"coats": {"coats": 3}, "engine": {"water": True}},
            "beats": [
                {"say": "From now on, each new street plan gets a new drill. Then the next town wants to copy your plan.",
                 "mark": ["other"], "move": [["oe", "write", 2600]]},
                {"say": "Their engine is different, and no line fits. In the code, a cache needs the same JDK, the same collector and the same class path.",
                 "voice": "Their engine is different, and no line fits. In the code, a cache needs the same J D K, the same collector and the same class path.",
                 "mark": ["other"],
                 "notes": [["left", "the same setup: 945 classes", "mint"], ["right", "another collector, ZGC: 0 classes", "danger"]]},
                {"say": "So Ivy starts the engine one time with each new plan, before it goes on the wall.",
                 "mark": ["ivy"]},
                {"say": "The bell rings again. This time, the water comes before the fire reaches the roof.",
                 "mark": ["fire"], "set": {"engine": {"lamp": True, "water": True}, "fire": {"fire": False, "name": "Kitchen"}}, "move": [["ef", "back", 900], ["ef", "back", 1900]]},
                {"say": "Which start in your build proves that your cache fits?",
                 "mark": ["engine"]},
            ],
        },
    ],
}
