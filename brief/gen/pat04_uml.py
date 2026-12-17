"""UML class diagrams of lesson pat-04 (brief/gen/flat.py), for the lesson page (brief/gen/pat04.py), the "In the code"
beats of its lesson diagram (brief/gen/pat04_stage.py) and the UML steps of its story (brief/gen/pat04_story.py).
wide: the wide drawing (700 wide); else the phone drawing (340 wide, the same classes, stacked, short rows)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from flat import uml


# Adapter of XmlAdapterDemo: the shop code uses the port Courier; OldCourierAdapter implements it, has the
# OldCourierClient, and throws CourierUnavailable in place of its IOException.
def adapter(wide, w=None, h=None, mark=("adapter",)):
    if wide:
        cl = [{"id": "client", "name": "Shop code", "st": "client", "x": 100, "y": 70, "methods": ["courier.book(...)"]},
              {"id": "port", "name": "Courier", "st": "interface: the port", "x": 350, "y": 70, "methods": ["book(address, grams)"]},
              {"id": "adapter", "name": "OldCourierAdapter", "st": "adapter", "x": 350, "y": 245,
               "fields": ["- old: OldCourierClient"], "methods": ["+ book(address, grams)"]},
              {"id": "adaptee", "name": "OldCourierClient", "st": "outside program", "x": 598, "y": 245,
               "methods": ["submit(xml): String", "throws IOException"]},
              {"id": "exc", "name": "CourierUnavailable", "st": "our exception", "x": 350, "y": 395, "methods": ["a RuntimeException"]}]
    else:
        cl = [{"id": "port", "name": "Courier", "st": "interface", "x": 80, "y": 45, "methods": ["book(...)"]},
              {"id": "exc", "name": "CourierUnavailable", "st": "our exception", "x": 250, "y": 40},
              {"id": "adapter", "name": "OldCourierAdapter", "st": "adapter", "x": 170, "y": 205,
               "fields": ["- old"], "methods": ["+ book(...)"]},
              {"id": "adaptee", "name": "OldCourierClient", "st": "outside program", "x": 170, "y": 355,
               "methods": ["submit(xml)", "throws IOException"]}]
    ln = [{"id": "impl", "from": "adapter", "to": "port", "kind": "implements"},
          {"id": "has", "from": "adapter", "to": "adaptee", "kind": "has"},
          {"id": "throws", "from": "adapter", "to": "exc", "kind": "depends", "label": "throws"}]
    if wide:
        ln.insert(0, {"id": "use", "from": "client", "to": "port", "kind": "uses"})
    return uml(cl, ln, label="UML class diagram of Adapter: the shop code uses the port Courier; OldCourierAdapter implements it, has the OldCourierClient, and throws CourierUnavailable.",
               w=w or (700 if wide else 340), h=h or (450 if wide else 420), mark=mark)


# Facade of FrontDeskDemo: the callers call FrontDesk.order, which uses Stock, Vans and Notifier in a fixed order.
def facade(wide, w=None, h=None, mark=("desk",)):
    if wide:
        at = {"web": (85, 120), "counter": (85, 290), "desk": (330, 205), "stock": (585, 70), "vans": (585, 215), "notifier": (585, 350)}
        rows = {"stock": ["reserve(product)", "release(product)"], "vans": ["book(product, address)"], "notifier": ["send(to, message)"]}
    else:
        at = {"web": (85, 30), "counter": (255, 30), "desk": (170, 150), "stock": (85, 315), "vans": (255, 315), "notifier": (170, 435)}
        rows = {"stock": ["reserve()", "release()"], "vans": ["book()"], "notifier": ["send()"]}
    cl = [{"id": "web", "name": "Website", "st": "caller"},
          {"id": "counter", "name": "Shop counter", "st": "caller"},
          {"id": "desk", "name": "FrontDesk", "st": "facade", "fields": ["stock, vans, notifier"], "methods": ["+ order(...): String"]},
          {"id": "stock", "name": "Stock", "st": "interface", "methods": rows["stock"]},
          {"id": "vans", "name": "Vans", "st": "interface", "methods": rows["vans"]},
          {"id": "notifier", "name": "Notifier", "st": "interface", "methods": rows["notifier"]}]
    for c in cl:
        c["x"], c["y"] = at[c["id"]]
    return uml(cl, [{"id": "u1", "from": "web", "to": "desk", "kind": "uses"},
                    {"id": "u2", "from": "counter", "to": "desk", "kind": "uses"},
                    {"id": "s1", "from": "desk", "to": "stock", "kind": "uses", "label": "1, 3"},
                    {"id": "s2", "from": "desk", "to": "vans", "kind": "uses", "label": "2"},
                    {"id": "s3", "from": "desk", "to": "notifier", "kind": "uses", "label": "4"}],
               label="UML class diagram of Facade: the website and the shop counter call FrontDesk.order, which uses Stock, Vans and Notifier in a fixed order.",
               w=w or (700 if wide else 340), h=h or (410 if wide else 480), mark=mark)


# Ports and adapters of PortsDemo: the Desk knows one port, Store; each outside program has its own adapter.
def ports(wide, w=None, h=None, mark=("store",)):
    if wide:
        at = {"desk": (115, 70), "store": (350, 70), "olds": (210, 230), "news": (490, 230), "oldp": (210, 390), "newp": (490, 390)}
        rows = {"desk": ["order(product, kilos)"], "store": ["reserve(p, kilos)"], "olds": ["reserve(...): Answer"], "news": ["reserve(...): Answer"],
                "oldp": ["hold(item, weight): String"], "newp": ["book(item, grams): long", "throws TimeoutException"]}
    else:
        at = {"desk": (170, 35), "store": (170, 150), "olds": (85, 265), "news": (255, 265), "oldp": (85, 415), "newp": (255, 415)}
        rows = {"desk": [], "store": ["reserve(...)"], "olds": ["reserve(...)"], "news": ["reserve(...)"],
                "oldp": ["hold(item, w)"], "newp": ["book(item, g)", "throws Timeout"]}
    cl = [{"id": "desk", "name": "Desk", "st": "the shop"},
          {"id": "store", "name": "Store", "st": "interface: the port" if wide else "interface"},
          {"id": "olds", "name": "OldStore", "st": "adapter"},
          {"id": "news", "name": "NewStore", "st": "adapter"},
          {"id": "oldp", "name": "OldProgram", "st": "outside program"},
          {"id": "newp", "name": "NewProgram", "st": "outside program"}]
    for c in cl:
        c["x"], c["y"] = at[c["id"]]
        c["methods"] = rows[c["id"]]
    return uml(cl, [{"id": "use", "from": "desk", "to": "store", "kind": "uses"},
                    {"id": "i1", "from": "olds", "to": "store", "kind": "implements"},
                    {"id": "i2", "from": "news", "to": "store", "kind": "implements"},
                    {"id": "h1", "from": "olds", "to": "oldp", "kind": "has", "label": "00|H, 51|"},
                    {"id": "h2", "from": "news", "to": "newp", "kind": "has", "label": "-1, timeout"}],
               label="UML class diagram of ports and adapters: the Desk uses the port Store; OldStore and NewStore implement it, and each one has its own outside program.",
               w=w or (700 if wide else 340), h=h or (445 if wide else 470), mark=mark)
