"""The stage of lesson rx-08: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/rx08.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your small radio station, on a winter evening with much snow.
  The people      Dennis, who speaks on the radio, Holly, who lost her dog, and Floyd, a farmer who listens.
  The stake       the dog is out in the snow, and the night comes.
  The search      how does the message reach each person who listens, also a person who comes late?
  The first fix   a recorded show. Each person hears it from the first word, and the dog is not there any more.
  The turn        one live show for all, and it repeats its last message for each new listener.
  The return      Holly holds her dog. In your code, who comes late, and what does that subscriber get?

What each object is in code: the record is a cold `Flux`, the live show is a hot `Flux`, the microphone is a sink, the radios are the
subscribers, a name tag on a cable is a `checkpoint`.
Each number in the text below is a number of the lesson text.

How code is said: `Flux` is "flux", `share` is a word, `replay` is a word, `StepVerifier` is "step verifier", `verify` is a word,
`checkpoint` is a word, `log` is a word.

Holly (or the callers), Dennis and Floyd's radio stand on one line. The town radio is at the upper right. The cables, the clock or the dog
are at the lower left.
"""

# "msg" is a message, "kill" is a message that is lost or refused, "ping" is a telephone call

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric radio station. A host with headphones sits at a desk with a microphone, between a woman and a radio. "
           "A second radio is at the back, and a board with cables is at the front.",
    "legend": [["a message", "msg"], ["a telephone call", "ping"], ["a message that is lost", "kill"]],
    "view": {"wide": [-350, -206, 700, 432], "phone": [-170, -220, 340, 448]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 206], "phone": [0, 212]},
    },
    "things": {
        "holly": {"kind": "Person", "at": [-13, 0], "phone": [-8, 0], "name": "Holly", "opts": {"shirt": "pink", "skin": "light", "hair": "#c98b45", "face": "right", "sad": True}},
        "callers": {"kind": "Crowd", "at": [-13, 0], "phone": [-8, 0], "name": "Callers"},
        "dennis": {"kind": "StudioDesk", "at": [0, 0], "phone": [0, 0], "name": "Dennis", "opts": {"shirt": "green", "skin": "deep", "hair": "#2a211b"}},
        "floyd": {"kind": "RadioSet", "at": [13, 0], "phone": [8, 0], "name": "Floyd's radio", "opts": {"on": False, "mat": {"top": "#a9c9ea", "side": "#5d8fc7"}}},
        "town": {"kind": "RadioSet", "at": [0, 13], "phone": [0, 9], "name": "Town radio", "opts": {"on": False}},
        "board": {"kind": "CableBoard", "at": [0, -13], "phone": [0, -8], "name": "Cables"},
        "clock": {"kind": "AlarmClock", "at": [0, -13], "phone": [0, -8], "name": "Studio clock"},
        "dog": {"kind": "Pet", "at": [0, -13], "phone": [0, -8], "name": "The dog"},
    },
    "links": {
        "hd": ["holly", "dennis"], "cd": ["callers", "dennis"], "df": ["dennis", "floyd"], "dt": ["dennis", "town"], "bd": ["board", "dennis"],
    },
    "steps": [
        {   # chapter 1, part 1: cold and hot. The first fix that fails
            "part": 0,
            "title": "Holly's dog is lost in the snow, and Dennis makes a show",
            "chips": ["`.share()`, `.replay(1)`", "One connection for all", "The work runs again for each one"],
            "show": ["holly", "dennis", "floyd", "town", "board"],
            "beats": [
                {"say": "Holly's dog is lost in the snow, and the night comes. She runs to your radio station, to Dennis.",
                 "mark": ["holly"], "move": [["hd", "msg", 2600]]},
                {"say": "He records it. Each person who presses play gets it from the first word, and the machine starts again for each one.",
                 "mark": ["dennis"], "set": {"dennis": {"record": True}, "town": {"on": True}}, "move": [["dt", "msg", 2400]], "notes": [["left", "cold: 2 subscribers, 2 connections", "danger"]]},
                {"say": "In the code, that is a cold `Flux`. But the dog runs on, and an old message does not help.",
                 "voice": "In the code, that is a cold flux. But the dog runs on, and an old message does not help.",
                 "mark": ["town"]},
                {"say": "So Dennis goes live: one show for everybody. With `share`, the `Flux` is hot, and it has one connection.",
                 "voice": "So Dennis goes live: one show for everybody. With share, the flux is hot, and it has one connection.",
                 "mark": ["dennis"], "set": {"dennis": {"record": False, "air": True}}, "move": [["dt", "msg", 900]], "notes": [["right", "share(): 1 connection", "mint"]]},
                {"say": "But Floyd, a farmer, switches on late.", "mark": ["floyd"], "set": {"floyd": {"on": True}}},
            ],
        },
        {   # chapter 2, part 2: a sink. The turn
            "part": 1,
            "title": "Dennis repeats the last message for each new listener",
            "chips": ["`Sinks.many().replay()`", "Your own code sends the values", "A message to an empty room"],
            "show": ["holly", "dennis", "floyd", "town", "board"],
            "set": {"dennis": {"air": True}, "town": {"on": True}},
            "beats": [
                {"say": "Dennis speaks into the microphone. In the code, the microphone is a sink: your own code sends the values.",
                 "mark": ["dennis"], "move": [["dt", "msg", 900]]},
                {"say": "When nobody is there, some sinks throw the words away. The result of the call tells you.",
                 
                 "mark": ["floyd"], "move": [["df", "kill", 2200]], "notes": [["left", "result 1: FAIL_ZERO_SUBSCRIBER", "danger"]]},
                {"say": "So Dennis selects a sink with `replay`. It keeps the last message, and it repeats it for each new listener.",
                 "voice": "So Dennis selects a sink with replay. It keeps the last message, and it repeats it for each new listener.",
                 "mark": ["dennis"], "notes": [["right", "replay(): a late one gets the last items", "mint"]]},
                {"say": "Floyd switches on, and he hears it at once: a brown dog with a red collar.",
                 "mark": ["floyd"], "set": {"floyd": {"on": True}}, "move": [["df", "msg", 900]]},
                {"say": "Then the telephones ring. Many people think that they saw the dog.", "mark": ["dennis"]},
            ],
        },
        {   # chapter 3, part 3: calls from many threads
            "part": 2,
            "title": "Eight callers speak at the same time, and nobody hears a word",
            "chips": ["`emitNext(x, busyLooping(d))`", "One thread at a time", "Lost items, and no error"],
            "callout": ["warn", "Careful", "Read the result of `tryEmitNext`, or the item can be lost in silence."],
            "show": ["callers", "dennis", "floyd", "town", "board"],
            "set": {"dennis": {"air": True}, "town": {"on": True}, "floyd": {"on": True}},
            "beats": [
                {"say": "Dennis opens all the lines. Eight people speak at the same time, and the radios make only noise.",
                 "mark": ["callers"], "set": {"dennis": {"noise": True, "sad": True}, "town": {"noise": True}, "floyd": {"noise": True}}, "move": [["cd", "ping", 900], ["cd", "ping", 1200], ["cd", "ping", 1500], ["cd", "ping", 1800]]},
                {"say": "In the code, two threads call the sink at the same moment, and it refuses one of them.",
                 "mark": ["dennis"], "move": [["cd", "kill", 2800, "back"]], "notes": [["left", "refused: 73,696 of 80,000", "danger"]]},
                {"say": "If nobody reads the result, the one good report is lost, with no error.",
                 "mark": ["callers"]},
                {"say": "So Dennis takes one caller after the other. In the code, use a lock, or try again until the sink is free.",
                 "mark": ["dennis"], "set": {"dennis": {"noise": False, "sad": False}, "town": {"noise": False}, "floyd": {"noise": False}}, "move": [["cd", "ping", 900], ["cd", "ping", 2400], ["cd", "ping", 3900]], "notes": [["right", "busyLooping: 80,000 of 80,000", "mint"]]},
                {"say": "One caller saw the dog near the river. Now a new message must go out in the morning.",
                 "mark": ["callers"]},
            ],
        },
        {   # chapter 4, part 4: StepVerifier and virtual time
            "part": 3,
            "title": "Dennis tests the morning message, and he moves the clock",
            "chips": ["`StepVerifier`, `verify(d)`", "The test moves the clock", "A test that never starts"],
            "show": ["holly", "dennis", "floyd", "town", "clock"],
            "beats": [
                {"say": "It must play when nobody is in the studio. Dennis wants to test it now, and he cannot wait until morning.",
                 
                 "mark": ["dennis"]},
                {"say": "So he turns the clock by hand. The morning comes at once, and the message plays.",
                 "mark": ["clock"], "set": {"clock": {"ring": True}, "town": {"on": True}}, "move": [["dt", "msg", 3000]], "notes": [["right", "one day took 14 ms", "mint"]]},
                {"say": "In the code, this is `StepVerifier` with virtual time. It checks each signal, in sequence.",
                 "voice": "In the code, this is step verifier with virtual time. It checks each signal, in sequence.",
                 "mark": ["dennis"]},
                {"say": "But somebody must press start. With no `verify` at the end, the test checks nothing, and it is green.",
                 "voice": "But somebody must press start. With no verify at the end, the test checks nothing, and it is green.",
                 "mark": ["clock"], "notes": [["left", "no verify(): 0 subscriptions", "danger"]]},
                {"say": "The test is good, and the message is ready. Then the sound breaks.",
                 "mark": ["town"], "set": {"town": {"noise": True}}},
            ],
        },
        {   # chapter 5, part 5: checkpoint and log
            "part": 4,
            "title": "One cable is broken, and all the cables look the same",
            "chips": ["`.checkpoint(\"price-row\")`", "A name for a place in the chain", "A trace with no line of yours"],
            "show": ["holly", "dennis", "floyd", "town", "board"],
            "set": {"dennis": {"air": True, "sad": True}, "town": {"on": True, "noise": True}, "floyd": {"on": True, "noise": True}, "board": {"bad": 2}},
            "beats": [
                {"say": "Dennis opens the wall. He sees many cables, and no cable has a name.", "mark": ["board"]},
                {"say": "In the code, the stack trace shows lines of Reactor, and no line of your method. Your method only built the chain, and it returned before the error came.",
                 "voice": "In the code, the stack trace shows lines of Reactor, and no line of your method. Your method only built the chain, and it returned before the error came.",
                 "mark": ["board"], "notes": [["left", "top frame: MonoSingle.java:135", "danger"]]},
                {"say": "So he puts a name tag on each cable. That is `checkpoint`: the error now brings the name of its place.",
                 "voice": "So he puts a name tag on each cable. That is checkpoint: the error now brings the name of its place.",
                 "mark": ["board"], "set": {"board": {"tags": True}}, "notes": [["right", "checkpoint -> price-row", "mint"]]},
                {"say": "And `log` prints each signal that passes one place. He changes one cable, and the voice is back.",
                 "voice": "And log prints each signal that passes one place. He changes one cable, and the voice is back.",
                 "mark": ["town"], "set": {"board": {"bad": None}, "town": {"noise": False}, "floyd": {"noise": False}, "dennis": {"sad": False}}, "move": [["dt", "msg", 5200], ["df", "msg", 5200]]},
                {"say": "Then one telephone rings.", "mark": ["floyd"]},
            ],
        },
        {   # chapter 6, part 6: Reactor, or plain code; and the return
            "part": 5,
            "title": "One telephone call, and the dog comes home",
            "chips": ["Virtual threads, or Reactor", "One answer, or a stream", "A radio show for one question"],
            "show": ["holly", "dennis", "floyd", "town", "dog"],
            "set": {"dennis": {"air": True}, "town": {"on": True}, "floyd": {"on": True}, "holly": {"sad": False}},
            "beats": [
                {"say": "It is Floyd: the dog sleeps in his barn. For one question and one answer, nobody needs a radio show.",
                 "mark": ["floyd"], "move": [["df", "ping", 500, "back"]]},
                {"say": "In the code, use plain code on a virtual thread for one request and one reply. Reactor does not make it faster.",
                 "mark": ["holly"], "notes": [["left", "1,000 calls: about 134 ms, and 168 ms", "plain"]]},
                {"say": "Use Reactor for a show: many listeners, different speeds, a cancel, a time limit.",
                 "mark": ["dennis"], "move": [["dt", "msg", 900], ["df", "msg", 900]], "notes": [["right", "a stream: demand, cancel, timeout", "mint"]]},
                {"say": "So ask first: is it a telephone call, or is it a radio show?", "mark": ["dennis"]},
                {"say": "Holly holds her dog, and the snow falls. In your code, which subscriber comes late, and what does it get?",
                 "mark": ["dog", "holly"]},
            ],
        },
    ],
}
