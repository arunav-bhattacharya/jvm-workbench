"""UML class diagrams of lesson pat-02 (brief/gen/flat.py), for the lesson page (brief/gen/pat02.py), the "In the code"
beats of its lesson diagram (brief/gen/pat02_stage.py) and the UML steps of its story (brief/gen/pat02_story.py).
wide: the wide drawing (700 wide); else the phone drawing (340 wide, the same roles, stacked, short rows)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from flat import uml


# Factory Method of MessengerFactory: the subclass form of the book (NoticesWithHook, FakeNotices) and the function form
# (OrderNotices with a Supplier). Both use the product Messenger.
def factory_method(wide, w=None, h=None, mark=("creator.createMessenger",)):
    at = ({"creator": (135, 70), "notices": (565, 70), "fakeN": (135, 245), "product": (370, 225), "fakeM": (260, 370), "smsM": (510, 370)}
          if wide else
          {"creator": (100, 55), "notices": (268, 55), "fakeN": (85, 335), "product": (185, 205), "fakeM": (260, 335), "smsM": (290, 335)})
    cr = ["# createMessenger()", "+ orderLeft(customer)"] if wide else ["createMessenger()", "orderLeft()"]
    no = ["messengers: Supplier", "orderLeft(customer)"] if wide else ["messengers", "orderLeft()"]
    cl = [{"id": "creator", "name": "NoticesWithHook", "st": "abstract", "methods": cr},
          {"id": "notices", "name": "OrderNotices", "st": "record", "fields": no[:1], "methods": no[1:]},
          {"id": "fakeN", "name": "FakeNotices", "methods": ["# createMessenger()"] if wide else []},
          {"id": "product", "name": "Messenger", "st": "interface", "methods": ["send(to, text): String" if wide else "send(to, text)"]},
          {"id": "fakeM", "name": "FakeMessenger", "methods": ["send(to, text)"] if wide else []},
          {"id": "smsM", "name": "SmsMessenger", "methods": ["send(to, text)"] if wide else []}]
    ln = [{"id": "ext", "from": "fakeN", "to": "creator", "kind": "extends"},
          {"id": "use", "from": "creator", "to": "product", "kind": "uses", "label": "send()" if wide else None},
          {"id": "use2", "from": "notices", "to": "product", "kind": "uses", "label": "get()" if wide else None},
          {"id": "i1", "from": "fakeM", "to": "product", "kind": "implements"},
          {"id": "i2", "from": "smsM", "to": "product", "kind": "implements"},
          {"id": "new", "from": "fakeN", "to": "fakeM", "kind": "depends", "label": "new" if wide else None}]
    if not wide:  # the phone drawing: the two creators and the product, with one concrete product
        cl = [c for c in cl if c["id"] != "smsM"]
        ln = [l for l in ln if l["id"] not in ("i2",)]
    for c in cl:
        c["x"], c["y"] = at[c["id"]]
    ln = [{k: v for k, v in l.items() if v is not None} for l in ln]
    return uml(cl, ln, label="UML class diagram of Factory Method: FakeNotices extends the abstract NoticesWithHook and makes a FakeMessenger; "
                             "the record OrderNotices gets a Supplier in place of a subclass. Both use the interface Messenger.",
               w=w or (700 if wide else 340), h=h or (415 if wide else 380), mark=mark)


# Abstract Factory of CourierFamilies: ship() uses CourierServices, which makes a Booker and a Tracker of one company.
def abstract_factory(wide, w=None, h=None, mark=("af",)):
    if wide:
        cl = [{"id": "client", "name": "ship()", "st": "client", "x": 105, "y": 75, "methods": ["services.booker()"]},
              {"id": "af", "name": "CourierServices", "st": "interface", "x": 350, "y": 75,
               "methods": ["+ booker(): Booker", "+ tracker(): Tracker"]},
              {"id": "booker", "name": "Booker", "st": "interface", "x": 600, "y": 50, "methods": ["book(id, grams)"]},
              {"id": "tracker", "name": "Tracker", "st": "interface", "x": 600, "y": 170, "methods": ["track(ref)"]},
              {"id": "company", "name": "CompanyServices", "st": "record", "x": 225, "y": 275, "fields": ["- company: String", "- prefix: String"]},
              {"id": "fake", "name": "FakeServices", "st": "record", "x": 450, "y": 275, "methods": ["booker(), tracker()"]}]
        ln = [{"id": "use", "from": "client", "to": "af", "kind": "uses"}]
    else:
        cl = [{"id": "booker", "name": "Booker", "st": "interface", "x": 85, "y": 45, "methods": ["book(id, grams)"]},
              {"id": "tracker", "name": "Tracker", "st": "interface", "x": 255, "y": 45, "methods": ["track(ref)"]},
              {"id": "af", "name": "CourierServices", "st": "interface", "x": 170, "y": 205,
               "methods": ["+ booker()", "+ tracker()"]},
              {"id": "company", "name": "CompanyServices", "x": 85, "y": 345, "fields": ["- company", "- prefix"]},
              {"id": "fake", "name": "FakeServices", "x": 255, "y": 345}]
        ln = []
    ln += [{"id": "i1", "from": "company", "to": "af", "kind": "implements"},
           {"id": "i2", "from": "fake", "to": "af", "kind": "implements"},
           {"id": "mb", "from": "af", "to": "booker", "kind": "uses", "label": "makes"},
           {"id": "mt", "from": "af", "to": "tracker", "kind": "uses", "label": "makes"}]
    return uml(cl, ln, label="UML class diagram of Abstract Factory: ship uses the interface CourierServices, which makes a Booker and a Tracker of one company; "
                             "CompanyServices and FakeServices implement it.",
               w=w or (700 if wide else 340), h=h or (335 if wide else 395), mark=mark)
