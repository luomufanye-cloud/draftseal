import sys
from types import ModuleType, SimpleNamespace

import pytest

from luomu_cad.cad import CAD


class FakeDocument:
    FullName = "C:/drawings/example.dwg"
    Name = "example.dwg"

    def GetVariable(self, name):
        return {"CMDNAMES": "", "INSUNITS": 4, "LWDEFAULT": 25}[name]


class FakeApp:
    HWND = 123

    def __init__(self):
        self.ActiveDocument = FakeDocument()
        self.Documents = [self.ActiveDocument]


@pytest.fixture
def live(tmp_path, monkeypatch):
    app = FakeApp()
    cad = CAD(tmp_path, attach=lambda _: app)
    token = cad.connect()["document_token"]
    monkeypatch.setenv("LUOMU_CAD_LIVE_WRITES", "1")
    pythoncom = ModuleType("pythoncom")
    pythoncom.VT_ARRAY = 8192
    pythoncom.VT_R8 = 5
    win32 = ModuleType("win32com")
    client = ModuleType("win32com.client")
    client.VARIANT = lambda _, values: tuple(values)
    win32.client = client
    monkeypatch.setitem(sys.modules, "pythoncom", pythoncom)
    monkeypatch.setitem(sys.modules, "win32com", win32)
    monkeypatch.setitem(sys.modules, "win32com.client", client)
    doc = app.ActiveDocument
    objects, calls = {}, []

    def entity(handle, kind, owner="MS"):
        item = SimpleNamespace(Handle=handle, ObjectName=kind, OwnerID=owner, Layer="WALL")
        item.Move = lambda a, b: calls.append(("move", handle, a, b))
        item.Delete = lambda: (calls.append(("erase", handle)), objects.pop(handle))
        objects[handle] = item

    for handle, kind in (("L1", "AcDbLine"), ("T1", "AcDbText"), ("H1", "AcDbHatch"), ("D1", "AcDbRotatedDimension")):
        entity(handle, kind)
    entity("LAYER", "AcDbLayerTableRecord", owner="LAYERS")
    entity("PS", "AcDbLine", owner="PAPER")

    class Model:
        ObjectID = "MS"

        @property
        def Count(self):
            return sum(o.OwnerID == "MS" for o in objects.values())

    doc.ModelSpace = Model()
    doc.HandleToObject = lambda handle: objects[handle]
    return cad, token, objects, calls


def test_move_shifts_named_entities_hatch_and_dimension_first(live):
    cad, token, objects, calls = live
    result = cad.mutate("mv-1", token, "move", {"handles": ["L1", "H1", "T1", "D1"], "delta": [0, -290]})
    assert result["ok"] and result["handle"] is None and result["delta"] == [0.0, -290.0]
    assert [c[1] for c in calls] == ["H1", "D1", "L1", "T1"]
    assert all(c[2] == (0.0, 0.0, 0.0) and c[3] == (0.0, -290.0, 0.0) for c in calls)
    assert cad.mutate("mv-1", token, "move", {"handles": ["L1", "H1", "T1", "D1"], "delta": [0, -290]})["replayed"]
    assert len(calls) == 4


def test_erase_records_what_was_removed_and_checks_count(live):
    cad, token, objects, calls = live
    result = cad.mutate("er-1", token, "erase", {"handles": ["H1", "L1"]})
    assert calls == [("erase", "H1"), ("erase", "L1")] and "H1" not in objects
    assert result["erased"] == [{"handle": "H1", "entity_type": "AcDbHatch", "layer": "WALL"},
                                {"handle": "L1", "entity_type": "AcDbLine", "layer": "WALL"}]


def test_erase_count_mismatch_leaves_write_uncertain(live):
    cad, token, objects, calls = live
    objects["L1"].Delete = lambda: calls.append(("erase", "L1"))  # COM returned but nothing was removed
    with pytest.raises(RuntimeError, match="ERASE_READBACK_FAILED"):
        cad.mutate("er-2", token, "erase", {"handles": ["L1"]})
    with pytest.raises(ValueError, match="WRITE_UNCERTAIN"):
        cad.mutate("er-2", token, "erase", {"handles": ["L1"]})


@pytest.mark.parametrize("operation,arguments", [
    ("erase", {"handles": []}),
    ("erase", {"handles": "L1"}),
    ("erase", {"handles": ["L1", "L1"]}),
    ("erase", {"handles": ["L%d" % i for i in range(201)]}),
    ("erase", {"handles": ["LAYER"]}),
    ("erase", {"handles": ["PS"]}),
    ("erase", {"handles": ["L1"], "layer": "0"}),
    ("move", {"handles": ["L1"]}),
    ("move", {"handles": ["L1"], "delta": [0, 0]}),
    ("move", {"handles": ["L1"], "delta": [0, 0, 5]}),
    ("move", {"handles": ["PS"], "delta": [10, 0]}),
])
def test_bad_move_or_erase_requests_never_start_a_write(live, operation, arguments):
    cad, token, objects, calls = live
    with pytest.raises(ValueError):
        cad.mutate("bad", token, operation, arguments)
    assert cad.journal.get("bad") is None and not calls
