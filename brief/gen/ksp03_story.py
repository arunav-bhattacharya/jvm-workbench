#!/usr/bin/env python3
"""The story video of ksp-03, "Reading declarations, types and annotations": writes content/story/ksp-03.json
(rules: brief/STORY.md).

The plan:
- The place: a customs house at a border in the mountains, with a red and white bar.
- The people: Dean, the officer who reads the papers, and Larry, who drives a truck full of crates.
- The stake: the snow comes this evening, and Larry must be over the mountain before it. The bar stays down until
  Dean reads the papers correctly.
- The steps of the idea: the papers are a tree of declarations (TreeDemo); a type reference is resolved one time,
  and its text has three pieces (ShapeDemo, typeText); the values of an annotation are found by name, with the
  defaults after the written ones (LabelDemo); a Java class gives the same calls with three differences (origin,
  no primary constructor, String!); a visitor walks the tree, and goes down only where you send it (the five parts
  of the lesson, in order).
- The first fix that fails: a colleague writes the name of the type only, and forgets the small mark for an empty
  crate (String in place of String?).
- The turn: Dean looks each word up one time, copies the name, the arguments and the mark, and finds each value of
  the sticker by its word.
- The real thing: the output of TreeDemo, the table of KSP and javac types, ShapeDemo, typeText, @Handling and its
  arguments, MovingCrate from Java, TreePrinter and the warning about KSVisitorVoid().
- The cost or the limit: resolve() is one of the most expensive calls of KSP; toString() is for messages only; a Java
  type does not say if it can be null; a visitor with an empty function visits nothing.
- The return: the bar goes up before the snow. In your code, look for each type that you print with its name only.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

SPOKEN = [("KSP", "K S P"), ("Litres", "liters"), ("litres", "liters")]


def B(say, voice=None, **kw):
    """A beat. The voice spells KSP as K S P."""
    b = {"say": say}
    v = voice or say
    for a, z in SPOKEN:
        v = v.replace(a, z)
    if v != say:
        b["voice"] = v
    b.update(kw)
    return b


ALL = ["truck", "dean", "larry", "bar", "papers"]
WORDS = ["truck", "dean", "larry", "bar", "words"]
STICKER = {"papers": {"title": "sticker", "rows": ["care", "pack with", "stack"], "color": "#f2a48a", "name": "The sticker"}}
JAVA = {"truck": {"mat": "orange"}, "papers": {"title": "papers", "rows": ["crate", "label !", "weight"], "color": "#a9c9ea"}}
LIST = {"papers": {"title": "list", "rows": ["truck: ..", "crate: ..", "thing: .."], "color": "#b9dfb0", "name": "His list"}}

STORY = {
    "slug": "ksp-03", "lesson": "ksp-03", "section": 0,
    "title": "Papers at the border: how a processor reads declarations, types and annotations",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric customs house at a border. An officer reads papers at a table in the middle. A truck is at "
           "the left side, and its driver waits in front. A small guard house with a red and white bar is at the right.",
    "legend": [["a paper", "req"], ["a look", "ping"], ["a wrong answer", "kill"]],
    "view": {"wide": [-350, -206, 700, 444], "phone": [-170, -220, 340, 470]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
    },
    "things": {
        "truck": {"kind": "Van", "at": [-13, 0], "phone": [-9, 0], "name": "Truck"},
        "dean": {"kind": "WorkTable", "at": [0, 0], "phone": [0, 0], "name": "Dean",
                 "opts": {"shirt": "green", "skin": "light", "hair": "#8d8d93", "glasses": True, "item": "papers"}},
        "larry": {"kind": "Person", "at": [0, -13], "phone": [0, -9], "name": "Larry",
                  "opts": {"shirt": "orange", "skin": "deep", "hair": "#2a211b", "face": "right"}},
        "bar": {"kind": "BorderBar", "at": [0, 13], "phone": [0, 9], "name": "The bar", "opts": {"sign": "stop"}},
        "papers": {"kind": "NoteCard", "at": [13, 0], "phone": [8, 0], "name": "The papers",
                   "opts": {"title": "truck", "rows": ["crate", "- mirror", "- plant"]}},
        "words": {"kind": "LogBook", "at": [13, 0], "phone": [8, 0], "name": "Word book", "opts": {"label": "words", "lines": 2}},
    },
    "links": {
        "td": ["truck", "dean"], "ld": ["larry", "dean"], "db": ["dean", "bar"], "dp": ["dean", "papers"],
        "dw": ["dean", "words"],
    },
    "steps": [
        # ---- part 0: your code is a tree of declarations
        {"part": 0, "title": "The bar stays down until Dean reads",
         "chips": ["A truck full of crates", "Papers from the top down", "Snow this evening"],
         "show": ALL,
         "beats": [
             B("This is a customs house at a border in the mountains. Dean is the officer, and the bar stays down until he reads the papers.",
               mark=["dean", "bar"]),
             B("Larry has a truck full of crates, and the snow comes this evening. He must be over the mountain before it.",
               mark=["larry", "truck"], move=[["ld", "req", 300]]),
             B("Dean does not open a crate. He reads: the truck, then each crate, then each thing in it.",
               mark=["papers"], move=[["dp", "ping", 300]], notes=[["right", "the truck, a crate, a thing", "plain"]]),
             B("The papers give names and types. They do not say what a thing does.",
               mark=["papers"], notes=[["left", "names and types only", "plain"]]),
         ]},
        {"part": 0, "title": "The papers are a tree of declarations",
         "chips": ["`TreeDemo`", "A file, a class, a property", "The calculation is not there"],
         "show": ALL,
         "code": {"title": "Output of TreeDemo, cut down", "lines": [
             "class Mirror  modifiers=[]", "  property widthCm: Int", "  property heightCm: Int", "  property glass: String",
             "  function areaCm2(): Int", "    property area: Int", "  function <init>(widthCm: Int,",
             "    heightCm: Int, glass: String)"]},
         "beats": [
             B("In the code, the papers are the tree of declarations that KSP gives a processor.",
               mark=["papers"], notes=[["right", "the papers are the tree", "sand"]]),
             B("A declaration is a thing that you gave a name. A file holds classes, and a class holds properties and functions.",
               mark=["papers"], line=[0, 1, 2, 3, 4]),
             B("`TreeDemo` prints this tree for a small file. This is the part for the class `Mirror`.",
               mark=["dean"], line=[0]),
             B("The constructor is a function with the name init. The property `primaryConstructor` gives you the same function at once.",
               voice="The constructor is a function with the name init. The property primary constructor gives you the same function at once.",
               mark=["papers"], line=[6, 7]),
             B("The local value `area` in the body of `areaCm2` is a declaration, so it is in the tree.",
               voice="The local value area in the body of area centimeters squared is a declaration, so it is in the tree.",
               mark=["papers"], line=[4, 5], notes=[["left", "property area: in the tree", "mint"]]),
             B("The calculation of the area is an expression, with no name. So it is not in the tree.",
               mark=["papers"], line=[5], notes=[["right", "widthCm * heightCm: not there", "plain"]]),
         ]},
        {"part": 0, "title": "Each node of the tree has its type",
         "chips": ["`KSClassDeclaration` and more", "The same idea in `javac`", "Only the words in the source"],
         "show": ALL,
         "flat": {"code": {"title": "The tree in KSP and in javac", "lines": [
             "in the code         in KSP                  in javac",
             "file                KSFile                  (no type)",
             "class               KSClassDeclaration      TypeElement",
             "property, field     KSPropertyDeclaration   VariableElement",
             "function            KSFunctionDeclaration   ExecutableElem.",
             "parameter           KSValueParameter        VariableElement",
             "",
             "class Mirror(val widthCm: Int, val heightCm: Int,",
             "             val glass: String) {",
             "    fun areaCm2(): Int {",
             "        val area = widthCm * heightCm  // area: yes",
             "        return area",
             "    }",
             "}"]}},
         "beats": [
             B("Each kind of node has its own type in KSP. A class is a `KSClassDeclaration`, and a property is a `KSPropertyDeclaration`.",
               voice="Each kind of node has its own type in K S P. A class is a K S class declaration, and a property is a K S property declaration.",
               line=[2, 3]),
             B("Functions and constructors are a `KSFunctionDeclaration`. The Java compiler has the same idea, with other names.",
               voice="Functions and constructors are a K S function declaration. The Java compiler has the same idea, with other names.",
               line=[4, 5]),
             B("The modifiers of `Mirror` are an empty list. `Mirror` is public, but nobody wrote that word, and the list has only the written words.",
               line=[7]),
             B("A data class has more functions, such as `copy`. Their origin is SYNTHETIC, because the compiler adds them.",
               hi=[]),
             B("The Java compiler also shows the functions that it adds to a Java record. But it does not show the local variable `area`.",
               line=[10]),
             B("Then Dean finds a word on a crate that he does not know.",
               hi=[]),
         ]},
        # ---- part 1: print a type correctly
        {"part": 1, "title": "Dean looks up each word one time",
         "chips": ["`param.type.resolve()`", "`KSTypeReference` to `KSType`", "An expensive call"],
         "show": WORDS,
         "code": {"title": "From typeText", "lines": [
             "val ref: KSTypeReference = p.type", "  // the type as you wrote it", "val type: KSType = ref.resolve()",
             "  // looked up: the class, the", "  // arguments, the mark for null", "type.declaration.simpleName",
             "type.arguments", "type.nullability"]},
         "beats": [
             B("One crate says: Litres. Dean does not guess, so he looks into his thick word book.",
               mark=["words"], move=[["dw", "ping", 300]]),
             B("That takes time, so he does it only when he must, and one time for each word.",
               mark=["dean"], notes=[["right", "one look for each word", "plain"]]),
             B("In the code, a parameter gives you a `KSTypeReference`. That is the type as you wrote it, and nobody looked it up.",
               voice="In the code, a parameter gives you a K S type reference. That is the type as you wrote it, and nobody looked it up.",
               mark=["words"], line=[0, 1]),
             B("The call `resolve()` looks it up, and gives a `KSType`. The word book is `resolve()`.",
               voice="The call resolve looks it up, and gives a K S type. The word book is resolve.",
               mark=["words"], line=[2], notes=[["left", "the word book is resolve()", "sand"]]),
             B("Now KSP knows the class, the type arguments, and if the value can be null.",
               mark=["dean"], line=[3, 4, 5, 6, 7]),
             B("The documentation calls this step one of the most expensive operations of KSP. So you ask for it one time for each type.",
               mark=["words"], line=[2], notes=[["right", "resolve(): expensive", "danger"]]),
             B("Some words have a small mark behind them: this crate can be empty. A colleague copies the word, and forgets the mark.",
               mark=["bar"], move=[["db", "kill", 400]], notes=[["left", "name only: String, not String?", "danger"]]),
         ]},
        {"part": 1, "title": "The name only loses the mark",
         "chips": ["`ShapeDemo`", "Three ways to print a type", "`toString()` is for messages"],
         "show": WORDS,
         "flat": {"code": {"title": "Output of ShapeDemo, five of eight lines", "lines": [
             "parameter         toString()          name    typeText",
             "Crate.shade       String?             String  String?",
             "Crate.water       [typealias Litres]  Litres  Litres",
             "Crate.sizes       Map<String,         Map     Map<String,",
             "                    List<Int?>>?                List<Int?>>?",
             "Crate.odds        List<*>             List    List<*>",
             "MovingCrate.label (String..String?)   String  String!"]}},
         "beats": [
             B("`ShapeDemo` prints the type of each parameter in three ways. Make a guess: which way loses the mark?",
               line=[0]),
             B("The name only loses each question mark and each type argument. The shade can be null, and the label says that it cannot.",
               line=[1, 3, 4], ),
             B("Then the first lamp with no shade stops the program.",
               line=[1]),
             B("The method `toString()` is correct for usual types, so a first test passes.",
               voice="The method to string is correct for usual types, so a first test passes.",
               line=[1, 5]),
             B("For a type alias and for a Java type, its text is not Kotlin. So use it only in messages.",
               line=[2, 6]),
             B("The function `typeText` of the lab is correct in all lines.",
               voice="The function type text of the lab is correct in all lines.",
               line=[1, 2, 3, 4, 5, 6]),
         ]},
        {"part": 1, "title": "The text of a type has three pieces",
         "chips": ["`typeText`", "Name, arguments, mark", "A star has no type"],
         "show": WORDS,
         "code": {"title": "typeText, the core", "lines": [
             "val type = ref.resolve()", "val name = type.declaration.simpleName", "    .asString()",
             "val args = type.arguments.joinToString(", "  \", \", \"<\", \">\") { typeText(it.type!!) }",
             "val mark = if (type.nullability ==", "  Nullability.NULLABLE) \"?\" else \"\"", "return name + args + mark"]},
         "beats": [
             B("Dean copies three things: the word, the words inside it, and the small mark.",
               mark=["dean"], notes=[["right", "Map<String, List<Int?>>?", "mint"]]),
             B("In the code, the text of a type has three pieces: the name, the arguments, and the mark for null.",
               mark=["words"], line=[1, 3, 5]),
             B("A type argument is a type too. So `typeText` calls itself for each argument.",
               voice="A type argument is a type too. So type text calls itself for each argument.",
               mark=["words"], line=[3, 4]),
             B("The question mark comes when the nullability is NULLABLE.",
               mark=["words"], line=[5, 6]),
             B("The lab adds two cases. A list of star has an argument with no type, so its type is null.",
               mark=["dean"], line=[4], notes=[["left", "List<*>: no type", "plain"]]),
             B("And a type from Java gets an exclamation mark, because Kotlin does not know if it can be null.",
               mark=["dean"], line=[6]),
             B("The Java version of this function never prints a question mark. The types of Java do not say if a value can be null.",
               mark=["dean"]),
         ]},
        # ---- part 2: the values of an annotation
        {"part": 2, "title": "The sticker has three lines, Larry wrote two",
         "chips": ["`@Handling`", "Three arguments with defaults", "Two written, one default"],
         "show": ALL, "set": STICKER,
         "code": {"title": "Handling.kt and LabelDemo", "lines": [
             "annotation class Handling(", "  val care: Care = Care.NORMAL,", "  val stackable: Boolean = true,",
             "  val packWith: KClass<*> = Any::class,", ")", "",
             "@Handling(care = Care.UPRIGHT,", "  packWith = Lamp::class)"]},
         "beats": [
             B("A red sticker on a crate tells people how to carry it. It has three lines, and Larry wrote two of them.",
               mark=["papers"], move=[["dp", "ping", 300]]),
             B("The third line is printed. So Dean writes: nobody chose this, it is the standard.",
               mark=["dean"], notes=[["right", "stackable=true (default)", "mint"]]),
             B("In the code, the sticker is an annotation, and each line is an argument. `Handling` has three arguments, each with a default.",
               mark=["papers"], line=[0, 1, 2, 3], notes=[["left", "the sticker is an annotation", "sand"]]),
             B("The bookshelf of the demo gives only two of them: the care and the pack with.",
               mark=["papers"], line=[6, 7]),
             B("KSP still gives a list of three. The written ones come first, in the order of the source, and then the defaults.",
               mark=["dean"], line=[2, 6, 7]),
             B("The function `isDefault()` is true for a value that nobody wrote.",
               voice="The function is default is true for a value that nobody wrote.",
               mark=["dean"], line=[2]),
         ]},
        {"part": 2, "title": "Find each value by its word",
         "chips": ["`it.name?.asString() == name`", "The second value is not the second line", "A class comes as a type"],
         "show": ALL, "set": STICKER,
         "code": {"title": "LabelProcessor.kt, and its output", "lines": [
             "fun argument(name: String) =", "  handling.arguments", "    .first { it.name?.asString() == name }",
             "argument(\"care\").value     // the enum", "argument(\"packWith\").value // a KSType",
             "argument(\"stackable\").isDefault() // true", "HANDLING = \"care=UPRIGHT,",
             "  stackable=true (default), packWith=Lamp\""]},
         "beats": [
             B("Dean does not count the lines. On the next sticker they have a different order, so he looks for the word.",
               mark=["papers"], set={"papers": {"rows": ["pack with", "care", "stack"]}}, move=[["dp", "ping", 300]],
               notes=[["left", "by position: the wrong value", "danger"]]),
             B("In the code, find each value of an annotation by its name, and never by its position.",
               mark=["dean"], line=[0, 1, 2]),
             B("The care comes as the declaration of the enum entry. A Boolean is a Boolean.",
               mark=["papers"], line=[3, 5]),
             B("The pack with comes as a type, and not as a Java class. `Lamp` is a class of this build, so it is not compiled yet.",
               mark=["papers"], line=[4], notes=[["right", "packWith: a KSType", "plain"]]),
             B("The full processor writes this line for the bookshelf. The default has its mark.",
               mark=["dean"], line=[6, 7]),
             B("To find the annotation, the lab compares the short name first, because that needs no `resolve()`. Only then does it compare the full name.",
               voice="To find the annotation, the lab compares the short name first, because that needs no resolve. Only then does it compare the full name.",
               mark=["dean"]),
         ]},
        # ---- part 3: a Java class in the same module
        {"part": 3, "title": "A truck from the next country",
         "chips": ["`origin=JAVA`", "`String!`, a platform type", "Nobody wrote the null mark"],
         "show": ALL, "set": JAVA,
         "code": {"title": "Output of TreeDemo, cut down", "lines": [
             "class MovingCrate  modifiers=[PUBLIC]", "  origin=JAVA", "  property label: (String..String?)",
             "  function getLabel():", "    (String..String?)", "  function <init>(label:", "    (String..String?)): MovingCrate"]},
         "beats": [
             B("Then a truck comes from the next country. Its papers are correct, and different.",
               mark=["truck"], move=[["td", "req", 300]]),
             B("In that country, nobody writes the mark for an empty crate. So Dean writes his own mark behind the word: we do not know.",
               mark=["papers"], notes=[["right", "label: String!", "plain"]]),
             B("In the code, KSP reads the Java files of your module too. The calls are the same.",
               mark=["dean"], line=[0, 1], notes=[["left", "origin=JAVA", "plain"]]),
             B("The Java source does not say if `label` can be null. So the type of the label is a platform type, String with an exclamation mark.",
               mark=["papers"], line=[2], ),
             B("Its nullability is PLATFORM. The demo prints it as a range: from String to String with a question mark.",
               mark=["papers"], line=[2, 3, 4]),
             B("An int in Java is a plain Int, because it can never be null. An Integer is an Int with an exclamation mark.",
               mark=["dean"]),
         ]},
        {"part": 3, "title": "These papers have no first page",
         "chips": ["`primaryConstructor` is null", "Take the first constructor", "A Kotlin file about Java"],
         "show": ALL, "set": JAVA,
         "code": {"title": "LabelProcessor.kt, and the card", "lines": [
             "val constructor = cls.primaryConstructor", "  ?: cls.getConstructors().firstOrNull()", "",
             "// MovingCrateLabel.kt, from KSP:", "MovingCrate(label: String!,", "  weightGrams: Int)",
             "// the Java program reads it:", "MovingCrateLabel.SHAPE"]},
         "beats": [
             B("Where his own papers have a first page, these have none. Dean takes the first page that he finds.",
               mark=["papers"], notes=[["left", "primaryConstructor: null", "danger"]]),
             B("In the code, Java has no primary constructor, so `primaryConstructor` is null. Take the first constructor in its place.",
               voice="In the code, Java has no primary constructor, so the property primary constructor is null. Take the first constructor in its place.",
               mark=["dean"], line=[0, 1]),
             B("So there are three differences: the origin, the missing primary constructor, and the exclamation mark.",
               mark=["papers"]),
             B("The real build has such a class. The KSP task writes a Kotlin file about the Java class.",
               mark=["truck"], line=[3, 4, 5]),
             B("The weight is a Java int, so it is a plain Int. Then the Java program reads the shape from the new file.",
               mark=["dean"], line=[5, 6, 7], notes=[["right", "weightGrams: Int", "mint"]]),
         ]},
        # ---- part 4: walk the tree with a visitor
        {"part": 4, "title": "The young officer stops at the truck",
         "chips": ["`KSVisitorVoid`", "One function for each node type", "It does not go down by itself"],
         "show": ALL, "set": LIST,
         "code": {"title": "TreeDemo.kt, cut down", "lines": [
             "inner class TreePrinter :", "    KSVisitorVoid(apiFeatures) {", "  override fun visitClassDeclaration(",
             "      c: KSClassDeclaration, data: Unit) {", "    line(\"class ${c.simpleName.asString()}\")",
             "    c.declarations.forEach {", "      it.accept(this, Unit) }", "  } }"]},
         "beats": [
             B("Now the line of trucks is long, and a young officer comes to help. His list says what to do for a truck and for a crate.",
               mark=["papers"]),
             B("He reads the truck, and stops. Nobody told him to go on to the crates.",
               mark=["truck"], move=[["td", "kill", 300]], notes=[["left", "he stops at the truck", "danger"]]),
             B("In the code, his list is a visitor: an object with one function for each type of node.",
               mark=["papers"], line=[0, 1, 2], notes=[["right", "the list is a visitor", "sand"]]),
             B("You call accept on a node. The node then calls the function that fits its type, so you write no long when.",
               mark=["papers"], line=[2, 3, 6]),
             B("Each function of `KSVisitorVoid` is empty. So a class with no override prints nothing.",
               voice="Each function of K S visitor void is empty. So a class with no override prints nothing.",
               mark=["truck"], line=[1]),
             B("The line with `declarations.forEach` sends the visitor down to the children. Without it, the walk ends at the class.",
               voice="The line with declarations for each sends the visitor down to the children. Without it, the walk ends at the class.",
               mark=["papers"], line=[5, 6], notes=[["left", "you send it down", "mint"]]),
             B("In Java, the simple element visitor is the same. The element scanner is different: it goes to all children.",
               mark=["dean"]),
         ]},
        {"part": 4, "title": "Give the visitor its features",
         "chips": ["`KSVisitorVoid(apiFeatures)`", "A warning in KSP 2.3.14", "A visitor for one class"],
         "show": ALL, "set": LIST,
         "code": {"title": "A compiler warning, KSP 2.3.14", "lines": [
             "'constructor(): KSVisitorVoid' is", "  deprecated. KSVisitorVoid() is",
             "  deprecated in favor of", "  KSVisitorVoid(apiFeatures)"]},
         "beats": [
             B("Many examples make the visitor with no arguments. With KSP two point three point fourteen, the compiler prints a warning for it.",
               mark=["papers"], line=[0, 1, 2]),
             B("So give the features of the processor to the constructor of the visitor.",
               mark=["papers"], line=[3], notes=[["right", "KSVisitorVoid(apiFeatures)", "mint"]]),
             B("`TreeDemo` uses a visitor, because it prints five types of nodes.",
               mark=["dean"]),
             B("The lab reads one class and its constructor. For that, plain functions are enough.",
               mark=["dean"], notes=[["left", "one class: plain functions", "plain"]]),
         ]},
        {"part": 4, "title": "The bar goes up before the snow",
         "chips": ["The tree, the type, the value", "A name only loses the mark", "Where is your type text?"],
         "show": ALL,
         "beats": [
             B("Dean read the tree from the top down. He looked up each word one time, and copied the mark.",
               mark=["dean"]),
             B("He found each value of the sticker by its word, and he wrote his own mark for the trucks from the next country.",
               mark=["papers"]),
             B("The bar goes up, and Larry is over the mountain before the snow.",
               mark=["bar", "larry"], set={"bar": {"open": True, "sign": "go"}}, move=[["db", "req", 300]]),
             B("In your code, look for each place that prints a type with its name only.",
               mark=["dean"], notes=[["left", "a type with its name only?", "sand"]]),
             B("Make the text from the name, the arguments and the mark, and find each value of an annotation by its name.",
               mark=["papers"], notes=[["right", "name, arguments, mark", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/ksp-03.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
