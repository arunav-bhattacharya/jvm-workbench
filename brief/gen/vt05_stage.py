"""The stage of lesson vt-05: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/vt05.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       the base of a mountain rescue team, on a winter night.
  The people      Elsa, who leads the team; Anton, who climbs; Nell, who makes the calls; Gus, a hiker who is lost in the snow.
  The stake       Anton climbs alone through a storm, for a flight that cannot start, and Gus gets cold.
  The search      one bad answer makes the other job useless. Who calls Anton back?
  The first fix   Elsa crosses out his name at the moment of the call. The board is clear, and Anton is still on the path.
  The turn        the base stays open until each name is back at the door, and the first bad news calls everyone home.
  The return      the next morning, the helicopter flies, and Gus has a blanket and hot tea. Who waits for each task in your code?

What each object is in code: Elsa is the caller, Anton and Nell are two subtasks, the board is the scope, the radio call is an interrupt,
the rules of the search are a joiner, and the mission card is a scoped value.
Each number in the text below is a number of the lesson text.

How code is said: `StructuredTaskScope` is "structured task scope", `ThreadLocal` is "thread local", JDK is "J D K".

Elsa is in the middle. Anton is on the mountain at the upper left, Nell is at her desk at the upper right, and Gus is in front.
"""

# "req" is a job that starts, "kill" is bad news, "ping" is the radio call that stops a job, "write" is a good answer or a name

ELSA = {"shirt": "green", "skin": "light", "hair": "#e0b04a", "bun": True, "face": "left"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric mountain rescue base. A woman stands in the middle. A climber is on a snowy mountain, and a man makes calls at a desk. "
           "A hiker sits in the snow.",
    "legend": [["a job starts", "req"], ["bad news", "kill"], ["a radio call: come back", "ping"], ["a good answer", "write"]],
    "view": {"wide": [-350, -212, 700, 444], "phone": [-170, -230, 340, 452]},
    "slots": {
        "left": {"wide": [-196, -192], "phone": [0, -212]},
        "right": {"wide": [196, -192], "phone": [0, -181]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "anton": {"kind": "Mountain", "at": [-13, 0], "phone": [-8, 0], "name": "Anton", "tag": "over", "opts": {"climber": "top", "storm": True}},
        "elsa": {"kind": "Person", "at": [0, 0], "phone": [0, 0], "name": "Elsa", "opts": ELSA},
        "nell": {"kind": "ServiceDesk", "at": [0, 13], "phone": [0, 8], "name": "Nell",
                 "opts": {"sign": "weather", "shirt": "purple", "skin": "deep", "hair": "#2a211b", "bun": True}},
        "gus": {"kind": "SnowSeat", "at": [13, 0], "phone": [8, 0], "name": "Gus"},
        "copter": {"kind": "Helicopter", "at": [0, -13], "phone": [1, -9], "name": "Helicopter"},
        "board": {"kind": "WallBoard", "at": [0, -13], "phone": [1, -9], "name": "Board", "opts": {"rows": ["Anton", "Nell"]}},
        "card": {"kind": "RideCard", "at": [0, 13], "phone": [0, 8], "name": "Mission card", "tag": "over", "opts": {"name": "Gus"}},
    },
    "links": {
        "ea": ["elsa", "anton"], "en": ["elsa", "nell"],
        "eg": ["elsa", "gus", {"variant": "dashed"}],
        "eh": ["elsa", "copter", {"variant": "dashed"}],
        "eb": ["elsa", "board"],
        "ec": ["card", "elsa", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: the executor fan-out
            "part": 0,
            "title": "The flight is off, and Anton still climbs through the storm",
            "chips": ["`perTask.submit(...)` two times", "Two tasks, and nobody stops one", "A call that nobody needs"],
            "show": ["anton", "elsa", "nell", "gus", "copter"],
            "set": {"anton": {"storm": False, "climber": "low", "flag": True}},
            "beats": [
                {"say": "It is a winter night at a mountain rescue base. Gus, a hiker, sits in the snow, and Elsa wants to send the helicopter.",
                 "mark": ["gus", "elsa"]},
                {"say": "It needs two checks. Anton climbs to the landing place, and Nell asks for the weather.",
                 "mark": ["anton", "nell"], "move": [["ea", "req", 2300], ["en", "req", 4500]]},
                {"say": "Nell is fast, and she has bad news: a storm, no flight. But Anton still climbs.",
                 "mark": ["nell"], "set": {"nell": {"sign": "storm!", "bad": True}, "anton": {"storm": True, "climber": "top"}},
                 "move": [["en", "kill", 900, "back"]],
                 "notes": [["left", "A waits: it failed after 2,029 ms", "danger"]]},
                {"say": "Elsa can wait for him, and Gus gets cold. Or she plans again, and forgets Anton.",
                 "mark": ["elsa"],
                 "notes": [["right", "B goes on: the other call runs", "danger"]]},
                {"say": "In the code, the checks are two tasks of an executor. One fails, and who stops the other?", "mark": ["anton"]},
            ],
        },
        {   # chapter 2, part 2: the scope
            "part": 1,
            "title": "The first bad news calls everyone home",
            "chips": ["`scope.fork(...)`, `scope.join()`", "The block ends after all of them", "A loop that never listens"],
            "show": ["anton", "elsa", "nell", "gus", "board"],
            "set": {"nell": {"sign": "storm!", "bad": True}},
            "beats": [
                {"say": "Nobody did. So Elsa hangs up a board with two names, and she makes a rule.",
                 "mark": ["board"], "move": [["eb", "write", 1500]]},
                {"say": "The first bad news calls everyone home by radio. And the base stays open until each name is back.",
                 "mark": ["elsa", "anton"], "move": [["en", "kill", 100, "back"], ["ea", "ping", 1700]], "set": {"anton": {"climber": "low"}}},
                {"say": "In the code, the board is a scope. Fork sends a person, join waits, and close ends when all are back.",
                 "mark": ["board"],
                 "notes": [["left", "the other task stopped early", "mint"], ["right", "join() threw after 123 ms", "mint"]]},
                {"say": "The radio is an interrupt, a request. A task hears it when it waits, or when it looks.",
                 "mark": ["anton"], "move": [["ea", "ping", 300]]},
                {"say": "Anton waits under a rock, so he hears it. But the board has two traps.", "mark": ["anton", "board"]},
            ],
        },
        {   # chapter 3, part 3: how to build it. The fix that fails
            "part": 2,
            "title": "Elsa crosses out a name, and Anton is still on the path",
            "chips": ["`executor.shutdownNow()`", "Keep the first failure only", "A future that is done too early"],
            "show": ["anton", "elsa", "nell", "gus", "board"],
            "set": {"nell": {"sign": "storm!", "bad": True}, "anton": {"climber": "low"}},
            "beats": [
                {"say": "First, Elsa calls Anton, and she crosses out his name at once. The board is clear, so she locks the door.",
                 "mark": ["board"], "set": {"board": {"rows": ["", "all back"]}}, "move": [["ea", "ping", 1000], ["eb", "write", 2700]]},
                {"say": "But Anton is still on the path with his ropes.",
                 "mark": ["anton"],
                 "notes": [["left", "JDK 21, cancel(true): close() after 0 ms", "danger"]]},
                {"say": "So she crosses out a name only when the person is at the door.",
                 "mark": ["elsa", "board"], "set": {"board": {"rows": ["Anton", ""]}},
                 "notes": [["right", "shutdownNow(): after 160 ms", "mint"]]},
                {"say": "Second, each person who comes back has bad news too. Only the first one is the cause, so she keeps that one.",
                 "mark": ["nell"], "move": [["en", "kill", 4300, "back"]]},
                {"say": "In the code, compare and set keeps the first failure. Must each team build its own board?",
                 "mark": ["board"]},
            ],
        },
        {   # chapter 4, part 4: StructuredTaskScope
            "part": 3,
            "title": "The rescue service prints a board, and still changes it",
            "chips": ["`StructuredTaskScope.open()`", "A preview API in JDK 25", "Old examples do not compile"],
            "show": ["anton", "elsa", "nell", "gus", "board"],
            "set": {"nell": {"sign": "storm!", "bad": True}, "anton": {"climber": "low"}, "board": {"rows": ["JDK 25", "!preview"]}},
            "beats": [
                {"say": "No. The rescue service prints such a board, with the same rules.",
                 "mark": ["board"], "move": [["eb", "write", 700]]},
                {"say": "It is strict, too. If Elsa asks for an answer before all are back, it says no.",
                 "mark": ["elsa"],
                 "notes": [["left", "IllegalStateException: join not called", "sand"]]},
                {"say": "But it is a test edition. The next ones have other words on them.",
                 "mark": ["board"],
                 "notes": [["right", "changes: JDK 26, JDK 27. Final: JDK 28", "violet"]]},
                {"say": "In the code, this is the structured task scope of the JDK, a preview. So keep it in one place.",
                 "voice": "In the code, this is the structured task scope of the J D K, a preview. So keep it in one place.",
                 "mark": ["board"]},
                {"say": "Anton is at the door now, and his name is off the board. Gus is still out there, so where is he?", "mark": ["gus"]},
            ],
        },
        {   # chapter 5, part 5: the joiners
            "part": 4,
            "title": "Two people search, and the first answer is enough",
            "chips": ["`Joiner.anySuccessful...`", "All, the first one, or a time limit", "Names that change in JDK 26"],
            "show": ["anton", "elsa", "nell", "gus", "board"],
            "set": {"anton": {"climber": "low"}, "board": {"rows": ["Anton", "Nell"]}, "nell": {"sign": "phones"}},
            "beats": [
                {"say": "Two people can find out. Anton follows the footprints in the snow, and Nell asks the telephone company.",
                 "mark": ["anton", "nell"], "move": [["ea", "req", 1900], ["en", "req", 4300]]},
                {"say": "This time, Elsa does not need the two answers. The first good one is enough, and then the other person comes home.",
                 "mark": ["elsa"]},
                {"say": "Nell has it first: Gus is at the old bridge. The radio calls Anton back.",
                 "mark": ["nell"], "set": {"nell": {"sign": "found"}}, "move": [["en", "write", 600, "back"], ["ea", "ping", 3100]],
                 "notes": [["left", "first success: 103 ms, not 2,007 ms", "mint"]]},
                {"say": "In the code, a joiner is the rule of the scope: all, or the first success. A time limit is one more argument.",
                 "mark": ["board"],
                 "notes": [["right", "timeout of 500 ms: threw after 502 ms", "sand"]]},
                {"say": "And how does each person know whom they look for?", "mark": ["gus"]},
            ],
        },
        {   # chapter 6, part 6: the scoped value, and the return
            "part": 5,
            "title": "Each mission has its own card, and Gus gets hot tea",
            "chips": ["`ScopedValue.where(...).run()`", "One value for one call", "An old value in a ThreadLocal"],
            "callout": ["next", "Rule", "Let no task live longer than the block that started it."],
            "show": ["anton", "elsa", "card", "gus", "copter"],
            "set": {"anton": {"climber": "low"}},
            "beats": [
                {"say": "One night, the name on the wall was Ann. It was old, and a team went to the wrong valley.",
                 "mark": ["elsa"],
                 "notes": [["left", "next task: ThreadLocal=ann", "danger"]]},
                {"say": "Now each mission has a card. Its team reads it, nobody can change it, and it ends with the mission.",
                 "mark": ["card"], "move": [["ec", "write", 1200]]},
                {"say": "In the code, the card is a scoped value. The forks of a scope read it, and other threads do not.",
                 "mark": ["card"],
                 "notes": [["right", "a fork in the scope reads order-42", "mint"]]},
                {"say": "In the morning, the storm is over. The helicopter flies, and Gus gets a blanket and hot tea.",
                 "mark": ["copter", "gus"], "set": {"copter": {"fly": True}, "gus": {"warm": True}, "anton": {"storm": False, "climber": False, "flag": True, "name": "Mountain"}},
                 "move": [["eh", "req", 1300]]},
                {"say": "In your code, who waits for each task that you start?", "mark": ["elsa"]},
            ],
        },
    ],
}
