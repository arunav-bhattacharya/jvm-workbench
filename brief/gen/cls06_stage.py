"""The stage of lesson cls-06: one story in seven chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cls-06.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your print shop for song books, three days before a wedding.
  The people      Esther, who prints, and Murray, who leads a choir.
  The stake       the choir must sing at the wedding of Murray's daughter, and nobody can open the new song book.
  The search      what is in this book, and how can Esther make a song that the choir can read?
  The first fix   Murray counts the songs with his finger. From one song on, each number is wrong, and the choir sings two songs at once.
  The turn        Esther lets a machine take the book apart, card by card, and print it again with one change.
  The return      the choir sings the right song. When a class file is wrong in your project, who reads it, and who tests the result?

What each object is in code: a song book is a class file, its stamp is the version, its list of songs is the constant pool,
Esther's machine is the ClassFile API, the choir is the JVM, and a printed page is an array of bytes.
Each number in the text below is a number of the lesson text.

Esther is in the middle, between her machine and Murray. The choir is at the upper right, and the book is in front.
"""

# "req" is a page that goes to the machine, "back" is a printed page, "write" is a song for the choir, "kill" is a page that nobody can use

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric print shop. A woman stands at a counter with a printing machine at the back. A choir in blue robes, a man with a music stand, and a thick blue song book are around her.",
    "legend": [["a page for the machine", "req"], ["a printed page", "back"], ["a song for the choir", "write"], ["a page that nobody can use", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-190, -186], "phone": [0, -202]},
        "right": {"wide": [190, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "press": {"kind": "PrintPress", "at": [-13, 0], "phone": [-8, 0], "name": "Esther's machine", "tag": "over"},
        "esther": {"kind": "ServiceDesk", "at": [0, 0], "phone": [0, 0], "name": "Esther", "opts": {"sign": "print", "shirt": "yellow", "skin": "deep", "hair": "#2a211b", "bun": True, "glasses": True, "face": "left"}},
        "murray": {"kind": "SongStand", "at": [13, 0], "phone": [8, 0], "name": "Murray", "opts": {"shirt": "green", "skin": "light", "hair": "#8d8790", "face": "left"}},
        "choir": {"kind": "ChoirRow", "at": [0, 13], "phone": [0, 8], "name": "Choir", "tag": "over"},
        "book": {"kind": "SongBook", "at": [0, -13], "phone": [0, -8], "name": "Song book", "opts": {"stamp": "69", "tone": "red"}},
        "songs": {"kind": "NameList", "at": [0, -13], "phone": [0, -8], "name": "List of songs", "opts": {"lines": 7}},
        "cards": {"kind": "TagDrawer", "at": [0, -13], "phone": [0, -8], "name": "Cards"},
        "page": {"kind": "SongBook", "at": [0, -13], "phone": [0, -8], "name": "New song", "opts": {"thin": True, "stamp": ""}},
        "proof": {"kind": "Form", "at": [0, -13], "phone": [0, -8], "name": "Proof", "opts": {"rows": [{}, {}]}},
    },
    "links": {
        "ep": ["esther", "press"],
        "me": ["murray", "esther"],
        "ec": ["esther", "choir"],
        "be": ["book", "esther"],
        "se": ["songs", "esther"],
        "ce": ["cards", "esther"],
        "ge": ["page", "esther"],
        "fe": ["proof", "esther", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: the first ten bytes of a class file. The stake
            "part": 0,
            "title": "The choir cannot open the new book, and the stamp tells why",
            "chips": ["`major version: 69`", "The first bytes give the version", "An old JVM refuses a new file"],
            "show": ["press", "esther", "murray", "choir", "book"],
            "beats": [
                {"say": "In three days, Murray's daughter marries, and his choir sings. But nobody can open the new song book.",
                 "mark": ["choir"], "move": [["be", "req", 600], ["ec", "kill", 2400]]},
                {"say": "He brings it to your print shop. Esther does not open it, she only looks at the stamp on its cover.",
                 "mark": ["esther"], "move": [["me", "req", 700]]},
                {"say": "In the code, the book is a class file. Its first bytes are always the same, and then comes the version.",
                 "mark": ["book"],
                 "notes": [["left", "ca fe ba be 00 00 00 45 00 73", "plain"]]},
                {"say": "Take forty-four away, and you have the Java version. This book is for a newer choir.",
                 "mark": ["book"],
                 "notes": [["right", "69 minus 44 = Java 25", "sand"]]},
                {"say": "Esther can print an older edition. First she needs the right song.",
                 "mark": ["esther"]},
            ],
        },
        {   # chapter 2, part 2: the constant pool: the tag gives the size
            "part": 1,
            "title": "Murray counts with his finger, and from one song on he is wrong",
            "chips": ["`#7 = Long`, and then `#9`", "The tag gives the size", "One wrong count breaks the rest"],
            "show": ["press", "esther", "murray", "choir", "songs"],
            "beats": [
                {"say": "The songs in the list have no space between them. The first letter of each one tells how long it is.",
                 "mark": ["songs"]},
                {"say": "Murray counts. But one song is long, and it takes two numbers.",
                 "mark": ["murray"], "set": {"songs": {"hot": 4}}, "move": [["me", "req", 900]]},
                {"say": "He does not know that. So half the choir sings the wedding song, and half sings about a storm.",
                 "mark": ["choir"], "set": {"choir": {"confused": True}}, "move": [["ec", "write", 900]]},
                {"say": "In the code, the list is the constant pool. A Long and a Double take two numbers, so each later entry moves.",
                 "mark": ["songs"],
                 "notes": [["left", "#7 = Long 1000l, and no #8", "plain"]]},
                {"say": "The error comes at the last song, far from the place of the mistake.",
                 "mark": ["songs"],
                 "notes": [["right", "unknown constant pool tag 0 at index 56", "danger"]]},
            ],
        },
        {   # chapter 3, part 3: read a class with the ClassFile API
            "part": 2,
            "title": "The machine takes the book apart and gives a card for each thing",
            "chips": ["`ClassFile.of().parse(bytes)`", "A class becomes a model", "Final since JDK 24"],
            "show": ["press", "esther", "murray", "choir", "cards"],
            "beats": [
                {"say": "Esther says: never count by hand. She puts the book into her machine.",
                 "mark": ["press"], "move": [["ep", "req", 700]]},
                {"say": "It gives back cards. One card for each song, and in each song one card for each note.",
                 "mark": ["cards"], "move": [["ep", "back", 500, "back"], ["ce", "back", 2200, "back"]]},
                {"say": "In the code, this is the ClassFile API, and it comes with the JDK. A model is a list of elements.",
                 "voice": "In the code, this is the class file A P I, and it comes with the J D K. A model is a list of elements.",
                 "mark": ["press"],
                 "notes": [["left", "seconds(JI)J: invokes=0", "sand"]]},
                {"say": "You ask a card what it is, and not at which number it lies.",
                 "mark": ["cards"],
                 "notes": [["right", "main([Ljava/lang/String;)V: invokes=3", "sand"]]},
                {"say": "The wedding song is not in the book at all. So she must make it.",
                 "mark": ["murray"]},
            ],
        },
        {   # chapter 4, part 4: make a new class with builders
            "part": 3,
            "title": "She prints a new song, and it is still only paper",
            "chips": ["`cf.build(..., clb -> ...)`", "One call for each instruction", "`build` gives bytes"],
            "show": ["press", "esther", "murray", "choir", "page"],
            "beats": [
                {"say": "Murray sings, and Esther sets one note after the other. The machine does the list of songs itself.",
                 "mark": ["murray"], "move": [["me", "req", 500], ["ep", "req", 2200]]},
                {"say": "Out comes a page. But a page does not sing.",
                 "mark": ["page"], "move": [["ep", "back", 500, "back"], ["ge", "back", 1900, "back"]],
                 "notes": [["left", "built Fade: 198 bytes, major 69", "sand"]]},
                {"say": "In the code, build gives you bytes, and not a class. You must still load them, and then call the method.",
                 "mark": ["esther"]},
                {"say": "Esther sends the page to the choir, and they sing it.",
                 "mark": ["choir"], "set": {"choir": {"sing": True}}, "move": [["ec", "write", 600]],
                 "notes": [["right", "Fade.seconds(12500) = 400", "mint"]]},
                {"say": "It sounds good. So Murray writes a second verse himself, and it is late at night.",
                 "mark": ["murray"]},
            ],
        },
        {   # chapter 5, part 5: verify checks the types, and not the result
            "part": 4,
            "title": "Each note is a real note, and the song is still wrong",
            "chips": ["`cf.verify(bytes)`", "The types are correct", "The result needs a test"],
            "callout": ["next", "Rule", "Verify the types, and then test the result."],
            "show": ["press", "esther", "murray", "choir", "proof"],
            "beats": [
                {"say": "Esther reads a proof of it. In one line, he wrote a word where a note must be.",
                 "mark": ["proof"], "set": {"proof": {"rows": [{"mark": "bad"}, {}]}},
                 "notes": [["left", "Bad type on operand stack", "danger"]]},
                {"say": "In the code, that is verify. It finds the error before the JVM refuses your class.",
                 "mark": ["esther"]},
                {"say": "He repairs it, and now each note is a real note. But he lost one line.",
                 "mark": ["murray"], "set": {"proof": {"rows": [{"mark": "ok"}, {"mark": "bad"}]}}},
                {"say": "The choir sings it, and the bride walks in much too early.",
                 "mark": ["choir"], "set": {"choir": {"confused": True}}, "move": [["ec", "kill", 800]],
                 "notes": [["right", "verify errors [], seconds(12500) = 1000", "danger"]]},
                {"say": "A proof does not hear the song. And one day before the wedding, the bride wants it slower.",
                 "mark": ["proof"]},
            ],
        },
        {   # chapter 6, part 6: change a class with a transform
            "part": 5,
            "title": "She copies the song card by card, and changes only one",
            "chips": ["`ClassTransform`", "Keep, replace or drop", "No `else` branch: all is gone"],
            "show": ["press", "esther", "murray", "choir", "page"],
            "set": {"page": {"stamp": "v2"}},
            "beats": [
                {"say": "Esther does not write it again. She lets the machine copy it, card by card.",
                 "mark": ["press"], "move": [["ep", "req", 500], ["ep", "back", 2200, "back"]]},
                {"say": "Her first try has one line only: when you see this note, make it longer. The page comes out with that one note on it.",
                 "mark": ["page"], "move": [["ge", "kill", 2800, "back"]]},
                {"say": "In the code, that is a transform. An element that you do not pass on is gone.",
                 "mark": ["esther"]},
                {"say": "So the first rule is: pass on all that you do not know. Then comes the one change.",
                 "mark": ["esther"],
                 "notes": [["left", "32L becomes 40L, debugTrace is gone", "sand"]]},
                {"say": "Now the song is slower, and all the rest is there.",
                 "mark": ["page"],
                 "notes": [["right", "seconds(12500) = 500", "mint"]]},
            ],
        },
        {   # chapter 7, part 7: when to use it. The return
            "part": 6,
            "title": "Murray's old choir needs the old machine, and then they sing",
            "chips": ["Your own tool for class files", "The JDK uses the API itself", "ASM for an older JDK"],
            "show": ["press", "esther", "murray", "choir", "book"],
            "set": {"book": {"stamp": "65", "tone": "green"}},
            "beats": [
                {"say": "One thing is left: the stamp. Esther's new machine stamps its own edition, and she must ask for the old one.",
                 "mark": ["book"], "move": [["ep", "back", 700, "back"]]},
                {"say": "In the code, the API needs a new JDK. For a tool on an older one, take ASM or Byte Buddy.",
                 "voice": "In the code, the A P I needs a new J D K. For a tool on an older one, take A S M or Byte Buddy.",
                 "mark": ["press"],
                 "notes": [["left", "JDK 21: 20 classes of ASM", "plain"], ["right", "JDK 25: 138 of the ClassFile API", "plain"]]},
                {"say": "The choir opens the book. They sing, the bride is on time, and Murray cannot see his notes any more.",
                 "mark": ["choir"], "set": {"choir": {"sing": True}}, "move": [["ec", "write", 700]]},
                {"say": "When a class file in your project is wrong, who reads it? And who tests what it computes?",
                 "mark": ["esther"]},
            ],
        },
    ],
}
