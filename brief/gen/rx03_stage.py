"""The stage of lesson rx-03: one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/rx03.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your photo shop, with four print machines in the back.
  The people      Frida, who carries the work, and Nancy, the bride.
  The stake       Nancy's grandmother flies home tonight, and she wants the wedding album on her knees.
  The search      the prints are fast now, and the story in the album is wrong. Who keeps the order?
  The first fix   all machines at the same time. The album is ready in time, and the cake comes before the wedding.
  The turn        one question: does the work need the order, or only the result?
  The return      the grandmother reads the album in the plane, in the correct order. Ask the same question for your own calls.

What each object is in code: the photographs are the items, Frida is the operator, a print machine is one inner publisher, the album is the
output of the stream, the bin is `filter`, the stamp is `map`, the bride who changes her wish is a new item for `switchMap`.
Each number in the text below is a number of the lesson text.

How code is said: `map` and `filter` are words, `flatMap` is "flat map", `concatMap` is "concat map", `flatMapSequential` is
"flat map sequential", `switchMap` is "switch map", `Mono` is "a mono".

The photographs, Frida and the album stand on one line. The machines are at the upper right, and Nancy is at the lower left.
"""

# "req" is a picture on its way, "msg" is a ticket or a wish, "kill" is a picture that nobody needs

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric photo shop. A pile of photographs, a woman who carries them, and an open album stand on one line. "
           "Four print machines stand at the back, and a bride waits at the front.",
    "legend": [["a picture", "req"], ["a ticket or a wish", "msg"], ["a picture for the bin", "kill"]],
    "view": {"wide": [-350, -206, 700, 432], "phone": [-170, -220, 340, 448]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 206], "phone": [0, 212]},
    },
    "things": {
        "photos": {"kind": "PhotoPile", "at": [-13, 0], "phone": [-8, 0], "name": "Pictures"},
        "frida": {"kind": "Person", "at": [0, 0], "phone": [0, 0], "name": "Frida", "opts": {"shirt": "orange", "skin": "mid", "hair": "#2a211b", "bun": True, "face": "right"}},
        "album": {"kind": "PhotoAlbum", "at": [13, 0], "phone": [8, 0], "name": "Album"},
        "bin": {"kind": "Bin", "at": [0, 13], "phone": [0, 8], "name": "Bin", "tag": "over"},
        "prints": {"kind": "PrintRow", "at": [0, 13], "phone": [0, 8], "name": "Print machines", "tag": "over"},
        "nancy": {"kind": "Person", "at": [0, -13], "phone": [0, -8], "name": "Nancy", "opts": {"shirt": "pink", "skin": "light", "hair": "#c98b45", "face": "right"}},
    },
    "links": {
        "pf": ["photos", "frida"], "fa": ["frida", "album"], "fb": ["frida", "bin"], "fm": ["frida", "prints"], "nf": ["nancy", "frida"],
    },
    "steps": [
        {   # chapter 1, part 1: map and filter
            "part": 0,
            "title": "Nancy wants her wedding album before a plane leaves",
            "chips": ["`.filter { }` and `.map { }`", "One quick change for each item", "A slow function in `map`"],
            "show": ["photos", "frida", "album", "bin", "nancy"],
            "beats": [
                {"say": "Nancy is a bride, and her grandmother flies home tonight. She wants the wedding album before the plane leaves.",
                 "mark": ["nancy"]},
                {"say": "In your photo shop, Frida takes one picture at a time. A dark one goes into the bin, and a good one gets a stamp.",
                 "mark": ["frida"], "move": [["pf", "req", 1700], ["fb", "kill", 4200], ["fa", "req", 5800]]},
                {"say": "In the code, the bin is `filter`, and the stamp is `map`. Each is quick, and the next picture waits for it.",
                 "voice": "In the code, the bin is filter, and the stamp is map. Each is quick, and the next picture waits for it.",
                 "mark": ["bin"], "notes": [["left", "take(2): 6 items came for 2 results", "plain"]]},
                {"say": "A stamp takes no time. But a print needs minutes in a machine, and `map` cannot wait for it.",
                 "voice": "A stamp takes no time. But a print needs minutes in a machine, and map cannot wait for it.",
                 "mark": ["photos"]},
            ],
        },
        {   # chapter 2, part 2: flatMap. The first fix that fails
            "part": 1,
            "title": "The prints are fast, and the cake comes before the wedding",
            "chips": ["`cakes.flatMap { ice(it) }`", "The order of completion", "A `Mono` that nobody starts"],
            "show": ["photos", "frida", "album", "prints", "nancy"],
            "beats": [
                {"say": "With `map`, Frida puts a print ticket for each picture into the album. Nancy opens it and sees only tickets.",
                 "voice": "With map, Frida puts a print ticket for each picture into the album. Nancy opens it and sees only tickets.",
                 "mark": ["album"], "set": {"album": {"pages": ["1", "2", "3"], "tickets": True}}, "move": [["fa", "msg", 1200]], "notes": [["left", "map: work started for 0 items", "danger"]]},
                {"say": "In the code, a ticket is a `Mono`, and nobody subscribes to it. `flatMap` takes each ticket to a machine.",
                 "voice": "In the code, a ticket is a mono, and nobody subscribes to it. Flat map takes each ticket to a machine.",
                 "mark": ["prints"], "set": {"album": {"pages": ["", "", ""], "tickets": False}, "prints": {"busy": 3}}, "move": [["fm", "msg", 3800], ["fm", "msg", 4500], ["fm", "msg", 5200]]},
                {"say": "Three machines print at the same time, and the album is ready early. Everybody is happy, for one minute.",
                 "mark": ["prints"], "set": {"album": {"pages": ["3", "1", "2"]}, "prints": {"busy": 0}}, "move": [["fm", "req", 600, "back"], ["fa", "req", 1900]], "notes": [["right", "3 jobs of 100 to 300 ms: 314 ms", "mint"]]},
                {"say": "Then Nancy turns the pages. First comes the cake, then the dance, and the wedding is last.",
                 "mark": ["album", "nancy"], "set": {"nancy": {"sad": True}}},
                {"say": "The quick prints came out first. And Frida wants to be faster still.", "mark": ["frida"]},
            ],
        },
        {   # chapter 3, part 3: threads and the limit
            "part": 2,
            "title": "Frida sends all the pictures, and the lights go out",
            "chips": ["`flatMap({ ice(it) }, 4)`", "A limit for shared machines", "256 calls at one time"],
            "callout": ["next", "Rule", "Give `flatMap` a limit when the inner calls a shared service."],
            "show": ["photos", "frida", "album", "prints", "nancy"],
            "beats": [
                {"say": "She sends all the pictures of the day at one time. The machines take them, and the lights go out.",
                 "mark": ["prints"], "set": {"prints": {"dark": True}}, "move": [["fm", "msg", 300], ["fm", "msg", 800], ["fm", "msg", 1300], ["fm", "msg", 1800]]},
                {"say": "In the code, `flatMap` has a limit of 256 when you give none. So write your own number.",
                 "voice": "In the code, flat map has a limit of two hundred and fifty-six when you give none. So write your own number.",
                 "mark": ["prints"], "set": {"prints": {"dark": False, "busy": 4}}, "notes": [["left", "no limit: 256 calls in flight", "danger"]]},
                {"say": "With a limit of four, Frida waits with the next ticket until a machine is free.",
                 "mark": ["frida"], "move": [["fm", "req", 1500, "back"], ["fm", "msg", 3000]], "notes": [["right", "flatMap(f, 4): 4 in flight at most", "mint"]]},
                {"say": "And she herself prints nothing: `flatMap` makes no threads. The machines do the work at the same time.",
                 "voice": "And she herself prints nothing: flat map makes no threads. The machines do the work at the same time.",
                 "mark": ["frida"]},
                {"say": "The lights stay on. But the cake is still on the first page.", "mark": ["album"], "set": {"album": {"pages": ["3", "1", "2"]}}},
            ],
        },
        {   # chapter 4, part 4: concatMap and flatMapSequential. The turn
            "part": 3,
            "title": "Two ways to a correct album, and one is too slow",
            "chips": ["`flatMapSequential { }`", "Order of the work, or the result", "One slow item holds all others"],
            "show": ["photos", "frida", "album", "prints", "nancy"],
            "beats": [
                {"say": "With `concatMap`, she prints one picture, waits for it, and starts the next one. The order is good, and the plane is gone.",
                 "voice": "With concat map, she prints one picture, waits for it, and starts the next one. The order is good, and the plane is gone.",
                 "mark": ["frida"], "set": {"prints": {"busy": 1}}, "move": [["fm", "msg", 1500], ["fm", "req", 3300, "back"]], "notes": [["left", "concatMap: about 600 ms", "danger"]]},
                {"say": "So ask one question. Does the work need the order, or only the result?",
                 "mark": ["nancy"]},
                {"say": "Here, only the album needs it. With `flatMapSequential`, all the machines print, and she holds an early picture in her hand.",
                 "voice": "Here, only the album needs it. With flat map sequential, all the machines print, and she holds an early picture in her hand.",
                 "mark": ["frida"], "set": {"prints": {"busy": 3}}, "move": [["fm", "req", 5200, "back"]]},
                {"say": "The wedding goes in first, then the dance, then the cake.",
                 "mark": ["album"], "set": {"album": {"pages": ["1", "2", "3"]}, "prints": {"busy": 0}}, "move": [["fa", "req", 300], ["fa", "req", 1300], ["fa", "req", 2300]], "notes": [["right", "flatMapSequential: about 300 ms", "mint"]]},
                {"say": "One slow print at the front holds all the others. And the cover?", "mark": ["album"]},
            ],
        },
        {   # chapter 5, part 5: switchMap, and the return
            "part": 4,
            "title": "Nancy changes her wish, and the old cover stops",
            "chips": ["`typed.switchMap { }`", "A new item cancels the old work", "An old result after the new one"],
            "show": ["photos", "frida", "album", "prints", "nancy"],
            "set": {"album": {"cover": "?"}},
            "beats": [
                {"say": "For the cover, Nancy wants the kiss. Then she wants the car, and then the dog.",
                 "mark": ["nancy"], "move": [["nf", "msg", 900], ["nf", "msg", 3000], ["nf", "msg", 4300]]},
                {"say": "With `flatMap`, the car comes out last, and it replaces the dog. The album shows an old wish.",
                 "voice": "With flat map, the car comes out last, and it replaces the dog. The album shows an old wish.",
                 "mark": ["album"], "set": {"album": {"cover": "car"}, "prints": {"busy": 2}}, "move": [["fa", "kill", 1900]], "notes": [["left", "flatMap: 2 old results came late", "danger"]]},
                {"say": "With `switchMap`, each new wish cancels the old print. The dog is on the cover.",
                 "voice": "With switch map, each new wish cancels the old print. The dog is on the cover.",
                 "mark": ["prints"], "set": {"album": {"cover": "dog"}, "prints": {"busy": 1}}, "move": [["fm", "kill", 1200], ["fa", "req", 3700]], "notes": [["right", "switchMap: only the newest wish", "mint"]]},
                {"say": "A cancel stops your program. A machine in a different town can still finish.",
                 "mark": ["prints"]},
                {"say": "In the plane, the grandmother reads the story in order. In your code, does the work need the order, or only the result?",
                 "mark": ["album"], "set": {"nancy": {"sad": False}}},
            ],
        },
    ],
}
