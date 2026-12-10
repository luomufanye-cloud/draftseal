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
    for name in ("pythoncom", "win32com", "win32com.client"):
        monkeypatch.setitem(sys.modules, name, ModuleType(name))
    doc = app.ActiveDocument
    objects, layers = {}, [SimpleNamespace(Name="0"), SimpleNamespace(Name="WALL")]

    class Layers(list):
        def Add(self, name):
            # Mirrors AutoCAD 2021+ early binding: no layer.Color, colour lives on a TrueColor object.
            layer = SimpleNamespace(Name=name, Handle="L%d" % len(self), ObjectName="AcDbLayerTableRecord",
                                    TrueColor=SimpleNamespace(ColorIndex=7), Lineweight=-3)
            self.append(layer)
            objects[layer.Handle] = layer
            return layer

        def Item(self, name):
            return next(layer for layer in self if layer.Name == name)

    doc.Layers = Layers(layers)
    doc.ModelSpace = SimpleNamespace()
    doc.HandleToObject = lambda handle: objects[handle]
    return cad, token, doc


def test_layer_creates_named_layer_with_pen_and_colour(live):
    cad, token, doc = live
    result = cad.mutate("lay-1", token, "layer", {"name": "FURNITURE", "color": 8, "lineweight": 13})
    layer = doc.Layers.Item("FURNITURE")
    assert result["entity_type"] == "AcDbLayerTableRecord" and layer.TrueColor.ColorIndex == 8 and layer.Lineweight == 13
    assert not hasattr(layer, "Color")
    assert cad.mutate("lay-1", token, "layer", {"name": "FURNITURE", "color": 8, "lineweight": 13})["replayed"]
    assert len(doc.Layers) == 3


@pytest.mark.parametrize("arguments", [
    {"name": "wall", "color": 8, "lineweight": 13},
    {"name": "A/B", "color": 8, "lineweight": 13},
    {"name": " X", "color": 8, "lineweight": 13},
    {"name": "", "color": 8, "lineweight": 13},
    {"name": "X", "color": 0, "lineweight": 13},
    {"name": "X", "color": 256, "lineweight": 13},
    {"name": "X", "color": True, "lineweight": 13},
    {"name": "X", "color": 8, "lineweight": 12},
    {"name": "X", "color": 8, "lineweight": -3},
    {"name": "X", "color": 8},
    {"name": "X", "color": 8, "lineweight": 13, "linetype": "DASHED"},
])
def test_bad_layer_requests_never_start_a_write(live, arguments):
    cad, token, doc = live
    with pytest.raises(ValueError):
        cad.mutate("bad", token, "layer", arguments)
    assert cad.journal.get("bad") is None and len(doc.Layers) == 2
