"""The stage of lesson flow-08: one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/flow-08.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your station at the foot of a volcano, with a village below it.
  The people      Erica, who reads the papers at her own speed; Vince, who opens the hatch and never misses a word.
  The stake       one strong signal, and the people of the village must run. A lost signal is a lost village.
  The search      where can a signal be lost? At a closed hatch, at a full shelf, at a slow clerk.
  The first fix   the sensor waits for a free place on the shelf. No paper falls, but the sensor stands still and feels nothing.
  The turn        you select the size of the shelf for the burst, and you test it with a small volcano and a clock that you move.
  The return      the mountain shakes, each signal comes, and the village runs in time. In your code, who removes the listener?

What each object is in code: the sensor is the library with a listener, the hatch is the registration, the shelf is the channel of `callbackFlow`,
Erica is the collector, Vince is the second coroutine (and later Turbine), the city clerk is a Reactor subscriber, the clock is virtual time.
Each number in the text below is a number of the lesson text.

How code is said: `callbackFlow` is "a callback flow", `collect` is "collect", `awaitClose` is "await close", `trySend` is "try send",
`Flux` is "a flux", `asFlux` is "as flux", `runTest` is "run test", `runCurrent` is "run current", Turbine is a name.

The volcano, the hatch and Erica stand on one line. The village is at the upper right. The lower left changes with the chapter.
"""

# "req" is a signal on its way, "ping" is a question, "kill" is a signal that is lost

VINCE = {"shirt": "orange", "skin": "deep", "hair": "#2a211b", "face": "right"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric volcano with a sensor on its side. A hatch with a shelf stands in the middle, and a woman reads papers at the right. "
           "The houses of a village stand behind.",
    "legend": [["a signal", "req"], ["a question", "ping"], ["a lost signal", "kill"]],
    "view": {"wide": [-350, -206, 700, 432], "phone": [-170, -220, 340, 448]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 206], "phone": [0, 212]},
    },
    "things": {
        "volcano": {"kind": "Volcano", "at": [-13, 0], "phone": [-8, 0], "name": "Sensor", "tag": "over"},
        "hatch": {"kind": "WallHatch", "at": [0, 0], "phone": [0, 0], "name": "Hatch", "opts": {"paper": True, "sign": "64"}},
        "erica": {"kind": "NoteReader", "at": [13, 0], "phone": [8, 0], "name": "Erica", "opts": {"papers": 1, "shirt": "pink", "skin": "light", "hair": "#8a4b2a", "bun": True}},
        "vince": {"kind": "Person", "at": [0, -13], "phone": [0, -8], "name": "Vince", "opts": VINCE},
        "city": {"kind": "ServiceDesk", "at": [0, -13], "phone": [0, -8], "name": "City office", "opts": {"sign": "CITY", "shirt": "green", "skin": "mid", "glasses": True, "face": "right"}},
        "clock": {"kind": "AlarmClock", "at": [0, -13], "phone": [0, -8], "name": "Your clock"},
        "village": {"kind": "Village", "at": [0, 13], "phone": [-1, 9], "name": "Village", "tag": "over"},
    },
    "links": {
        "vh": ["volcano", "hatch"], "he": ["hatch", "erica"], "ph": ["vince", "hatch"], "ch": ["hatch", "city"],
    },
    "steps": [
        {   # chapter 1, part 1: the registration comes after collect
            "part": 0,
            "title": "The first signal comes, and the hatch is still closed",
            "chips": ["`callbackFlow { }`", "A listener that comes later", "The first value, with no reader"],
            "show": ["volcano", "hatch", "erica", "vince", "village"],
            "set": {"hatch": {"shut": True}, "erica": {"papers": 0}},
            "beats": [
                {"say": "Your station watches a volcano, and a village sleeps below it. One strong signal, and the people must run.",
                 "mark": ["volcano", "village"], "set": {"volcano": {"smoke": 2}}},
                {"say": "A sensor calls when the ground shakes. Erica sits down to read, but Vince must first open the hatch.",
                 "mark": ["vince"], "set": {"volcano": {"signal": True}}},
                {"say": "The first signal comes too early, and it finds a closed hatch. Nobody reads it.",
                 "mark": ["hatch"], "move": [["vh", "kill", 600]], "notes": [["left", "fired with listeners=0", "danger"]]},
                {"say": "In the code, this is a callback flow. Erica is `collect`, and Vince is a second coroutine, which starts later.",
                 "voice": "In the code, this is a callback flow. Erica is collect, and Vince is a second coroutine, which starts later.",
                 "mark": ["erica", "vince"], "move": [["ph", "ping", 4200]]},
                {"say": "When Erica goes home, he closes the hatch: `awaitClose`. But how much can the shelf hold?",
                 "voice": "When Erica goes home, he closes the hatch: await close. But how much can the shelf hold?",
                 "mark": ["hatch"], "set": {"hatch": {"shut": False, "items": 2}}, "notes": [["right", "awaitClose removes the listener", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: the burst. The first fix that fails
            "part": 1,
            "title": "The sensor sends 200 signals, and 135 fall on the floor",
            "chips": ["`trySend(event)`", "A shelf with 64 places", "A failure that nobody reads"],
            "callout": ["next", "Rule", "Select the buffer for the burst, directly after the `callbackFlow`."],
            "show": ["volcano", "hatch", "erica", "vince", "village"],
            "beats": [
                {"say": "It holds 64 papers. One night the sensor was alone, and now it sends 200 old signals at once.",
                 "voice": "It holds sixty-four papers. One night the sensor was alone, and now it sends two hundred old signals at once.",
                 "mark": ["volcano"], "set": {"volcano": {"signal": True}, "hatch": {"items": 6}}, "move": [["vh", "req", 3300], ["vh", "req", 4100], ["vh", "req", 4900]]},
                {"say": "One goes to Erica, 64 go on the shelf, and 135 fall on the floor.",
                 "voice": "One goes to Erica, sixty-four go on the shelf, and a hundred and thirty-five fall on the floor.",
                 "mark": ["hatch"], "move": [["he", "req", 300], ["vh", "kill", 3300], ["vh", "kill", 4100]], "notes": [["left", "65 of 200 came through", "danger"]]},
                {"say": "So you tell the sensor to wait for a free place. No paper falls, but the sensor stands still and feels nothing.",
                 "mark": ["volcano"], "set": {"volcano": {"signal": False}}, "move": [["vh", "ping", 800, "back"]]},
                {"say": "In the code, the shelf is the channel, and `trySend` never waits. So select its size for the burst: 500 places.",
                 "voice": "In the code, the shelf is the channel, and try send never waits. So select its size for the burst: five hundred places.",
                 "mark": ["hatch"], "set": {"hatch": {"sign": "500"}, "volcano": {"signal": True}}, "notes": [["right", ".buffer(500): all 200 have a place", "mint"]]},
                {"say": "Then the city wants the signals too.", "mark": ["village"]},
            ],
        },
        {   # chapter 3, part 3: asFlux and the demand
            "part": 2,
            "title": "The clerk asks for two papers, and then the flow waits",
            "chips": ["`readings().asFlux()`", "A reader that asks for a number", "A slow reader holds the sensor"],
            "show": ["volcano", "hatch", "erica", "city", "village"],
            "set": {"hatch": {"items": 5, "sign": "500"}, "volcano": {"signal": True}},
            "beats": [
                {"say": "The city office has a rule. A clerk asks for a number of papers, and he gets no more.",
                 "mark": ["city"], "move": [["ch", "ping", 2600, "back"]]},
                {"say": "In the code, the office is Java, and you give it a `Flux`. He asks for two, and then the flow waits.",
                 "voice": "In the code, the office is Java, and you give it a flux. He asks for two, and then the flow waits.",
                 "mark": ["city"], "move": [["ch", "req", 3900], ["ch", "req", 4700]], "notes": [["left", "request(2): two items, and a wait", "plain"]]},
                {"say": "But the clerk is slow, and the sensor itself carries each paper to him. So it stands still again.",
                 "mark": ["volcano"], "set": {"volcano": {"signal": False}}},
                {"say": "Give that walk to a worker of your own. In the code, `asFlux` gets a dispatcher.",
                 "voice": "Give that walk to a worker of your own. In the code, as flux gets a dispatcher.",
                 "mark": ["hatch"], "set": {"volcano": {"signal": True}}, "notes": [["right", "asFlux(Dispatchers.IO)", "mint"]]},
                {"say": "Does this work when the mountain shakes? You cannot wait for that day.",
                 "mark": ["volcano"]},
            ],
        },
        {   # chapter 4, part 4: virtual time
            "part": 3,
            "title": "You move the clock to 100, and the signal does not come",
            "chips": ["`advanceTimeBy(100)`", "A clock that you move by hand", "It stops before the task"],
            "show": ["volcano", "hatch", "erica", "clock", "village"],
            "set": {"volcano": {"toy": True, "smoke": 0, "name": "Small volcano"}, "hatch": {"items": 0}, "erica": {"papers": 0}},
            "beats": [
                {"say": "So you build a small volcano on a table, with a clock that you move by hand. In the code, this is `runTest`.",
                 "voice": "So you build a small volcano on a table, with a clock that you move by hand. In the code, this is run test.",
                 "mark": ["volcano", "clock"]},
                {"say": "A signal is set for 100. You move the clock to 100, and nothing comes.",
                 "voice": "A signal is set for one hundred. You move the clock to one hundred, and nothing comes.",
                 "mark": ["clock"], "notes": [["left", "advanceTimeBy(100): tasks before 100", "danger"]]},
                {"say": "The clock stops just before that point. So you need one more call, `runCurrent`.",
                 "voice": "The clock stops just before that point. So you need one more call, run current.",
                 "mark": ["clock"], "set": {"volcano": {"signal": True}, "hatch": {"items": 1}}, "move": [["vh", "req", 3300]], "notes": [["right", "runCurrent(): the task at 100 runs", "mint"]]},
                {"say": "That call also repairs the first night. Vince opens the hatch, and only then you send the signal.",
                 "mark": ["hatch"], "move": [["vh", "req", 4400]]},
                {"say": "The test of a long night takes no real time. But who reads the papers?", "mark": ["erica"]},
            ],
        },
        {   # chapter 5, part 5: Turbine, and the return
            "part": 4,
            "title": "Vince reads each signal in the test, and Erica cannot",
            "chips": ["`readings().test { }`", "A reader that is never slow", "A green test, and lost values"],
            "show": ["volcano", "hatch", "erica", "vince", "village"],
            "set": {"volcano": {"toy": True, "smoke": 0, "signal": True}, "hatch": {"items": 6}},
            "beats": [
                {"say": "Vince reads in the test, and he never misses a word. In the code, he is Turbine.",
                 "mark": ["vince"], "move": [["ph", "req", 1500, "back"]]},
                {"say": "The test sends 500 signals, and he has them all. The test is green, and you go home.",
                 "voice": "The test sends five hundred signals, and he has them all. The test is green, and you go home.",
                 "mark": ["vince"], "move": [["ph", "req", 600, "back"], ["ph", "req", 1400, "back"]], "notes": [["left", "Turbine got 500 of 500", "plain"]]},
                {"say": "But Erica is slower, and with the same shelf she gets 65. His test did not show that.",
                 "voice": "But Erica is slower, and with the same shelf she gets sixty-five. His test did not show that.",
                 "mark": ["erica"], "move": [["he", "slow", 900]], "notes": [["right", "a standard collector got 65", "danger"]]},
                {"say": "So use Vince for the values and their order, and a slow reader for a full shelf.",
                 "mark": ["vince", "erica"]},
                {"say": "Then the mountain shakes, and the village runs in time. In your code, who removes the listener?",
                 "mark": ["village"], "set": {"volcano": {"toy": False, "smoke": 3, "signal": True}}, "move": [["vh", "req", 1200], ["he", "req", 2400]]},
            ],
        },
    ],
}
