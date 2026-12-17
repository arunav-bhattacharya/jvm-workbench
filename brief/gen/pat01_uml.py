"""UML class diagrams of lesson pat-01 (brief/gen/flat.py), for the lesson page (brief/gen/pat01.py), the "In the code"
beats of its lesson diagram (brief/gen/pat01_stage.py) and the UML steps of its story (brief/gen/pat01_story.py).
wide: the wide drawing (700 wide); else the phone drawing (340 wide, the same classes, stacked, short rows)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from flat import uml


# Singleton, the racy form of LazyRaceDemo: two client threads call one static getter of PriceList.
def singleton(wide, w=None, h=None, mark=("single",)):
    at = ({"a": (150, 65), "b": (550, 65), "single": (350, 235)} if wide
          else {"a": (85, 50), "b": (255, 50), "single": (170, 215)})
    rows = (["- racy: PriceList  {static}"], ["- PriceList()", "+ racyGet(): PriceList  {static}"]) if wide \
        else (["- racy  {static}"], ["- PriceList()", "+ racyGet()  {static}"])
    return uml([
        {"id": "a", "name": "Thread A", "st": "client", "x": at["a"][0], "y": at["a"][1], "methods": ["run()"]},
        {"id": "b", "name": "Thread B", "st": "client", "x": at["b"][0], "y": at["b"][1], "methods": ["run()"]},
        {"id": "single", "name": "PriceList", "st": "singleton", "x": at["single"][0], "y": at["single"][1],
         "fields": rows[0], "methods": rows[1]}],
        [{"id": "ga", "from": "a", "to": "single", "kind": "uses", "label": "racyGet()"},
         {"id": "gb", "from": "b", "to": "single", "kind": "uses", "label": "racyGet()"}],
        label="UML class diagram of Singleton: two client threads use PriceList, which has a private constructor, a static field and one static getter.",
        w=w or (700 if wide else 340), h=h or (320 if wide else 310), mark=mark)


# The JVM builds the one instance: the holder idiom of FirstUse, and the enum with one constant.
def holder(wide, w=None, h=None, mark=("holder",)):
    if wide:
        cl = [{"id": "client", "name": "OrderThread", "st": "client", "x": 120, "y": 75, "methods": ["run()"]},
              {"id": "single", "name": "PriceList", "x": 380, "y": 75,
               "methods": ["- PriceList()", "+ getInstance(): PriceList", "+ currency(): String"]},
              {"id": "holder", "name": "Holder", "st": "private static class", "x": 380, "y": 255,
               "fields": ["INSTANCE = new PriceList()"]},
              {"id": "enum", "name": "OrderNumbers", "st": "enum", "x": 600, "y": 250,
               "fields": ["INSTANCE"], "methods": ["next(): long"]}]
    else:
        cl = [{"id": "single", "name": "PriceList", "x": 170, "y": 60,
               "methods": ["- PriceList()", "+ getInstance()", "+ currency()"]},
              {"id": "holder", "name": "Holder", "st": "private static class", "x": 170, "y": 215,
               "fields": ["INSTANCE: PriceList"]},
              {"id": "enum", "name": "OrderNumbers", "st": "enum", "x": 170, "y": 335,
               "fields": ["INSTANCE"]}]
    ln = [{"id": "init", "from": "single", "to": "holder", "kind": "depends", "label": "first getInstance()" if wide else "first use"}]
    if wide:
        ln.insert(0, {"id": "get", "from": "client", "to": "single", "kind": "uses"})
    return uml(cl, ln, label="UML class diagram of the holder idiom: only getInstance of PriceList touches the private class Holder, so the JVM builds INSTANCE at that call. The enum OrderNumbers has one constant.",
               w=w or (700 if wide else 340), h=h or (325 if wide else 385), mark=mark)


# Dependency injection, PassItIn: main makes OrderPricer and gives it a Prices; the real list and a test lambda implement it.
def pass_in(wide, w=None, h=None, mark=("pricer.OrderPricer",)):
    if wide:
        at = {"main": (110, 70), "pricer": (380, 70), "prices": (380, 225), "shop": (200, 330), "fake": (560, 330)}
        pr = (["- prices: Prices"], ["+ OrderPricer(prices)", "+ totalCents(basket): long"])
    else:
        at = {"main": (170, 35), "pricer": (170, 170), "prices": (170, 310), "shop": (85, 415), "fake": (255, 415)}
        pr = (["- prices: Prices"], ["+ OrderPricer(prices)", "+ totalCents(basket)"])
    return uml([
        {"id": "main", "name": "main()", "st": "client", "x": at["main"][0], "y": at["main"][1]},
        {"id": "pricer", "name": "OrderPricer", "x": at["pricer"][0], "y": at["pricer"][1], "fields": pr[0], "methods": pr[1]},
        {"id": "prices", "name": "Prices", "st": "interface", "x": at["prices"][0], "y": at["prices"][1],
         "methods": ["priceOf(code): long"]},
        {"id": "shop", "name": "PriceList", "x": at["shop"][0], "y": at["shop"][1], "methods": ["priceOf(code)"]},
        {"id": "fake", "name": "code -> 450", "st": "a test", "x": at["fake"][0], "y": at["fake"][1]}],
        [{"id": "new", "from": "main", "to": "pricer", "kind": "depends", "label": "new"},
         {"id": "has", "from": "pricer", "to": "prices", "kind": "has"},
         {"id": "i1", "from": "shop", "to": "prices", "kind": "implements"},
         {"id": "i2", "from": "fake", "to": "prices", "kind": "implements"}],
        label="UML class diagram of dependency injection: main makes OrderPricer, which has a field of the interface Prices; the price list and a test lambda implement Prices.",
        w=w or (700 if wide else 340), h=h or (380 if wide else 455), mark=mark)
