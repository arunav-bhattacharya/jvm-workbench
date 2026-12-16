"""The stage of lesson mem-06: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/mem-06.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your circus, on a rented field with a fence, on the last evening in this town.
  The people      Pamela, who runs the circus, Oliver, the clown, and the guard at the fence.
  The stake       tonight's show pays the hay of the horses for the winter. If the show stops again, the guests go.
  The search      why did the show stop, and how large must the tent be?
  The first fix   Oliver wants a larger tent. It fills again, because old boxes stay. Then he takes the full field, and the guard closes the circus.
  The turn        read the book of the cleaners, and give each thing of the circus a place behind the fence, not only the tent.
  The return      the show runs to the end. In your container, how much memory is left for all that is not the heap?

What each object is in code: the tent is the heap, a stop of the show is a pause, the book is the GC log, the field is the memory limit of
the container, the wagons are the native memory, the guard is the kernel.
Each number in the text below is a number of the lesson text.

How code is said: GC is said letter by letter, `Xmx` is not spoken, `MaxRAMPercentage` is "a percentage".

The field, Pamela and the tent stand on one line. The book is at the upper right. The guests are at the lower left.
"""

# "req" is a question of the guests, "write" is a line in the book, "heavy" is a box, "kill" is the order of the guard

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric circus. The director stands between a small field with a fence and a tent with red and white stripes. "
           "A large open book is at the back, and a group of guests is at the front.",
    "legend": [["a line in the book", "write"], ["a box", "heavy"], ["the guests, or a request", "req"]],
    "view": {"wide": [-350, -206, 700, 432], "phone": [-170, -220, 340, 448]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 206], "phone": [0, 212]},
    },
    "things": {
        "guests": {"kind": "Crowd", "at": [0, -13], "phone": [0, -8], "name": "Guests"},
        "pamela": {"kind": "Person", "at": [0, 0], "phone": [0, 0], "name": "Pamela", "opts": {"shirt": "purple", "skin": "mid", "hair": "#2a211b", "bun": True}},
        "tent": {"kind": "CircusTent", "at": [13, 0], "phone": [8, 0], "name": "Tent"},
        "book": {"kind": "LogStand", "at": [0, 13], "phone": [0, 9], "name": "Cleaning book", "tag": "over", "opts": {"lines": 5}},
        "field": {"kind": "TentField", "at": [-13, 0], "phone": [-8, 0], "name": "Rented field", "tag": "over", "opts": {"tent": 1, "wagons": 2}},
    },
    "links": {
        "gp": ["guests", "pamela"], "pt": ["pamela", "tent"], "pb": ["pamela", "book"], "fp": ["field", "pamela"],
    },
    "steps": [
        {   # chapter 1, part 1: one line for each collection
            "part": 0,
            "title": "The show stopped, and the book knows why",
            "chips": ["`-Xlog:gc`", "When, why, how full, how long", "No log, and only a guess"],
            "show": ["guests", "pamela", "tent", "book", "field"],
            "beats": [
                {"say": "It is the last evening of your circus in this town. Tonight's show pays the hay of the horses for the winter.",
                 "mark": ["tent"]},
                {"say": "But this afternoon, the show stopped again and again. Pamela, who runs the circus, sees that the guests are angry.",
                 "mark": ["guests"], "set": {"tent": {"dark": True}}, "move": [["gp", "req", 2600]]},
                {"say": "She opens the book of the cleaners. For each round, it has one line: when, why, how full, and how long the stop was.",
                 "mark": ["book"], "set": {"tent": {"dark": False}}, "notes": [["right", "48M->4M(256M) 1.058ms", "plain"]]},
                {"say": "In the code, the tent is the heap, and the book is the GC log. But which line is a stop?",
                 "mark": ["book"]},
            ],
        },
        {   # chapter 2, part 2: pause or concurrent
            "part": 1,
            "title": "Oliver adds all the lines, and the sum is wrong",
            "chips": ["Read the word after `GC(14)`", "Concurrent work stops nobody", "A sum of all the times"],
            "show": ["guests", "pamela", "tent", "book", "field"],
            "beats": [
                {"say": "Oliver, the clown, helps her. He adds each time in the book, and he is shocked.",
                 "mark": ["book"], "notes": [["left", "all the lines: 190 ms", "danger"]]},
                {"say": "But Pamela knows her cleaners. Some of them work behind the curtain while the horses run, and no guest sees them.",
                 "mark": ["pamela"]},
                {"say": "Only one word counts. If the line says pause, the light goes out, and the guests wait.",
                 "mark": ["tent"], "set": {"tent": {"dark": True}, "book": {"red": 3}}, "notes": [["right", "only the pauses: 143 ms", "mint"]]},
                {"say": "In the code, a concurrent line is work beside your program. Add the pauses, and look for the longest one.",
                 "mark": ["book"], "set": {"tent": {"dark": False}}},
                {"say": "It is still too much, and the tent is very full. What is in there?", "mark": ["tent"], "set": {"tent": {"boxes": 2}}},
            ],
        },
        {   # chapter 3, part 3: the live set and a leak. The first fix that fails
            "part": 2,
            "title": "A larger tent, and it is full again",
            "chips": ["Look after each collection", "The low points show the truth", "A leak fills a larger heap too"],
            "callout": ["insight", "Remember", "If the low points go up and up, something keeps your objects."],
            "show": ["guests", "pamela", "tent", "book", "field"],
            "set": {"tent": {"boxes": 2}},
            "beats": [
                {"say": "We need a larger tent, says Oliver! They put it up, and for some hours it looks good.",
                 "mark": ["tent"], "set": {"tent": {"size": 1.12}}},
                {"say": "Then it is full again. After each round of the cleaners, more boxes stay than before.",
                 "mark": ["tent"], "set": {"tent": {"boxes": 4}}, "move": [["pt", "heavy", 300], ["pt", "heavy", 1300]], "notes": [["left", "after each GC: 126, 145, 166, 186, 209 MB", "danger"]]},
                {"say": "In the code, that is a leak: a cache with no limit. More heap only gives you more hours.",
                 "mark": ["book"]},
                {"say": "So they keep a fixed number of boxes. The tent still fills, but then it falls back.",
                 "mark": ["tent"], "set": {"tent": {"boxes": 1}}, "move": [["pt", "heavy", 1200, "back"]], "notes": [["right", "with a limit: from 127 down to 28 MB", "mint"]]},
                {"say": "Pamela found that only because the book goes back for days.", "mark": ["book"]},
            ],
        },
        {   # chapter 4, part 4: files that rotate
            "part": 3,
            "title": "The pile has room for five old books",
            "chips": ["`filecount=5,filesize=20m`", "The oldest file goes first", "Sort by date, not by number"],
            "show": ["guests", "pamela", "tent", "book", "field"],
            "set": {"book": {"lines": 8, "books": 2}, "tent": {"boxes": 1}},
            "beats": [
                {"say": "A book is full one day. Then Pamela puts it on the pile, and she opens a new one.",
                 "mark": ["book"], "set": {"book": {"lines": 1, "books": 3}}},
                {"say": "The pile has room for five. After that, she writes over the oldest one.",
                 "mark": ["book"], "move": [["pb", "write", 2400]]},
                {"say": "In the code, the JVM does this for you. The log rotates, and the disk stays free.",
                 "mark": ["book"], "notes": [["right", "five old files, 20 MB each", "mint"]]},
                {"say": "Two things help her later. Each line has the date, and she looks at the date, not at the number on the book.",
                 "mark": ["pamela"], "notes": [["left", "gc.log.0 is newer than gc.log.2", "danger"]]},
                {"say": "Now the tent is clean. But half of the guests still stand outside!", "mark": ["guests"], "move": [["gp", "req", 2200]]},
            ],
        },
        {   # chapter 5, part 5: the heap that the JVM takes in a container
            "part": 4,
            "title": "The tent uses one quarter of the field that you pay",
            "chips": ["`-XX:MaxRAMPercentage=75`", "The default is one quarter", "A fixed `-Xmx` stays the same"],
            "show": ["guests", "pamela", "tent", "book", "field"],
            "beats": [
                {"say": "Pamela walks around the field, and she cannot believe it. The tent has only one quarter of it.",
                 "mark": ["field"], "move": [["fp", "req", 300, "back"]], "notes": [["left", "pay for 1 GB, and the heap has 256 MB", "danger"]]},
                {"say": "Nobody chose that. In the code, the field is the container, and the JVM takes one quarter if you say nothing.",
                 "mark": ["field"]},
                {"say": "So she gives the tent three quarters. All the guests come in.",
                 "mark": ["field"], "set": {"field": {"tent": 3}, "tent": {"size": 1.12}}, "move": [["gp", "req", 2500], ["pt", "req", 3500]], "notes": [["right", "75% of 1 GB: 768 MB", "mint"]]},
                {"say": "She writes it as a part of the field, and not in metres. If the next field is larger, the tent grows too.",
                 "mark": ["pamela"]},
                {"say": "Oliver looks at the last free quarter, and his eyes shine.", "mark": ["field"]},
            ],
        },
        {   # chapter 6, part 6: the limit is for the process. The turn and the return
            "part": 5,
            "title": "The full field for the tent, and the guard says no word",
            "chips": ["`-Xmx` under the limit", "The limit is for the process", "Exit code 137, and no error"],
            "show": ["guests", "pamela", "tent", "book", "field"],
            "set": {"field": {"tent": 3, "wagons": 2}, "tent": {"size": 1.12}},
            "beats": [
                {"say": "Oliver takes it all for the tent. Now the kitchen wagon stands across the fence.",
                 "mark": ["field"], "set": {"field": {"tent": 4, "wagons": 3, "over": True}}},
                {"say": "The guard comes, and he closes the circus. He gives no warning, and no reason.",
                 "mark": ["field"], "set": {"field": {"guard": True, "closed": True}, "tent": {"dark": True}}, "move": [["fp", "kill", 900]], "notes": [["left", "limit 256 MB, the process had 315 MB", "danger"]]},
                {"say": "In the code, the guard is the kernel. It counts the full process: threads and buffers outside the heap, too.",
                 "mark": ["field"]},
                {"say": "So they make the tent smaller, and each wagon gets its place. The guard nods.",
                 "mark": ["pamela"], "set": {"field": {"tent": 2, "wagons": 3, "over": False, "closed": False}, "tent": {"dark": False, "size": 1}}, "notes": [["right", "-Xmx128m: 224 MB, the work is done", "mint"]]},
                {"say": "The show runs to the end, and the horses have their hay. In your container, what is left for all that is not the heap?",
                 "mark": ["tent"], "move": [["gp", "req", 400], ["pt", "req", 1400]]},
            ],
        },
    ],
}
