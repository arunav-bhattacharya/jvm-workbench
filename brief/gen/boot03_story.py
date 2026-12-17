#!/usr/bin/env python3
"""The story video of boot-03, "GraalVM native image and Quarkus native": writes content/story/boot-03.json
(rules: brief/STORY.md).

The plan:
- The place: a village square in the mountains. A shop van comes from the factory, and sells at each stop.
- The people: Rudy (he drives the van: the native image) and Lottie (a farmer: the user, who needs one thing).
- The stake: a cow gets a calf tonight, and the barn is dark. Lottie asks for a barn lamp, and the van does not have it.
- The steps of the idea: the closed world of a native image; what it wins and what it costs; the metadata for
  reflection; the order of the interfaces of a proxy; static code that runs in the build; Quarkus writes most of the
  metadata (the six parts of the lesson, in order).
- The first fix that fails: a list with only the name of the lamp (an entry with no members); then a tool with its two
  ends in the wrong order (a proxy entry with the wrong order).
- The turn: list each part that the code uses; copy the order from the code; set the clock when the van opens (make
  the value at the start); labels on the goods (@RegisterForReflection) and one van to a test village (a test of the
  real binary).
- The real thing: ClosedWorldDemo, the numbers of the Quarkus guide, the reflection code and its JSON entry,
  ProxyOrderDemo, BuildTimeInitDemo and the Quarkus annotations, in code panels.
- The cost or the limit: no JIT, so fewer requests per second at full load; a long build with much memory; the build
  accepts a wrong entry, and only a test of the binary finds a gap.
- The return: the lamp shines in the barn. In your code, look for a class whose name comes only from data, and for a
  static final field with now(), Random or getenv.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ST = json.loads((ROOT / "content/lessons/boot-03.json").read_text())["stage"]

SPELL = [(r"\bJVM\b", "J V M"), (r"\bJDK\b", "J D K"), (r"\bJIT\b", "jit"), (r"\bJSON\b", "jason"),
         (r"\bJAR\b", "jar"), (r"\bJARs\b", "jars"), (r"\bRSS\b", "R S S"), (r"\bG1\b", "G one"), (r"\bAOT\b", "A O T")]


def B(say, voice=None, **kw):
    b = {"say": say}
    v = voice or say
    for a, w in SPELL:
        v = re.sub(a, w, v)
    if v != say:
        b["voice"] = v
    b.update(kw)
    return b


THINGS = json.loads(json.dumps(ST["things"]))
SLOTS = dict(ST["slots"])
SLOTS.update({"low2": {"wide": [0, 160]}})
CORE = ["factory", "van", "barn", "lottie"]
LIST_OK = {"rows": [{"mark": "ok"}, {"mark": "ok"}, {"mark": "ok"}]}

STORY = {
    "slug": "boot-03", "lesson": "boot-03", "section": 0,
    "title": "A shop van in the mountains: GraalVM native image and Quarkus native",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ST["labels"], "alt": ST["alt"], "legend": ST["legend"], "view": ST["view"],
    "slots": SLOTS, "things": THINGS, "links": ST["links"],
    "steps": [
        # ---- part 0: the closed world
        {"part": 0, "title": "The van has no barn lamp",
         "chips": ["A van from the factory", "A name on a piece of paper", "A dark barn tonight"],
         "show": CORE + ["book"],
         "beats": [
             B("Your shop is a van. A factory fills it, and Rudy drives it to the villages in the mountains.",
               mark=["factory", "van"], move=[["fv", "req", 1400]]),
             B("Lottie has a farm there. One cow gets a calf tonight, and the barn is dark.",
               mark=["barn"]),
             B("She reads a name from a piece of paper: a barn lamp. Rudy does not have it.",
               mark=["lottie"], move=[["lv", "ping", 500], ["lv", "kill", 2400, "back"]],
               notes=[["left", "no barn lamp", "danger"]]),
             B("The factory follows your catalogue. Each thing on a page goes in, and nothing else.",
               mark=["book"], move=[["bv", "write", 800]]),
         ]},
        {"part": 0, "title": "A native image is a closed world",
         "chips": ["`native-image`, GraalVM or Mandrel", "Three steps of the build", "No class loading later"],
         "show": CORE + ["book"],
         "code": {"title": "The build of a native image", "lines": [
             "1 start at main, follow each call,",
             "  keep what it reaches",
             "2 run some static code, and store",
             "  the objects in the file",
             "3 compile all kept code to",
             "  machine code",
             "",
             "after the build: no class loading"]},
         "beats": [
             B("In the code, the van is a native image: one file that runs without a JVM.",
               mark=["van"], notes=[["low", "the van: a native image", "sand"]]),
             B("The tool native image makes it from your JARs. It comes with GraalVM, or with Mandrel, a smaller version for Quarkus.",
               mark=["factory"]),
             B("The build starts at main, and follows each call that it sees. It keeps what it can reach.",
               mark=["book"], line=[0, 1]),
             B("It runs some static code and stores the objects in the file. Then it compiles all kept code to machine code.",
               mark=["factory"], line=[2, 3, 4, 5]),
             B("Everything else stays out, and after the build nothing can come in. This is the closed world.",
               mark=["van"], line=[7], notes=[["right", "the closed world", "sand"]]),
         ]},
        {"part": 0, "title": "A class that only data names is out",
         "chips": ["`ClosedWorldDemo`, a model", "`ParcelScanned` from an argument", "A list puts it in"],
         "show": CORE + ["book"],
         "code": {"title": "Output of ClosedWorldDemo", "lines": [
             "== no list ==",
             "in the JAR: [DepotProgram, TrackRequest]",
             "  ClassNotFoundException:",
             "    ...world.ParcelScanned   exit 1",
             "== a list with ParcelScanned ==",
             "in the JAR: [DepotProgram,",
             "  ParcelScanned, TrackRequest]",
             "  a parcel was scanned      exit 0"]},
         "beats": [
             B("The test Mac has no GraalVM, so a demo builds a model with a normal JVM. Only the classes that main reaches go into a new JAR.",
               mark=["factory"], line=[0, 1]),
             B("Track request is in, because the code says new track request.",
               mark=["van"], line=[1]),
             B("Parcel scanned is out, because its name comes from an argument. The program stops with class not found.",
               mark=["lottie"], line=[2, 3], move=[["lv", "kill", 500, "back"]], notes=[["left", "a name from data: out", "danger"]]),
             B("With a list that names parcel scanned, the class is in, and the program ends well.",
               mark=["book"], line=[4, 5, 6, 7], notes=[["right", "a list: in", "mint"]]),
             B("The real tool also follows methods, and it reads a class name that the code writes out. So the build needs a list for each name from data.",
               mark=["factory"]),
         ]},
        # ---- part 1: wins and costs
        {"part": 1, "title": "The van sells at once",
         "chips": ["First request: 581 ms", "Memory: 95 MiB", "Requests per second: 5,411"],
         "show": CORE + ["shop"],
         "code": {"title": "The Quarkus guide, not the test Mac", "lines": [
             "               JVM    AOT cache  native",
             "first request  4,417  1,859        581",
             "  (ms)",
             "requests/s    13,265  12,389     5,411",
             "RSS (MiB)        304     240        95",
             "build          30 s   + training  3 to",
             "                                10 min"]},
         "beats": [
             B("Why not a normal shop? Because Rudy stops, opens the side, and sells at once.",
               mark=["van"], move=[["lv", "ping", 600], ["vb", "req", 1800]]),
             B("The Quarkus project measured one service in three ways. The test Mac did not measure this.",
               mark=["shop"], line=[0]),
             B("The native image answered its first request after five hundred eighty-one milliseconds. The JVM needed four thousand four hundred seventeen.",
               mark=["van"], line=[1], notes=[["left", "native: 581 ms", "mint"], ["right", "the JVM: 4,417 ms", "danger"]]),
             B("It used ninety-five mebibytes of memory, in place of three hundred four.",
               mark=["van"], line=[4]),
             B("The start is quick because the work is already done. No class loads, nothing is verified, and no interpreter runs.",
               mark=["factory"]),
         ]},
        {"part": 1, "title": "On a market day, the shop wins",
         "chips": ["59% fewer requests", "No JIT that learns", "A build of 4 to 8 GB"],
         "show": CORE + ["shop"],
         "code": {"title": "The costs, from the guides", "lines": [
             "requests/s:  5,411 native",
             "            13,265 JVM",
             "",
             "profile-guided optimization:",
             "  Oracle GraalVM only",
             "garbage collector: Serial",
             "  (G1: Oracle GraalVM on Linux)",
             "a build needs 4 to 8 GB"]},
         "beats": [
             B("But on a market day, the line gets long. A normal shop learns what its guests want, and it changes the shelves.",
               mark=["shop"]),
             B("At full load, the native image answers fifty-nine percent fewer requests. Five thousand four hundred eleven a second, in place of thirteen thousand two hundred sixty-five.",
               mark=["van"], line=[0, 1], notes=[["right", "59% fewer requests", "danger"]]),
             B("In the code, the JIT compiler of a JVM sees which way an if goes. It sees which class a call meets, and makes code for that case.",
               mark=["shop"]),
             B("The build of a native image never saw your program run, so it must make code for each case.",
               mark=["factory"]),
             B("Profile-guided optimization repairs part of this, but only Oracle GraalVM has it. The default garbage collector is Serial, with one thread.",
               mark=["factory"], line=[3, 4, 5, 6]),
             B("And a build needs four to eight gigabytes of memory. So most teams work with a JVM each day, and build the native image on a server.",
               mark=["factory"], line=[7]),
             B("For small villages, the van is the right choice. But Lottie still needs her lamp.",
               mark=["lottie"]),
         ]},
        # ---- part 2: reflection metadata
        {"part": 2, "title": "The lamp comes, and it has no plug",
         "chips": ["`Class.forName(typeName)`", "A constructor by its types", "Only the class is listed"],
         "show": CORE + ["list"],
         "set": {"list": {"rows": [{"mark": "ok"}, {}, {}]}},
         "code": {"title": "EventDecoder.java", "lines": [
             "Class<?> type =",
             "  Class.forName(typeName); // from data",
             "return type.getConstructor(",
             "    String.class, String.class,",
             "    long.class)",
             "  .newInstance(parcelId, depot,",
             "    weightGrams);"]},
         "beats": [
             B("So you write a list for the factory. It has one line: barn lamp.",
               mark=["list"], move=[["iv", "write", 700]]),
             B("The next van brings the lamp. Lottie takes it home, and it has no plug.",
               mark=["barn"], set={"list": {"rows": [{"mark": "ok"}, {"mark": "bad"}, {"mark": "bad"}]}},
               move=[["fv", "req", 300], ["vb", "req", 1500]], notes=[["left", "the class, no members", "danger"]]),
             B("In the code, the message reader finds a class by a name from data. That is reflection.",
               mark=["list"], line=[0, 1]),
             B("Then it gets a constructor with three parameter types, and makes the event. The plug of the lamp is this constructor.",
               mark=["lottie"], line=[2, 3, 4, 5, 6]),
             B("So the entry needs the class and this constructor. Later the code calls the method parcel ID by its name, so the entry needs it too.",
               mark=["list"]),
         ]},
        {"part": 2, "title": "One entry names the class and each member",
         "chips": ["`reachability-metadata.json`", "`<init>` is a constructor", "`parameterTypes`, also empty"],
         "flat": {"code": {"title": "META-INF/native-image/<groupId>/<artifactId>/reachability-metadata.json", "lines": [
             "{ \"reflection\": [ {",
             "    \"condition\": { \"typeReached\": \"tracker.EventDecoder\" },",
             "    \"type\": \"tracker.ParcelScanned\",",
             "    \"methods\": [",
             "      { \"name\": \"<init>\",",
             "        \"parameterTypes\": [\"java.lang.String\",",
             "                           \"java.lang.String\", \"long\"] },",
             "      { \"name\": \"parcelId\", \"parameterTypes\": [] } ] } ] }"]}},
         "beats": [
             B("The file is reachability metadata, in a folder of your JAR that has the group and the artifact of your library.",
               voice="The file is reachability metadata, in a folder of your jar that has the group and the artifact of your library."),
             B("The type is the class that data names.",
               line=[2]),
             B("A constructor has the name init. Here it lists the three parameter types.",
               line=[4, 5, 6]),
             B("Each method needs its parameter types, also when the list is empty.",
               line=[7]),
             B("The condition is optional. With it, the entry is active only after the program uses the event decoder.",
               line=[1]),
         ]},
        {"part": 2, "title": "An agent writes the list from a run",
         "chips": ["Four keys at the top", "The tracing agent", "It sees only what runs"],
         "show": CORE + ["list"],
         "set": {"list": LIST_OK},
         "code": {"title": "Keys, and the agent of GraalVM", "lines": [
             "top keys: reflection, resources,",
             "          foreign, comment",
             "",
             "java -agentlib:native-image-agent=\\",
             "  config-output-dir=build/ni \\",
             "  -jar tracker.jar"]},
         "beats": [
             B("Now the list names the lamp, the plug and the switch, and the next lamp works.",
               mark=["list"], move=[["iv", "write", 600]], notes=[["right", "<init> and parcelId listed", "mint"]]),
             B("The file has four keys at the top. Resources is for files in your JAR that the code opens by name.",
               mark=["list"], line=[0, 1]),
             B("Old pages on the internet show other keys, and the current schema refuses them.",
               mark=["list"], notes=[["left", "old keys: refused", "danger"]]),
             B("You do not have to write all of it by hand. GraalVM has an agent that watches a normal run, and writes the file.",
               mark=["factory"], line=[3, 4, 5]),
             B("It sees only what the run does, so run your tests with it. These rules are from the GraalVM documentation, and not from a build.",
               mark=["list"]),
             B("Lottie laughs, and then she asks for one more thing.",
               mark=["lottie"]),
         ]},
        # ---- part 3: proxies
        {"part": 3, "title": "A hook and a knife, in the wrong order",
         "chips": ["A dynamic proxy", "One handler gets all calls", "The build makes its class"],
         "show": CORE + ["tool"],
         "set": {"list": LIST_OK},
         "code": {"title": "A proxy entry", "lines": [
             "{ \"reflection\": [ { \"type\": {",
             "    \"proxy\": [",
             "      \"tracker.DepotClient\",",
             "      \"java.lang.AutoCloseable\"",
             "    ] } } ] }"]},
         "beats": [
             B("She wants a farm tool with two ends: first a hook, then a knife.",
               mark=["tool"]),
             B("You write the knife first, and then the hook. The factory makes exactly that, and it says nothing.",
               mark=["factory"], move=[["fv", "req", 1600]]),
             B("In the village, the handle is on the wrong end. Two parts in a different order are a different tool.",
               mark=["tool"], move=[["tv", "kill", 500]], notes=[["left", "the wrong order", "danger"]]),
             B("In the code, the tool is a proxy: an object that Java makes at run time. It has the interfaces that you name, and one handler gets all its calls.",
               mark=["tool"], notes=[["low", "the tool: a proxy", "sand"]]),
             B("Java makes a new class for each proxy, and a native image cannot make a class at run time. So the build must know the interfaces.",
               mark=["factory"]),
             B("The entry has a list of interfaces in place of a class name.",
               mark=["tool"], line=[1, 2, 3]),
         ]},
        {"part": 3, "title": "The order is part of the name",
         "chips": ["`ProxyOrderDemo`", "(A, B) is not (B, A)", "Libraries make proxies too"],
         "show": CORE + ["tool"],
         "code": {"title": "Output of ProxyOrderDemo", "lines": [
             "first : jdk.proxy1.$Proxy0",
             "        [DepotApi, AutoCloseable]",
             "second: jdk.proxy1.$Proxy1",
             "        [AutoCloseable, DepotApi]",
             "same class for (A, B) and (B, A)? false",
             "same class for (A, B) twice?      true",
             "OUT FOR DELIVERY PX-1042"]},
         "beats": [
             B("A demo makes three proxies from two interfaces on a normal JVM.",
               mark=["tool"], line=[0, 2]),
             B("The second proxy has the same two interfaces in another order, and it is another class.",
               mark=["tool"], line=[2, 3, 4], notes=[["left", "(B, A): another class", "danger"]]),
             B("The third one has the first order again, and Java used the first class again.",
               mark=["tool"], line=[5], notes=[["right", "(A, B) again: the same class", "mint"]]),
             B("So an entry with the wrong order is an entry for another class. The build accepts it, and the program fails when it makes the proxy.",
               mark=["factory"]),
             B("Often your own code makes no proxies. A library for web calls or for transactions does, so read its documentation first.",
               mark=["van"]),
             B("Many libraries have the metadata in their own JAR. For your own proxies, copy the order from the code.",
               mark=["tool"]),
         ]},
        # ---- part 4: the build is the first run
        {"part": 4, "title": "Each van has the time of the factory",
         "chips": ["`Instant.now()` in static code", "The image heap", "The build runs static code"],
         "show": CORE + ["clock"],
         "code": {"title": "InstanceInfo.java", "lines": [
             "static final Instant STARTED_AT =",
             "    Instant.now();",
             "static final Random JITTER =",
             "    new Random();",
             "",
             "// JITTER: a random wait before",
             "// a retry"]},
         "beats": [
             B("Rudy looks at his clock. It shows the time when the factory filled the van, and all your vans show that same time.",
               mark=["clock"], move=[["cv", "kill", 700]]),
             B("The factory also chose a lucky number for each van. Each van has the same number.",
               mark=["factory"], notes=[["left", "the same number", "danger"]]),
             B("In the code, static code normally runs at the first use of a class. A native build can run it earlier, in the build.",
               mark=["factory"]),
             B("The build stores the objects in the file, in a part with the name image heap. At the start, the objects are there.",
               mark=["van"], notes=[["low", "the image heap", "sand"]]),
             B("That is good for a table of postcodes. It is bad for the start time and for a random number.",
               mark=["clock"], line=[0, 1, 2, 3]),
             B("The random number gives a random wait before a retry. Then many copies do not all try again at the same moment.",
               mark=["clock"], line=[2, 3, 5, 6]),
         ]},
        {"part": 4, "title": "All copies wait sixty milliseconds",
         "chips": ["`BuildTimeInitDemo`, a model", "One time, in the build", "The same time, the same wait"],
         "show": CORE + ["clock"],
         "code": {"title": "Output of BuildTimeInitDemo", "lines": [
             "static code runs at each start:",
             "  ...T23:00:44.758537Z, wait 217 ms",
             "  ...T23:00:44.837574Z, wait 98 ms",
             "static code runs once, in the build:",
             "  ...T23:00:44.922255Z, wait 60 ms",
             "  ...T23:00:44.922255Z, wait 60 ms"]},
         "beats": [
             B("A demo models this with a normal JVM. First it starts a program two times.",
               mark=["van"], line=[0]),
             B("The two starts have two times, and two waits: two hundred seventeen and ninety-eight milliseconds.",
               mark=["clock"], line=[1, 2], notes=[["left", "each start: 217 and 98 ms", "mint"]]),
             B("Then one process runs the static code, and writes the objects into a file. Two later starts read this file.",
               mark=["factory"], line=[3]),
             B("Both starts have the same time and the same wait: sixty milliseconds.",
               mark=["clock"], line=[4, 5], notes=[["right", "both: wait 60 ms", "danger"]]),
             B("The time is wrong for each start, and the wait is not random. All copies of the service try again at the same moment.",
               mark=["van"]),
         ]},
        {"part": 4, "title": "Rudy sets the clock when he opens",
         "chips": ["GraalVM, Quarkus: when", "A `Random` stops the build", "`--initialize-at-run-time`"],
         "show": CORE + ["clock"],
         "code": {"title": "The repair", "lines": [
             "--initialize-at-run-time=\\",
             "    tracker.InstanceInfo",
             "",
             "// better: make the value in a",
             "// method that runs at the start"]},
         "beats": [
             B("When does a real build do this? GraalVM does it for most classes of the JDK, and for your classes only when it is safe.",
               mark=["factory"]),
             B("Quarkus does it for all classes.",
               mark=["factory"], notes=[["left", "Quarkus: all classes", "sand"]]),
             B("The build stops when it finds a random object among the stored objects. The documentation has no such check for a time.",
               mark=["clock"]),
             B("The repair is an option of the build: initialize this class at run time.",
               mark=["clock"], line=[0, 1]),
             B("A better repair is to make such values in a method that runs at the start. Now Rudy sets his clock when he opens the van.",
               mark=["clock"], set={"clock": {"ringing": True}}, line=[3, 4], notes=[["right", "make it at the start", "mint"]]),
             B("But who writes this long list for all the goods?",
               mark=["van"]),
         ]},
        # ---- part 5: Quarkus
        {"part": 5, "title": "A label on each thing writes the list",
         "chips": ["`@RegisterForReflection`", "`targets` for other teams", "`@RegisterForProxy`, in order"],
         "show": CORE + ["list"],
         "set": {"list": LIST_OK},
         "code": {"title": "Quarkus annotations", "lines": [
             "@RegisterForReflection",
             "public record ParcelScanned(",
             "  String parcelId, String depot,",
             "  long weightGrams) { }",
             "@RegisterForReflection(targets =",
             "  {DepotReply.class, DepotError.class})",
             "@RegisterForProxy(targets = {DepotClient",
             "  .class, AutoCloseable.class})"]},
         "beats": [
             B("You put a small label on each thing in the shop: take me along. The factory writes the list from the labels.",
               mark=["factory"], move=[["iv", "write", 700]]),
             B("In the code, Quarkus is a framework that does much of its work in the build. The label is an annotation, and Quarkus writes the entry.",
               mark=["list"], line=[0], notes=[["low", "the label: an annotation", "sand"]]),
             B("Each library comes as an extension, and the extension knows its own classes. So you list only your own classes.",
               mark=["factory"]),
             B("For a class that you can change, put the annotation on it.",
               mark=["list"], line=[0, 1, 2, 3]),
             B("For the classes of another team, name them as targets on an empty class of your own.",
               mark=["list"], line=[4, 5]),
             B("A second annotation registers a proxy. Keep the order of its interfaces.",
               mark=["list"], line=[6, 7]),
         ]},
        {"part": 5, "title": "One van drives to a test village first",
         "chips": ["`./mvnw verify -Dnative`", "`--exact-reachability-metadata`", "Only a test finds a gap"],
         "show": CORE + ["village"],
         "code": {"title": "Quarkus guide, not run here", "lines": [
             "# files in the JAR, application.properties",
             "quarkus.native.resources.includes=\\",
             "  templates/**",
             "",
             "# test the real binary",
             "./mvnw verify -Dnative",
             "# with the build option",
             "--exact-reachability-metadata"]},
         "beats": [
             B("Files in the JAR need one line in the application properties.",
               mark=["factory"], line=[0, 1, 2]),
             B("Quarkus four takes only the file reachability metadata. Do not copy the old file names from old pages.",
               mark=["factory"]),
             B("But one label can be missing. So the first van drives to a test village, and you ask for each thing.",
               mark=["village"], move=[["wv", "req", 1000], ["wv", "req", 2200]]),
             B("In the code, this command builds the binary, and runs your integration tests with it. These tests start the program and send requests.",
               mark=["village"], line=[4, 5], notes=[["left", "test the real binary", "mint"]]),
             B("With the exact option, a missing entry gives a clear error at the first use. No Quarkus ran in this lab.",
               mark=["village"], line=[6, 7], notes=[["right", "a clear error", "sand"]]),
             B("That evening, the lamp shines in the barn, and a small calf stands up.",
               mark=["barn"], set={"barn": {"lit": True, "calf": True}}, move=[["vb", "req", 300]]),
             B("In your code, look for a class whose name comes only from data. Also look for a static final field with now, random or get env.",
               mark=["lottie"]),
         ]},
    ],
}

out = ROOT / "content/story/boot-03.json"
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
