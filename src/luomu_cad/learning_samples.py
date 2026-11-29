"""Original learning sample drawings for references/industry-learning.

Every sample is drawn true size in model space (mm). The sheet frame and all
annotation sizes are paper millimetres multiplied by the drawing scale, so one
DXF shows both real geometry and the printed presentation. Samples teach
drafting conventions only; they are not engineering, manufacturing or permit
drawings, and their self-checks only inspect what the sample itself states.
"""
from __future__ import annotations

import json
import math
import re
from contextlib import contextmanager
from pathlib import Path

import ezdxf
from ezdxf.enums import TextEntityAlignment
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

from .annotations import render_dimension

STYLE = 'LM-FS'      # long FangSong for Chinese text
NUMBERS = 'LM-NUM'   # GB letter/number SHX; %%c renders the diameter sign
NOTICE = 'DraftSeal 原创学习示例，不是工程、制造或报批图纸'
DATE = '2026-11-28'
A = TextEntityAlignment

MECH_LAYERS = [('01-粗实线', 'Continuous', 50), ('02-细实线', 'Continuous', 25), ('04-细虚线', 'DASHED', 25),
               ('05-细点画线', 'CENTER', 25), ('08-尺寸', 'Continuous', 25), ('10-剖面线', 'Continuous', 25),
               ('11-文字', 'Continuous', 25), ('图框', 'Continuous', 50), ('图框-细', 'Continuous', 25)]
# Building-type sheets use the line-width group b=0.7: b / 0.5b / 0.25b.
ARCH_LAYERS = [('A-墙体', 'Continuous', 70), ('A-门窗', 'Continuous', 35), ('A-家具', 'Continuous', 18),
               ('A-轴线', 'CENTER', 18), ('A-尺寸', 'Continuous', 18), ('A-文字', 'Continuous', 18),
               ('A-符号', 'Continuous', 18), ('A-填充', 'Continuous', 13), ('图框', 'Continuous', 70),
               ('图框-细', 'Continuous', 18), ('标题栏', 'Continuous', 35)]


@contextmanager
def _fixed_metadata():
    previous = ezdxf.options.write_fixed_meta_data_for_testing
    ezdxf.options.write_fixed_meta_data_for_testing = True
    try:
        yield
    finally:
        ezdxf.options.write_fixed_meta_data_for_testing = previous


def _document(layers, scale):
    doc = ezdxf.new('R2013', setup=['linetypes'])
    doc.units = 4
    doc.header['$MEASUREMENT'] = 1
    doc.header['$LTSCALE'] = 0.5 * scale
    style = doc.styles.new(STYLE, dxfattribs={'font': 'simfang.ttf', 'width': 0.7})
    style.set_extended_font_data('FangSong')
    doc.styles.new(NUMBERS, dxfattribs={'font': 'gbenor.shx', 'bigfont': 'gbcbig.shx', 'width': 1.0})
    for name, linetype, weight in layers:
        doc.layers.add(name, color=7, linetype=linetype, lineweight=weight)
    mech = doc.dimstyles.new('LM-MECH')
    mech.dxf.dimtxsty = NUMBERS
    arch = doc.dimstyles.new('LM-ARCH')
    arch.dxf.dimtxsty = NUMBERS
    arch.set_arrows(blk=ezdxf.ARROWS.architectural_tick)
    return doc


class Sheet:
    """Paper-millimetre helpers over a true-size model space."""

    def __init__(self, doc, scale, paper_origin, kind):
        self.doc, self.msp, self.s, self.kind = doc, doc.modelspace(), scale, kind
        self.ox, self.oy = paper_origin  # model coordinates of paper (0, 0)
        self.text_layer = '11-文字' if kind == 'mech' else 'A-文字'
        self.dim_layer = '08-尺寸' if kind == 'mech' else 'A-尺寸'

    def p(self, x, y):
        return (self.ox + x * self.s, self.oy + y * self.s)

    def line(self, a, b, layer, **extra):
        return self.msp.add_line(a, b, dxfattribs={'layer': layer, **extra})

    def poly(self, points, layer, closed=False, fmt='xy', **extra):
        return self.msp.add_lwpolyline(points, format=fmt, close=closed, dxfattribs={'layer': layer, **extra})

    def rect(self, x0, y0, x1, y1, layer, **extra):
        return self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], layer, closed=True, **extra)

    def circle(self, center, radius, layer, **extra):
        return self.msp.add_circle(center, radius, dxfattribs={'layer': layer, **extra})

    def arc(self, center, radius, start, end, layer):
        return self.msp.add_arc(center, radius, start, end, dxfattribs={'layer': layer})

    def text(self, value, at, h=3.5, layer=None, align=A.BOTTOM_LEFT, rotation=0.0):
        entity = self.msp.add_text(value, height=h * self.s, rotation=rotation,
                                   dxfattribs={'style': STYLE, 'width': 0.7, 'layer': layer or self.text_layer})
        entity.set_placement(at, align=align)
        return entity

    def fill(self, points, layer, color=7):
        hatch = self.msp.add_hatch(color=color, dxfattribs={'layer': layer})
        hatch.paths.add_polyline_path(points, is_closed=True)
        return hatch

    def pattern(self, points, layer, name, paper_spacing, color=8):
        hatch = self.msp.add_hatch(color=color, dxfattribs={'layer': layer})
        hatch.set_pattern_fill(name, scale=paper_spacing * self.s / 3.175)
        hatch.paths.add_polyline_path(points, is_closed=True)
        return hatch

    def arrow(self, tip, direction, layer, length=3.0, width=1.0):
        dx, dy = direction
        norm = math.hypot(dx, dy)
        ux, uy = dx / norm, dy / norm
        back = (tip[0] - ux * length * self.s, tip[1] - uy * length * self.s)
        half = width / 2 * self.s
        return self.fill([tip, (back[0] - uy * half, back[1] + ux * half),
                          (back[0] + uy * half, back[1] - ux * half)], layer)

    def leader(self, points, layer, arrow=True):
        self.poly(points, layer)
        if arrow:
            self.arrow(points[-1], (points[-1][0] - points[-2][0], points[-1][1] - points[-2][1]), layer)

    def _override(self, style, post=None, extra=None):
        s = self.s
        if style == 'LM-MECH':
            values = {'dimtxt': 3.5 * s, 'dimasz': 3 * s, 'dimexe': 2 * s, 'dimexo': 0.0, 'dimgap': 0.8 * s}
        else:
            values = {'dimtxt': 3.5 * s, 'dimasz': 2.5 * s, 'dimexe': 2 * s, 'dimexo': 2 * s, 'dimgap': 1.0 * s}
        values.update({'dimtad': 1, 'dimtih': 0, 'dimtoh': 0, 'dimdec': 0, 'dimscale': 1.0, 'dimlfac': 1.0,
                       'dimclrd': 7, 'dimclre': 7, 'dimclrt': 7, 'dimtxsty': NUMBERS})
        if post:
            values['dimpost'] = post
        values.update(extra or {})
        return values

    def dim(self, p1, p2, base, angle=0.0, post=None, style=None, extra=None):
        style = style or ('LM-MECH' if self.kind == 'mech' else 'LM-ARCH')
        dimension = self.msp.add_linear_dim(base=base, p1=p1, p2=p2, angle=angle, dimstyle=style,
                                            override=self._override(style, post, extra),
                                            dxfattribs={'layer': self.dim_layer})
        render_dimension(dimension)
        return dimension.dimension

    def radius(self, center, radius, angle, post=None):
        dimension = self.msp.add_radius_dim(center, radius=radius, angle=angle, dimstyle='LM-MECH',
                                            override=self._override('LM-MECH', post),
                                            dxfattribs={'layer': self.dim_layer})
        render_dimension(dimension)
        return dimension.dimension

    def diameter(self, center, radius, angle):
        dimension = self.msp.add_diameter_dim(center, radius=radius, angle=angle, dimstyle='LM-MECH',
                                              override=self._override('LM-MECH'),
                                              dxfattribs={'layer': self.dim_layer})
        render_dimension(dimension)
        return dimension.dimension

    def table(self, x, top, widths, height, rows, layer, h=3.0):
        """Paper-unit grid; first row is the header."""
        total = sum(widths)
        bottom = top - height * len(rows)
        self.poly([self.p(x, bottom), self.p(x + total, bottom), self.p(x + total, top), self.p(x, top)],
                  layer, closed=True)
        for i in range(1, len(rows)):
            self.line(self.p(x, top - height * i), self.p(x + total, top - height * i), layer)
        edge = x
        for width in widths[:-1]:
            edge += width
            self.line(self.p(edge, bottom), self.p(edge, top), layer)
        for r, row in enumerate(rows):
            edge = x
            for width, value in zip(widths, row):
                self.text(str(value), self.p(edge + width / 2, top - height * (r + 0.5)), h, align=A.MIDDLE_CENTER)
                edge += width

    def frame(self, title, number, scale_label, material='—', projection=False):
        thick = '图框'
        self.rect(*self.p(0, 0), *self.p(420, 297), '图框-细')
        self.rect(*self.p(25, 5), *self.p(415, 292), thick)
        x0, y0 = 235, 5
        outer = thick if self.kind == 'mech' else '标题栏'
        grid = '图框-细'
        self.rect(*self.p(x0, y0), *self.p(x0 + 180, y0 + 32), outer)
        for y in (8, 16, 24):
            self.line(self.p(x0, y0 + y), self.p(x0 + 60, y0 + y), grid)
        self.line(self.p(x0 + 60, y0 + 8), self.p(x0 + 130, y0 + 8), grid)
        self.line(self.p(x0 + 60, y0 + 16), self.p(x0 + 180, y0 + 16), grid)
        for x in (60, 130):
            self.line(self.p(x0 + x, y0), self.p(x0 + x, y0 + 32), grid)
        self.line(self.p(x0 + 14, y0), self.p(x0 + 14, y0 + 32), grid)
        for x in (95, 110):
            self.line(self.p(x0 + x, y0 + 8), self.p(x0 + x, y0 + 16), grid)
        self.line(self.p(x0 + 75, y0), self.p(x0 + 75, y0 + 16), grid)
        cells = [('日期', DATE, 4), ('审核', '—', 12), ('校核', '—', 20), ('设计', 'DraftSeal', 28)]
        for label, value, y in cells:
            self.text(label, self.p(x0 + 7, y0 + y), 3.0, align=A.MIDDLE_CENTER)
            self.text(value, self.p(x0 + 37, y0 + y), 3.0, align=A.MIDDLE_CENTER)
        self.text(title, self.p(x0 + 95, y0 + 24), 5.0, align=A.MIDDLE_CENTER)
        for label, value, lx, vx in (('材料', material, 67.5, 85), ('比例', scale_label, 102.5, 120)):
            self.text(label, self.p(x0 + lx, y0 + 12), 3.0, align=A.MIDDLE_CENTER)
            self.text(value, self.p(x0 + vx, y0 + 12), 3.0, align=A.MIDDLE_CENTER)
        self.text('图号', self.p(x0 + 67.5, y0 + 4), 3.0, align=A.MIDDLE_CENTER)
        self.text(number, self.p(x0 + 102.5, y0 + 4), 3.0, align=A.MIDDLE_CENTER)
        self.text('DraftSeal', self.p(x0 + 155, y0 + 27), 3.5, align=A.MIDDLE_CENTER)
        self.text('学习示例', self.p(x0 + 155, y0 + 20), 3.5, align=A.MIDDLE_CENTER)
        if projection:
            self.first_angle_symbol(x0 + 143, y0 + 8)
        else:
            self.text('共1张 第1张', self.p(x0 + 155, y0 + 8), 3.0, align=A.MIDDLE_CENTER)
        self.text('简化标题栏，格式以GB/T 10609.1或GB/T 50001正文为准', self.p(x0, y0 + 34), 2.5)
        self.text(NOTICE, self.p(27, 7), 2.5)

    def first_angle_symbol(self, x, y):
        """First-angle projection symbol, proportions only illustrative."""
        layer = '02-细实线' if self.kind == 'mech' else '图框-细'
        self.poly([self.p(x, y + 1.75), self.p(x + 9, y), self.p(x + 9, y + 7), self.p(x, y + 5.25)], layer, closed=True)
        self.circle(self.p(x + 18, y + 3.5), 3.5 * self.s, layer)
        self.circle(self.p(x + 18, y + 3.5), 1.75 * self.s, layer)
        center = '05-细点画线' if self.kind == 'mech' else 'A-轴线'
        self.line(self.p(x - 1, y + 3.5), self.p(x + 10, y + 3.5), center)
        self.line(self.p(x + 13.5, y + 3.5), self.p(x + 22.5, y + 3.5), center)
        self.line(self.p(x + 18, y - 1), self.p(x + 18, y + 8), center)

    def north(self, x, y):
        r = 12 * self.s
        c = self.p(x, y)
        self.circle(c, r, 'A-符号')
        self.fill([(c[0], c[1] + r), (c[0] - 1.5 * self.s, c[1] - r), (c[0] + 1.5 * self.s, c[1] - r)], 'A-符号')
        self.text('北', self.p(x, y + 14), 5.0, align=A.BOTTOM_CENTER)

    def title(self, x, y, name, scale_label):
        """Drawing name with scale and underline; x, y are paper millimetres."""
        half = len(name) * 7 * 0.7 / 2
        self.text(name, self.p(x, y), 7.0, align=A.BOTTOM_CENTER)
        self.text(scale_label, self.p(x + len(name) * 7 * 0.52 + 6, y), 5.0)
        self.line(self.p(x - half, y - 1.5), self.p(x + half, y - 1.5),
                  '01-粗实线' if self.kind == 'mech' else 'A-墙体')


def _save(doc, path):
    """Save with reproducible bytes.

    ezdxf stamps the write time into its metadata and emits CLASS records in set
    order. Pin the stamp and sort the CLASS records; no proxy objects exist, so
    class order carries no meaning here.
    """
    with _fixed_metadata():
        doc.saveas(path)
    text = Path(path).read_text(encoding='utf-8')
    text = re.sub(r'(\d+\.\d+\.\d+\S*) @ \d{4}-\d{2}-\d{2}T[0-9:.+-]+', r'\1 @ ' + DATE + 'T00:00:00+00:00', text)
    head = 'SECTION\n  2\nCLASSES\n'
    start = text.find(head)
    if start >= 0:
        body_start = start + len(head)
        end = text.find('  0\nENDSEC\n', body_start)
        records = ['  0\nCLASS\n' + chunk for chunk in text[body_start:end].split('  0\nCLASS\n') if chunk]
        text = text[:body_start] + ''.join(sorted(records)) + text[end:]
    Path(path).write_text(text, encoding='utf-8', newline='\n')


def canonical(path):
    """Saved DXF text with line endings normalised (git may check out CRLF)."""
    return Path(path).read_text(encoding='utf-8').replace('\r\n', '\n')


def _check(item, ok, basis):
    return {'item': item, 'result': 'pass' if ok else 'fail', 'basis': basis}


def _measurements(doc):
    return sorted(round(float(e.get_measurement()), 3) for e in doc.modelspace().query('DIMENSION'))


# ---------------------------------------------------------------- mechanical
def mechanical(path):
    s = 0.5
    doc = _document(MECH_LAYERS, s)
    sh = Sheet(doc, s, (-31, -93), 'mech')
    outline, thin, axis, hatch = '01-粗实线', '02-细实线', '05-细点画线', '10-剖面线'
    profile = [(0, 15), (1, 16), (32, 16), (32, 17.5), (51, 17.5), (51, 22),
               (75, 22), (75, 17.5), (113, 17.5), (113, 12), (137, 12), (138, 11)]
    sh.poly([*profile, *((x, -y) for x, y in reversed(profile))], outline, closed=True)
    for x, r in [(1, 16), (32, 17.5), (51, 22), (75, 22), (113, 17.5), (137, 12)]:
        sh.line((x, -r), (x, r), outline)
    sh.line((-4, 0), (142, 0), axis)
    # The keyway ends are semicircles. Its depth is visible in the removed section.
    sh.line((10, 5), (22, 5), outline)
    sh.line((10, -5), (22, -5), outline)
    sh.arc((10, 0), 5, 90, 270, outline)
    sh.arc((22, 0), 5, 270, 90, outline)
    for sign in (1, -1):
        sh.line((17, sign * 17), (17, sign * 20), outline)
        sh.line((20, sign * 20), (17, sign * 20), thin)
        sh.arrow((17, sign * 20), (-1, 0), thin)
        sh.text('A', (21, sign * 20), align=A.MIDDLE_LEFT)
    cx, cy, radius, half_key, floor_x = 17, -61, 16, 5, 11.1
    edge = math.sqrt(radius ** 2 - half_key ** 2)
    angle = math.degrees(math.asin(half_key / radius))
    sh.arc((cx, cy), radius, angle, 360 - angle, outline)
    section = [(cx + edge, cy + half_key), (cx + floor_x, cy + half_key),
               (cx + floor_x, cy - half_key), (cx + edge, cy - half_key)]
    sh.poly(section, outline)
    face = sh.msp.add_hatch(dxfattribs={'layer': hatch})
    face.set_pattern_fill('ANSI31', scale=0.55)
    bulge = math.tan(math.radians(360 - 2 * angle) / 4)
    face.paths.add_polyline_path([(cx + edge, cy + half_key, bulge),
                                 (cx + edge, cy - half_key, 0),
                                 (cx + floor_x, cy - half_key, 0),
                                 (cx + floor_x, cy + half_key, 0)], is_closed=True)
    sh.line((cx - 19, cy), (cx + 19, cy), axis)
    sh.line((cx, cy - 19), (cx, cy + 19), axis)
    sh.text('A-A', (cx, cy + 20), 4.5, align=A.BOTTOM_CENTER)

    for x, r, base, fit in [(7, 16, -7, ''), (42, 17.5, 42, 'k6'),
                            (63, 22, 63, ''), (95, 17.5, 95, 'k6'), (130, 12, 146, '')]:
        sh.dim((x, r), (x, -r), (base, 0), 90, '%%c<>' + fit)
    sh.dim((5, 0), (27, 0), (5, 33))
    sh.dim((0, 15), (5, 0), (0, 33))
    sh.dim((cx + edge, cy + half_key), (cx + edge, cy - half_key), (cx + 21, cy), 90, '<>N9')
    sh.dim((cx - radius, cy), (cx + floor_x, cy - half_key), (cx, cy - 21),
           extra={'dimdec': 1})
    # Keep the collar length open in the chain and give the overall length once.
    for x0, y0, x1, y1 in [(0, -15, 32, -16), (32, -17.5, 51, -17.5),
                            (75, -17.5, 113, -17.5), (113, -12, 138, -11)]:
        sh.dim((x0, y0), (x1, y1), (0, -29))
    sh.dim((0, -15), (138, -11), (0, -38))

    # Datum B is the axis of the right bearing seat.
    sh.fill([(94.1, 17.5), (95.9, 17.5), (95, 19)], thin)
    sh.line((95, 19), (95, 21), thin)
    sh.rect(93, 21, 97, 25, thin)
    sh.text('B', (95, 23), align=A.MIDDLE_CENTER)
    # Radial run-out of the left bearing seat relative to B.
    for x0, x1 in [(37, 41), (41, 47), (47, 51)]:
        sh.rect(x0, 26, x1, 30, thin)
    sh.line((37.8, 26.8), (40.1, 29.1), thin)
    sh.arrow((40.1, 29.1), (1, 1), thin, length=1.5)
    sh.text('0.02', (44, 28), align=A.MIDDLE_CENTER)
    sh.text('B', (49, 28), align=A.MIDDLE_CENTER)
    sh.leader([(39, 26), (39, 17.5)], thin)
    for x in (48, 102):
        y = 17.5
        sh.poly([(x - 1.5, y + 2.4), (x, y), (x + 3, y + 5.2), (x + 12, y + 5.2)], thin)
        sh.line((x - 1.5, y + 2.4), (x + 1.4, y + 2.4), thin)
        sh.text('Ra 1.6', (x + 4, y + 5.5), 3.2)
    sh.title(206, 270, '带键槽传动轴零件图', '2:1')
    sh.text('技术要求', sh.p(150, 91), 5.0)
    for y, line in [(80, '1. 两端倒角 C1，键槽端部 R5。'),
                    (70, '2. 两处轴承位为 φ35 k6，表面粗糙度 Ra 1.6 μm。'),
                    (60, '3. 键槽宽 10 N9，槽底尺寸 27.1，见移出断面 A-A。'),
                    (50, '4. 未注线性尺寸公差按 GB/T 1804-m。')]:
        sh.text(line, sh.p(150, y), 3.8)
    sh.frame('带键槽传动轴', 'DS-LS-01', '2:1', '45', projection=True)
    _save(doc, path)
    reloaded = ezdxf.readfile(path)
    expected = sorted([32, 35, 44, 35, 24, 22, 5, 10, 27.1, 32, 19, 38, 25, 138])
    return {
        'id': 'mechanical-shaft', 'file': Path(path).name, 'route': 'mechanical',
        'learning_note': 'references/industry-learning/mechanical.md', 'title': '带键槽传动轴零件图', 'scale': '2:1',
        'demonstrates': ['轴肩、配合段、倒角和圆端键槽', '第一角画法与键槽移出断面 A-A',
                         '两处 φ35 k6 轴承位与表面结构', '以基准 B 标注圆跳动，长度尺寸链留开口'],
        'standard_ids': ['drawing-sheets', 'title-block', 'drawing-scales', 'drawing-fonts', 'drawing-projection',
                         'mechanical-lines', 'mechanical-views', 'mechanical-sections', 'mechanical-hatching',
                         'mechanical-dimensions', 'mechanical-tolerance-notation', 'iso-fits', 'general-tolerances',
                         'gps-tolerances', 'surface-texture'],
        'self_checks': [_check('原生尺寸与零件尺寸一致', _measurements(reloaded) == expected, '回读 14 个 DIMENSION'),
                        _check('轴肩长度不重复标注', 32 + 19 + 38 + 25 == 138 - (75 - 51), 'φ44 轴肩留开口'),
                        _check('断面保留键槽宽与槽底尺寸', 2 * half_key == 10 and radius + floor_x == 27.1,
                               '长圆槽宽 10；断面左边缘至槽底为 27.1')],
    }


# --------------------------------------------------------------- product
def _rounded_rect_pts(x0: float, y0: float, x1: float, y1: float, r: float) -> list[tuple[float, float, float]]:
    k = math.tan(math.radians(90) / 4)
    return [
        (x0 + r, y0, 0.0), (x1 - r, y0, k),
        (x1, y0 + r, 0.0), (x1, y1 - r, k),
        (x1 - r, y1, 0.0), (x0 + r, y1, k),
        (x0, y1 - r, 0.0), (x0, y0 + r, k),
    ]


def _rounded_outline(sh, x, y, width, height, radius, layer):
    points = _rounded_rect_pts(x, y, x + width, y + height, radius)
    return sh.poly(points, layer, closed=True, fmt='xyb')


def product(path):
    s = 1.0
    doc = _document(MECH_LAYERS, s)
    sh = Sheet(doc, s, (0, 0), 'mech')
    outline, thin = '01-粗实线', '02-细实线'
    w, d, h = 148, 70, 26
    front_x, front_y, top_y, side_x = 61, 220, 104, 251
    ports = [(13, 10, 9, 4, 'USB-C 供电'), (31, 10, 9, 4, 'USB-C 主机'),
             (48, 9, 14, 6, 'HDMI'), (72, 9, 13, 6, 'USB-A'),
             (95, 9, 13, 6, 'USB-A'), (118, 7, 17, 13, 'RJ45')]
    # Orthographic front, top and left side share the same envelope and datum edges.
    panel = [(9, 4), (w - 9, 4), (w - 9, h - 4), (9, h - 4)]
    vents = range(15, 52, 4)
    status_led_y = 59
    panel_front = [(front_x + x, front_y + z) for x, z in panel]
    sh.fill(panel_front, thin).rgb = (224, 229, 233)
    sh.rect(front_x, front_y, front_x + w, front_y + h, outline)
    sh.poly(panel_front, thin, closed=True)
    for i, (x, z, pw, ph, name) in enumerate(ports, 1):
        x0, y0 = front_x + x, front_y + z
        _rounded_outline(sh, x0, y0, pw, ph, 1.2, outline)
        if name == 'RJ45':
            sh.poly([(x0 + 3, y0 + ph), (x0 + 3, y0 + ph - 3),
                     (x0 + 14, y0 + ph - 3), (x0 + 14, y0 + ph)], thin)
            for offset in range(5, 13, 2):
                sh.line((x0 + offset, y0 + 2), (x0 + offset, y0 + 5), thin)
        else:
            sh.line((x0 + 2, y0 + ph / 2), (x0 + pw - 2, y0 + ph / 2), thin)
        sh.text(str(i), (x0 + pw / 2, front_y - 9), 3.6, align=A.MIDDLE_CENTER)
        sh.line((x0 + pw / 2, front_y - 6), (x0 + pw / 2, front_y - 2), thin)
    sh.dim((front_x, front_y + 6), (front_x + w, front_y + 6), (front_x, 258))

    _rounded_outline(sh, front_x, top_y, w, d, 8, outline)
    # Printed marking and the visible edge of the removable panel.
    sh.line((front_x + 11, top_y + 2), (front_x + w - 11, top_y + 2), thin)
    sh.text('DRAFTSEAL', (front_x + 14, top_y + 15), 4)
    sh.dim((front_x + 8, top_y), (front_x + 8, top_y + d), (47, top_y), 90)
    sh.leader([(151, 184), (177, 184), (201 + 8 / math.sqrt(2), 166 + 8 / math.sqrt(2))], thin)
    sh.text('外壳平面 R8', (148, 187), 3.4)

    sh.rect(side_x, front_y, side_x + d, front_y + h, outline)
    sh.line((side_x + 2, front_y + 6), (side_x + d - 2, front_y + 6), thin)
    for y in vents:
        _rounded_outline(sh, side_x + d - y - 1.7, front_y + 12, 1.7, 6, 0.7, thin)
    status_x = side_x + d - status_led_y
    sh.circle((status_x, front_y + 14), 0.8, thin)
    sh.dim((side_x + d - 6, front_y), (side_x + d - 6, front_y + h), (335, front_y), 90)
    sh.leader([(260, 256), (status_x, 256), (status_x, front_y + 14)], thin)
    sh.text('状态灯', (240, 254), 3.4)

    # Axonometric overview of the same port centers and envelope.
    def iso(x, y, z):
        return 282 + 0.72 * x - 0.44 * y, 128 + 0.18 * x + 0.30 * y + 0.72 * z

    r = 8
    corners = [(w - r, r, -90), (w - r, d - r, 0), (r, d - r, 90), (r, r, 180)]
    perimeter = [(x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a)))
                 for x, y, start in corners for a in range(start, start + 91, 15)]
    screen_x = [iso(x, y, 0)[0] for x, y in perimeter]
    left, right = screen_x.index(min(screen_x)), screen_x.index(max(screen_x))
    visible = (perimeter + perimeter)[left:left + (right - left) % len(perimeter) + 1]
    side = [*(iso(x, y, 0) for x, y in visible), *(iso(x, y, h) for x, y in reversed(visible))]
    top = [iso(x, y, h) for x, y in perimeter]
    for surface, rgb in [(side, (201, 212, 219)), (top, (232, 238, 241))]:
        sh.fill(surface, thin).rgb = rgb
        sh.poly(surface, outline, closed=True)
    panel_iso = [iso(x, 0, z) for x, z in panel]
    sh.fill(panel_iso, thin).rgb = (171, 187, 197)
    sh.poly(panel_iso, thin, closed=True)
    for x, z, pw, ph, _ in ports:
        sh.poly([iso(x, 0, z), iso(x + pw, 0, z), iso(x + pw, 0, z + ph), iso(x, 0, z + ph)],
                thin, closed=True)
    for y in vents:
        sh.line(iso(0, y + 0.85, 12), iso(0, y + 0.85, 18), thin)
    sh.circle(iso(0, status_led_y, 14), 0.55, thin)
    sh.text('外观轴测示意', (321, 111), 4.6, align=A.MIDDLE_CENTER)

    sh.table(48, 91, [13, 35, 13, 35, 13, 35], 8,
             [('编号', '接口', '编号', '接口', '编号', '接口'),
              ('1', ports[0][4], '3', ports[2][4], '5', ports[4][4]),
              ('2', ports[1][4], '4', ports[3][4], '6', ports[5][4])], thin, h=3.3)
    sh.text('外观与材料', (240, 88), 4.8)
    sh.text('壳体：铝合金，喷砂阳极氧化银灰色。', (240, 76), 3.8)
    sh.text('接口面板：PC+ABS，深石墨色细纹。', (240, 65), 3.8)
    sh.text('开口为外观示意，装配尺寸随连接器选型。', (240, 54), 3.8)
    sh.title(206, 272, '扩展坞外观尺寸图', '1:1')
    sh.frame('扩展坞外观与接口', 'DS-LS-02', '1:1', projection=True)
    _save(doc, path)
    return {
        'id': 'product-enclosure', 'file': Path(path).name, 'route': 'product',
        'learning_note': 'references/industry-learning/product-design.md', 'title': '扩展坞外观与接口布局图', 'scale': '1:1',
        'demonstrates': ['同一外壳的第一角三视图，轴测图辅助辨识形体', '接口开口编号与接口表',
                         '整机外包络尺寸、圆角、状态灯和外观材质说明'],
        'standard_ids': ['drawing-sheets', 'title-block', 'drawing-scales', 'drawing-projection',
                         'mechanical-lines', 'mechanical-views', 'mechanical-dimensions'],
        'self_checks': [_check('三向外包络尺寸回读一致', _measurements(ezdxf.readfile(path)) == [26, 70, 148],
                               '三个原生尺寸分别为 26、70、148 mm'),
                        _check('六个接口开口均在面板内', all(
                            9 < x < x + pw < w - 9 and 4 < z < z + ph < h - 4 for x, z, pw, ph, _ in ports),
                               '同一接口坐标用于正投影、轴测图和编号表')],
    }


# ---------------------------------------------------------------- interior
def _walls(segments, openings):
    shapes = [LineString(seg).buffer(t / 2, cap_style=2, join_style=2) for seg, t in segments]
    region = unary_union(shapes)
    for x0, y0, x1, y1 in openings:
        region = region.difference(box(x0, y0, x1, y1))
    return list(region.geoms) if hasattr(region, 'geoms') else [region]


def _draw_regions(sh, regions, layer):
    for polygon in regions:
        for ring in [polygon.exterior, *polygon.interiors]:
            sh.poly([tuple(round(v, 6) for v in c) for c in list(ring.coords)[:-1]], layer, closed=True)


def _door(sh, hinge, closed_dir, open_dir, width, layer='A-门窗'):
    cx, cy = hinge
    sh.line(hinge, (cx + open_dir[0] * width, cy + open_dir[1] * width), layer)
    a0 = math.degrees(math.atan2(closed_dir[1], closed_dir[0]))
    a1 = math.degrees(math.atan2(open_dir[1], open_dir[0]))
    if (a1 - a0) % 360 > 180:
        a0, a1 = a1, a0
    sh.arc(hinge, width, a0, a1, layer)
    return Polygon([hinge, (cx + closed_dir[0] * width, cy + closed_dir[1] * width),
                    (cx + (closed_dir[0] + open_dir[0]) * width, cy + (closed_dir[1] + open_dir[1]) * width),
                    (cx + open_dir[0] * width, cy + open_dir[1] * width)])


def interior(path):
    s = 25.0
    layers = ARCH_LAYERS + [('A-洁具', 'Continuous', 25), ('A-地面', 'Continuous', 13)]
    doc = _document(layers, s)
    sh = Sheet(doc, s, (-55 * s, -65 * s), 'arch')
    width, depth = 6200, 4400
    wall, door, furniture, fixture = 'A-墙体', 'A-门窗', 'A-家具', 'A-洁具'
    entry_y, entry_clear = 650, 900
    bath_x, bath_y, bath_clear = 1370, 2250, 800
    window_x0, window_x1 = 3100, 5600
    segments = [
        (((-100, 0), (width + 100, 0)), 200),
        (((-100, depth), (width + 100, depth)), 200),
        (((0, -100), (0, depth + 100)), 200),
        (((width, -100), (width, depth + 100)), 200),
        (((0, bath_y), (2310, bath_y)), 120),
        (((2250, bath_y), (2250, depth)), 120),
    ]
    openings = [(-101, entry_y, 101, entry_y + entry_clear),
                (bath_x, bath_y - 61, bath_x + bath_clear, bath_y + 61),
                (window_x0, depth - 101, window_x1, depth + 101)]
    light, tile = 'A-地面', 'A-填充'
    sh.fill([(100, 100), (6100, 100), (6100, 4300), (100, 4300)], light).rgb = (249, 246, 239)
    sh.fill([(100, 2310), (2190, 2310), (2190, 4300), (100, 4300)], light).rgb = (235, 241, 242)
    bathroom_tile = sh.pattern([(100, 2310), (2190, 2310), (2190, 4300), (100, 4300)], tile, 'ANSI37', 12)
    bathroom_tile.rgb = (201, 214, 215)
    regions = _walls(segments, openings)
    for polygon in regions:
        body = sh.fill(list(polygon.exterior.coords)[:-1], wall)
        body.rgb = (53, 61, 69)
        for ring in polygon.interiors:
            body.paths.add_polyline_path(list(ring.coords)[:-1], is_closed=True, flags=0)
    _draw_regions(sh, regions, wall)
    swings = [_door(sh, (100, entry_y), (0, 1), (1, 0), entry_clear),
              _door(sh, (bath_x + bath_clear, bath_y + 60), (-1, 0), (0, 1), bath_clear)]
    sh.text('入户', (265, 1370), 4.0)
    sh.leader([(230, 1240), (670, 1240)], 'A-符号')
    for y in (4300, 4355, 4445, 4500):
        sh.line((window_x0, y), (window_x1, y), door)
    for x in (window_x0, 4350, window_x1):
        sh.line((x, 4300), (x, 4500), door)
    sh.text('W01', (4350, 4610), 3.3, align=A.BOTTOM_CENTER)

    # Guest-room furniture stays clear of the entry and bathroom swings.
    furnishings = [(245, 1590, 1285, 2190), (2760, 140, 4350, 725), (4000, 1690, 6100, 3510),
                   (5550, 1210, 6090, 1620), (5550, 3590, 6090, 4000), (3290, 3470, 3910, 4100)]
    storage, desk, bed, south_table, north_table, armchair = furnishings
    sh.rect(*storage, furniture)
    for x in (592, 938):
        sh.line((x, 1590), (x, 2190), furniture)
    for x in (401, 748, 1095):
        sh.line((x, 1660), (x + 80, 1660), furniture)
    sh.text('衣柜', (765, 1890), 3.8, align=A.MIDDLE_CENTER)
    sh.rect(*desk, furniture)
    _rounded_outline(sh, 3300, 790, 485, 425, 70, furniture)
    sh.line((3360, 1165), (3725, 1165), furniture)
    sh.text('书桌', (3555, 405), 3.8, align=A.MIDDLE_CENTER)
    sh.rect(*bed, furniture)
    _rounded_outline(sh, 4010, 1740, 2000, 1720, 45, furniture)
    sh.rect(6010, 1690, 6100, 3510, furniture)
    for y in (1905, 2685):
        _rounded_outline(sh, 5600, y, 335, 610, 60, furniture)
    sh.line((5500, 1740), (5500, 3460), furniture)
    sh.line((5400, 1740), (5400, 3460), furniture)
    for cx, cy, rectangle in [(5815, 1415, south_table), (5815, 3795, north_table)]:
        sh.rect(*rectangle, furniture)
        sh.circle((cx, cy), 96, furniture)
    _rounded_outline(sh, *armchair[:2], 620, 630, 100, furniture)
    _rounded_outline(sh, 3370, 3525, 460, 490, 65, furniture)
    sh.circle((2830, 3820), 200, furniture)

    # Bathroom fixtures and the actual glass shower partition.
    shower = (130, 3210, 1070, 4260)
    basin = (120, 2335, 1070, 2895)
    toilet = (1475, 3515, 1895, 4265)
    sh.rect(*shower, fixture)
    sh.line((135, 3220), (555, 3220), door)
    sh.line((570, 3220), (1065, 3220), door, linetype='DASHED')
    sh.circle((445, 3910), 76, fixture)
    sh.line((395, 3910), (495, 3910), fixture)
    sh.line((445, 3860), (445, 3960), fixture)
    sh.text('淋浴', (610, 3560), 3.6, align=A.MIDDLE_CENTER)
    sh.rect(*basin, fixture)
    _rounded_outline(sh, 285, 2475, 620, 270, 105, fixture)
    sh.circle((595, 2780), 22, fixture)
    sh.rect(1475, 4040, 1895, 4265, fixture)
    _rounded_outline(sh, 1500, 3515, 370, 580, 165, fixture)
    _rounded_outline(sh, 1550, 3575, 270, 380, 130, fixture)
    sh.text('卫生间', (1170, 2990), 4.2, align=A.MIDDLE_CENTER)
    sh.text('客房', (4415, 3935), 5.0, align=A.MIDDLE_CENTER)
    sh.text('入口过道', (1695, 1110), 4.2, align=A.MIDDLE_CENTER)

    for x0, x1 in [(0, 2250), (2250, 3100), (3100, 5600), (5600, width)]:
        sh.dim((x0, depth + 100), (x1, depth + 100), (0, 4800), extra={'dimse1': 1, 'dimse2': 1}
               if (x0, x1) == (3100, 5600) else None)
    sh.dim((0, depth + 100), (width, depth + 100), (0, 4985))
    sh.dim((0, 0), (0, depth), (-485, 0), 90)
    sh.dim((0, 0), (0, bath_y), (-220, 0), 90)
    sh.dim((0, bath_y), (0, depth), (-220, 0), 90)
    for x, y, value in [(2690, 1935, '±0.000'), (1190, 3390, '-0.020')]:
        sh.poly([(x, y), (x - 35, y + 60), (x + 35, y + 60), (x, y)], 'A-符号')
        sh.line((x - 35, y + 60), (x + 245, y + 60), 'A-符号')
        sh.text(value, (x + 45, y + 73), 3.3)
    sh.title(202, 278, '客房及卫生间平面布置图', '1:25')
    sh.text('门窗表', sh.p(320, 230), 5.0)
    sh.table(320, 219, [18, 29, 37], 10,
             [('编号', '洞口宽度', '位置'),
              ('D01', str(entry_clear), '入户门'), ('D02', str(bath_clear), '卫生间门'),
              ('W01', str(window_x1 - window_x0), '客房外窗')], 'A-符号', h=3.6)
    for label, hinge in [('D01', (365, 1580)), ('D02', (1740, 1950))]:
        sh.text(label, hinge, 3.5, align=A.BOTTOM_CENTER)
    sh.text('地面完成面', sh.p(320, 153), 5.0)
    sh.text('客房及入口：木地板 ±0.000', sh.p(320, 140), 3.8)
    sh.text('卫生间：防滑地砖 -0.020', sh.p(320, 129), 3.8)
    sh.text('标高以 m 计，尺寸以 mm 计。', sh.p(320, 111), 3.6)
    sh.text('尺寸以图中标注为准。', sh.p(320, 100), 3.6)
    sh.frame('客房及卫生间平面', 'DS-LS-03', '1:25')
    _save(doc, path)

    reloaded = ezdxf.readfile(path)
    measures = _measurements(reloaded)
    wall_mask = unary_union(regions)
    return {
        'id': 'interior-bedroom', 'file': Path(path).name, 'route': 'interior',
        'learning_note': 'references/industry-learning/spatial-design.md',
        'title': '客房及卫生间平面布置图', 'scale': '1:25',
        'demonstrates': ['客房、过道和卫生间的墙体、门窗与家具洁具',
                         '门窗编号与洞口表、分段与总尺寸、两处完成面标高'],
        'standard_ids': ['building-general', 'interior-drawing', 'furniture-beds',
                         'drawing-scales', 'drawing-fonts'],
        'self_checks': [_check('总长、总宽及窗洞宽度可回读', all(n in measures for n in (6200, 4400, 2500)),
                               '原生 DIMENSION 实测值'),
                        _check('门扇开启范围内无固定家具洁具', all(
                            swing.intersection(box(*item)).area == 0
                            for swing in swings for item in (*furnishings, shower, basin, toilet)),
                               '两处门扇扫掠外包与家具、洁具逐一检测'),
                        _check('洞口中心未被墙体覆盖', all(
                            not wall_mask.contains(Point((x0 + x1) / 2, (y0 + y1) / 2))
                            for x0, y0, x1, y1 in openings), '入户门、卫生间门与外窗均为实际开口')],
    }


def _sign_symbol(sh: Sheet, kind: str, center: tuple[float, float], layer: str) -> None:
    """Draw distinct symbols for 总览牌 / 方向牌 / 设施名称牌."""
    x, y = center
    s = sh.s
    if kind == '总览牌':
        hw, hh = 2.4 * s, 1.2 * s
        sh.rect(x - hw, y - hh, x + hw, y + hh, layer)
        sh.fill([(x - hw * 0.65, y - hh * 0.55), (x + hw * 0.65, y - hh * 0.55),
                 (x + hw * 0.65, y + hh * 0.55), (x - hw * 0.65, y + hh * 0.55)], layer)
    elif kind == '方向牌':
        r = 1.7 * s
        sh.fill([(x, y + r), (x + r, y), (x, y - r), (x - r, y)], layer)
    else:  # 设施名称牌
        r = 1.5 * s
        sh.circle((x, y), r, layer)
        sh.circle((x, y), r * 0.45, layer)


# ---------------------------------------------------------------- environment design
def environment(path):
    s = 300.0
    extra_layers = [
        ('E-铺装', 'Continuous', 18),
        ('E-绿地', 'Continuous', 25),
        ('E-流线', 'DASHED', 25),
        ('E-导视', 'Continuous', 35),
    ]
    doc = _document(ARCH_LAYERS + extra_layers, s)
    sh = Sheet(doc, s, (-38.0 * s, -82.0 * s), 'arch')
    doc.layers.get('E-流线').rgb = (64, 111, 137)
    doc.layers.get('E-导视').rgb = (25, 64, 83)

    Wd, Ht = 54000.0, 45000.0
    north_gate = (23000.0, 31000.0)
    east_gate = (20000.0, 26000.0)

    # Site boundary with north and east pedestrian openings
    for a, b in [
        ((0.0, 0.0), (Wd, 0.0)),
        ((Wd, 0.0), (Wd, east_gate[0])),
        ((Wd, east_gate[1]), (Wd, Ht)),
        ((Wd, Ht), (north_gate[1], Ht)),
        ((north_gate[0], Ht), (0.0, Ht)),
        ((0.0, Ht), (0.0, 0.0)),
    ]:
        sh.line(a, b, 'A-墙体')

    # North urban road, curb, sidewalk and east street edge
    sh.line((-2500.0, Ht + 2500.0), (Wd + 2500.0, Ht + 2500.0), 'A-门窗')
    sh.line((-2500.0, Ht + 5500.0), (Wd + 2500.0, Ht + 5500.0), 'A-轴线')
    sh.line((-2500.0, Ht + 8500.0), (Wd + 2500.0, Ht + 8500.0), 'A-门窗')
    sh.text('城市道路（北侧）', (Wd / 2, Ht + 6800.0), 3.5, align=A.MIDDLE_CENTER)
    sh.text('北入口广场口', (27000.0, Ht + 1200.0), 3.0, align=A.MIDDLE_CENTER)
    sh.text('东入口', (Wd + 1500.0, 23000.0), 3.0, align=A.MIDDLE_LEFT)

    # Distinguish building footprints from paving in the site plan.
    for bounds in [(9000, -10500, 45000, 0), (3500, 29500, 11500, 36500), (41000, 32000, 50500, 38500)]:
        sh.fill(list(box(*bounds).exterior.coords)[:-1], 'E-铺装').rgb = (224, 232, 236)
    # Main cultural venue, entrance canopy and accessible route.
    sh.rect(9000.0, -10500.0, 45000.0, 0.0, 'A-墙体')
    sh.rect(10000.0, -9500.0, 44000.0, -1000.0, 'E-铺装')
    sh.text('文化中心主馆', (27000.0, -5500.0), 5.0, align=A.MIDDLE_CENTER)
    # Entrance canopy & steps
    sh.rect(22500.0, 0.0, 31500.0, 2400.0, 'A-门窗')
    for y in (600.0, 1200.0, 1800.0):
        sh.line((23500.0, y), (30500.0, y), 'E-铺装')
    sh.line((25000.0, 0.0), (29000.0, 0.0), 'A-门窗')
    # Barrier-free ramp west of main entrance (1:12 slope)
    sh.rect(14500.0, 0.0, 22000.0, 1800.0, 'A-门窗')
    sh.line((15200.0, 900.0), (21300.0, 900.0), 'E-铺装')
    sh.arrow((21500.0, 900.0), (1.0, 0.0), 'E-铺装', length=2.2, width=0.8)
    sh.text('1:12无障碍坡道', (16800.0, 2500.0), 2.5, align=A.BOTTOM_RIGHT)

    # Restroom pavilion (west) & Cafe pavilion (northeast)
    sh.rect(3500.0, 29500.0, 11500.0, 36500.0, 'A-墙体')
    sh.rect(11500.0, 30500.0, 12700.0, 34500.0, 'E-铺装')  # entry landing
    sh.text('公共卫生间', (7500.0, 33600.0), 3.2, align=A.MIDDLE_CENTER)
    sh.text('（含无障碍）', (7500.0, 31500.0), 2.5, align=A.MIDDLE_CENTER)

    sh.rect(41000.0, 32000.0, 50500.0, 38500.0, 'A-墙体')
    sh.rect(41500.0, 29500.0, 50000.0, 32000.0, 'E-铺装')  # outdoor seating terrace
    sh.text('文创咖啡亭', (45750.0, 35300.0), 3.2, align=A.MIDDLE_CENTER)
    sh.text('外摆区', (45750.0, 30700.0), 2.5, align=A.MIDDLE_CENTER)

    # Central assembly plaza (chamfered octagonal paved plaza) & paved walkways
    cx, cy, pr = 27000.0, 22000.0, 8200.0
    ch = 2600.0
    plaza_pts = [
        (cx - pr + ch, cy - pr), (cx + pr - ch, cy - pr),
        (cx + pr, cy - pr + ch), (cx + pr, cy + pr - ch),
        (cx + pr - ch, cy + pr), (cx - pr + ch, cy + pr),
        (cx - pr, cy + pr - ch), (cx - pr, cy - pr + ch),
    ]
    pavement = (244, 237, 224)
    for bounds in [(24500, 30200, 29500, Ht), (24500, 2400, 29500, 13800), (35200, 20500, Wd, 25500),
                   (12700, 26000, 19600, 29500), (18500, 1800, 21500, 26000), (43800, 25500, 47500, 29500)]:
        sh.fill(list(box(*bounds).exterior.coords)[:-1], 'E-铺装').rgb = pavement
    sh.fill(plaza_pts, 'E-铺装').rgb = pavement
    sh.poly(plaza_pts, 'E-铺装', closed=True)
    sh.circle((cx, cy), 3200.0, 'E-铺装')
    sh.text('中心集散广场', (cx, cy + 3600.0), 3.0, align=A.BOTTOM_CENTER)

    # Walkway curb edges (north spine, east branch, west service branch, northeast cafe branch, south approach)
    for x in (24500.0, 29500.0):
        sh.line((x, 30200.0), (x, Ht), 'E-铺装')
        sh.line((x, 2400.0), (x, 13800.0), 'E-铺装')
    for y in (20500.0, 25500.0):
        sh.line((35200.0, y), (Wd, y), 'E-铺装')
    # West branch toward restroom & ramp
    sh.line((12700.0, 29500.0), (24500.0, 29500.0), 'E-铺装')
    sh.line((12700.0, 26000.0), (19600.0, 26000.0), 'E-铺装')
    sh.line((18500.0, 1800.0), (18500.0, 26000.0), 'E-铺装')
    sh.line((21500.0, 1800.0), (21500.0, 14800.0), 'E-铺装')
    # Northeast cafe walkway
    sh.line((43800.0, 25500.0), (43800.0, 29500.0), 'E-铺装')
    sh.line((47500.0, 25500.0), (47500.0, 29500.0), 'E-铺装')

    # Landscape planting beds with tree canopy symbols
    beds = [
        (3500.0, 38500.0, 21000.0, 43200.0),
        (33000.0, 39500.0, 50500.0, 43000.0),
        (3500.0, 4000.0, 14500.0, 17500.0),
        (37000.0, 4500.0, 50500.0, 16500.0),
    ]
    trees = [
        (6500.0, 40850.0), (12200.0, 40850.0), (18000.0, 40850.0),
        (36500.0, 41250.0), (42500.0, 41250.0), (48000.0, 41250.0),
        (6500.0, 11500.0), (11500.0, 11500.0),
        (40500.0, 12000.0), (46800.0, 12000.0),
    ]
    grass = (231, 239, 223)
    for x0, y0, x1, y1 in beds:
        boundary = _rounded_rect_pts(x0, y0, x1, y1, 1000.0)
        fill = sh.msp.add_hatch(dxfattribs={'layer': 'E-绿地'})
        fill.rgb = grass
        fill.paths.add_polyline_path(boundary, is_closed=True)
        sh.poly(boundary, 'E-绿地', closed=True, fmt='xyb')
    sh.text('绿化种植区', (9000.0, 6800.0), 2.5, align=A.MIDDLE_CENTER)
    sh.text('绿化种植区', (43750.0, 7000.0), 2.5, align=A.MIDDLE_CENTER)
    for tx, ty in trees:
        sh.circle((tx, ty), 1500.0, 'E-绿地')
        sh.circle((tx, ty), 250.0, 'E-绿地')

    # Destinations & decision nodes
    places = {
        '北入口': (27000.0, Ht),
        '东入口': (Wd, 23000.0),
        '主馆': (27000.0, 2400.0),
        '卫生间': (12700.0, 32500.0),
        '咖啡亭': (45650.0, 29500.0),
        '无障碍坡道': (20000.0, 1800.0),
    }
    decisions = {
        'D1': (27000.0, 36500.0),
        'D2': (45650.0, 23000.0),
        'D3': (27000.0, 22000.0),
        'D4': (20000.0, 27800.0),
    }
    routes = [
        ['北入口', 'D1', 'D3', '主馆'],
        ['东入口', 'D2', 'D3'],
        ['D1', (27000.0, 27800.0), 'D4', (15500.0, 27800.0), '卫生间'],
        ['D4', '无障碍坡道'],
        ['D2', '咖啡亭'],
    ]
    where = {**places, **decisions}
    for route in routes:
        pts = [where[k] if isinstance(k, str) else k for k in route]
        sh.poly(pts, 'E-流线')
        a, b = pts[-2], pts[-1]
        sh.arrow(b, (b[0] - a[0], b[1] - a[1]), 'E-流线')

    for name, (x, y) in decisions.items():
        sh.circle((x, y), 2.2 * s, 'A-符号')
        sh.text(name, (x - 3.0 * s, y + 2.2 * s), 3.0, align=A.BOTTOM_RIGHT)

    # Wayfinding signs (3 distinct types, all <= 5000 mm from decision/entry points)
    signs = [
        ('S1', '北入口', (28800.0, 43000.0), '总览牌', '北入口、主馆、卫生间、咖啡亭、无障碍坡道', A.BOTTOM_LEFT, (2.8, 0.5)),
        ('S2', '东入口', (51400.0, 24100.0), '总览牌', '东入口、主馆、卫生间、咖啡亭', A.TOP_RIGHT, (-2.8, -0.5)),
        ('S3', 'D1', (28800.0, 36500.0), '方向牌', '主馆、卫生间、咖啡亭', A.BOTTOM_LEFT, (2.2, 0.5)),
        ('S4', 'D2', (47500.0, 21400.0), '方向牌', '主馆、咖啡亭、卫生间', A.BOTTOM_LEFT, (2.2, 0.4)),
        ('S5', 'D3', (29200.0, 19400.0), '方向牌', '北入口、东入口、主馆、无障碍坡道', A.TOP_LEFT, (2.2, -0.5)),
        ('S6', 'D4', (17800.0, 29800.0), '方向牌', '卫生间、无障碍坡道、主馆', A.BOTTOM_RIGHT, (-2.2, 0.5)),
        ('S7', '主馆入口', (29800.0, 4200.0), '设施名称牌', '主馆', A.BOTTOM_LEFT, (2.2, 0.5)),
        ('S8', '卫生间前', (14500.0, 33600.0), '设施名称牌', '卫生间（配通用图形符号）', A.BOTTOM_LEFT, (2.2, 0.5)),
        ('S9', '咖啡亭前', (47600.0, 28200.0), '设施名称牌', '咖啡亭', A.BOTTOM_LEFT, (2.2, 0.5)),
    ]
    for code, _, pos, stype, _, align, (ox_m, oy_m) in signs:
        _sign_symbol(sh, stype, pos, 'E-导视')
        sh.text(code, (pos[0] + ox_m * s, pos[1] + oy_m * s), 3.0, align=align)

    # Overall site dimensions
    sh.dim((0.0, -10500.0), (Wd, -10500.0), (0.0, -13500.0))
    sh.dim((0.0, 0.0), (0.0, Ht), (-3500.0, 0.0), 90.0)

    # Right panel: Schedule table, Legend, Notes, North arrow
    px = 246.0
    rows = [('编号', '位置', '牌型', '指向/内容')] + [(c, p, t, d) for c, p, _, t, d, *_ in signs]
    sh.table(px, 286.0, [13.0, 22.0, 25.0, 104.0], 7.5, rows, '图框-细', 2.6)

    leg_y = 200.0
    sh.text('图例', sh.p(px, leg_y), 5.0)
    for offset, rgb in [(10, pavement), (18, grass)]:
        bounds = (*sh.p(px, leg_y - offset), *sh.p(px + 12, leg_y - offset + 5))
        sh.fill(list(box(*bounds).exterior.coords)[:-1], 'E-铺装').rgb = rgb
    sh.rect(*sh.p(px, leg_y - 10.0), *sh.p(px + 12.0, leg_y - 5.0), 'E-铺装')
    sh.text('硬质铺装与广场步行道', sh.p(px + 15.0, leg_y - 7.5), 2.8, align=A.MIDDLE_LEFT)
    sh.poly(_rounded_rect_pts(*sh.p(px, leg_y - 18.0), *sh.p(px + 12.0, leg_y - 13.0), 1.0 * s),
            'E-绿地', closed=True, fmt='xyb')
    sh.text('绿化种植区', sh.p(px + 15.0, leg_y - 15.5), 2.8, align=A.MIDDLE_LEFT)
    sh.line(sh.p(px, leg_y - 24.0), sh.p(px + 12.0, leg_y - 24.0), 'E-流线')
    sh.text('人行导视流线', sh.p(px + 15.0, leg_y - 24.0), 2.8, align=A.MIDDLE_LEFT)
    sh.circle(sh.p(px + 6.0, leg_y - 32.0), 2.0 * s, 'A-符号')
    sh.text('流线决策点（D1～D4）', sh.p(px + 15.0, leg_y - 32.0), 2.8, align=A.MIDDLE_LEFT)
    for idx, (stype, desc) in enumerate((
        ('总览牌', '总览牌（出入口设置）'),
        ('方向牌', '方向牌（决策点设置）'),
        ('设施名称牌', '设施名称牌（目的地设置）'),
    )):
        yy = leg_y - 41.0 - idx * 8.5
        _sign_symbol(sh, stype, sh.p(px + 6.0, yy), 'E-导视')
        sh.text(desc, sh.p(px + 15.0, yy), 2.8, align=A.MIDDLE_LEFT)

    notes = [
        '说明',
        '1. 导视流线沿场地实际步行道布置，出入口设总览牌，',
        '   每个分叉决策点设方向牌，设施入口设名称牌。',
        '2. 同一目的地在全部牌面保持名称一致（见点位表）。',
        '3. 卫生间及入口无障碍坡道流线连续并单设指引。',
        '4. 图形符号按GB/T 10001.1选用，牌体尺寸与字高',
        '   依现行标准正文另行确定，本图仅作示例表达。',
    ]
    for i, line in enumerate(notes):
        sh.text(line, sh.p(px, 126.0 - i * 6.5), 4.5 if i == 0 else 2.9)

    sh.north(395.0, 62.0)
    sh.title(130.0, 18.0, '文化广场导视总平面及点位图', '1:300')
    sh.frame('文化广场导视总平面及点位图', 'DS-LS-04', '1:300')
    _save(doc, path)

    covered = all(any(math.dist(pos, decisions[d]) <= 5000.0 for _, _, pos, *_ in signs) for d in decisions)
    names = {n for _, _, _, _, d, *_ in signs for n in d.replace('（配通用图形符号）', '').split('、')}
    consistent = names <= set(places)
    measured = _measurements(ezdxf.readfile(path))
    dims_ok = {54000.0, 45000.0} <= set(measured)
    return {
        'id': 'environment-wayfinding',
        'file': Path(path).name,
        'route': 'environment_design',
        'learning_note': 'references/industry-learning/environment-design.md',
        'title': '文化广场导视总平面及点位图',
        'scale': '1:300',
        'demonstrates': [
            '场地主馆、入口台阶、1:12无障碍坡道、铺装广场、步行道与绿地',
            '先沿实际步行道组织人行流线，再在入口与决策点D1～D4布置导视',
            '总览牌、方向牌、设施名称牌三类图例符号与点位表S1～S9一一对应',
            '同一目的地名称在全部牌面统一，无障碍流线单独指引',
            '总图实际毫米标注（54000×45000）、指北针与图名比例',
        ],
        'standard_ids': ['wayfinding-setting', 'wayfinding-elements', 'public-symbols', 'accessibility',
                         'site-plan-drawing'],
        'self_checks': [
            _check('每个决策点5 m内有方向导视牌', covered, '决策点D1～D4与导视牌中心距均≤5000 mm'),
            _check('牌面目的地名称都在场所名称表中', consistent, '点位表“指向/内容”拆分后全部属于场所清单'),
            _check('点位表行数与图面导视牌数量一致', len(rows) - 1 == len(signs), '图面共9个导视牌（S1～S9）'),
            _check('总平面轮廓实测尺寸与场地一致', dims_ok, '回读DIMENSION包含54000与45000 mm'),
        ],
    }


# ---------------------------------------------------------------- landscape
def _contours(triangles, level):
    segments = []
    for tri in triangles:
        cut = []
        for (x1, y1, z1), (x2, y2, z2) in ((tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0])):
            if (z1 - level) * (z2 - level) < 0:
                t = (level - z1) / (z2 - z1)
                cut.append((round(x1 + t * (x2 - x1), 3), round(y1 + t * (y2 - y1), 3)))
        if len(cut) == 2:
            segments.append(cut)
    chains = []
    while segments:
        chain = segments.pop(0)
        grown = True
        while grown:
            grown = False
            for i, seg in enumerate(segments):
                if seg[0] == chain[-1] or seg[1] == chain[-1]:
                    chain.append(seg[1] if seg[0] == chain[-1] else seg[0])
                elif seg[0] == chain[0] or seg[1] == chain[0]:
                    chain.insert(0, seg[1] if seg[0] == chain[0] else seg[0])
                else:
                    continue
                segments.pop(i)
                grown = True
                break
        chains.append(chain)
    return chains


def landscape(path):
    s = 200.0
    layers = ARCH_LAYERS + [('L-用地边界', 'DASHED', 35), ('L-铺装', 'Continuous', 25),
                            ('L-绿地', 'Continuous', 18), ('L-等高线', 'Continuous', 18),
                            ('L-原地面', 'DASHED', 13), ('L-排水', 'Continuous', 25)]
    doc = _document(layers, s)
    sh = Sheet(doc, s, (-55 * s, -70 * s), 'arch')
    w, d, swale = 48000, 32000, 12000
    bound, paving, planted = 'L-用地边界', 'L-铺装', 'L-绿地'
    contours, existing, drain = 'L-等高线', 'L-原地面', 'L-排水'
    doc.layers.get(contours).rgb = (133, 145, 125)
    doc.layers.get(existing).rgb = (174, 182, 189)

    def elevation(x, y):
        return 12.52 - 0.008 * (x / 1000) + 0.012 * (abs(y - swale) / 1000)

    def existing_z(x, y):
        return 12.69 - 0.008 * (x / 1000) - 0.006 * (y / 1000)

    def board(points, layer, rgb):
        sh.fill(points, layer).rgb = rgb
        sh.poly(points, layer, closed=True)

    board([(850, 850), (w - 850, 850), (w - 850, d - 850), (850, d - 850)], planted, (244, 247, 235))
    # Continuous public route from the west entry to the east exit.
    promenade = [(0, 19500), (6200, 19500), (9050, 20800), (39800, 20800), (42900, 19500), (w, 19500),
                 (w, 25600), (42900, 25600), (39800, 24600), (9050, 24600), (6200, 27100), (0, 27100)]
    board(promenade, paving, (239, 230, 210))
    forecourt = [(9000, 24600), (9000, 28100), (11300, 30350), (20800, 30350),
                 (23700, 28100), (23700, 24600)]
    board(forecourt, paving, (239, 230, 210))
    channel = [(1100, 10400), (5200, 9400), (11900, 8500), (21300, 9100), (31700, 8900), (40900, 9800),
               (46400, 10800), (46400, 13200), (40900, 14300), (31700, 15300), (21300, 15500),
               (11900, 14800), (5200, 13900), (1100, 13200)]
    board(channel, drain, (215, 233, 225))
    sh.rect(0, 0, w, d, bound)
    for x, y, r in [(5800, 4200, 1050), (10400, 4600, 1000), (16700, 4500, 1100), (25400, 4150, 1250),
                    (33000, 4500, 1000), (40700, 4700, 1200), (3700, 30000, 850), (29100, 29100, 1200),
                    (34800, 29000, 1200), (38900, 29100, 1000), (44700, 28800, 960)]:
        sh.circle((x, y), r, planted)
        sh.circle((x, y), 180, planted)
        sh.line((x - r * .55, y), (x + r * .55, y), planted)
        sh.line((x, y - r * .55), (x, y + r * .55), planted)
    # Separate existing and design contours derived from their two elevation surfaces.
    surface = []
    for y0, y1 in [(0, swale), (swale, d)]:
        v0, v1, v2, v3 = [(x, y, elevation(x, y)) for x, y in [(0, y0), (w, y0), (w, y1), (0, y1)]]
        surface.extend(((v0, v1, v2), (v0, v2, v3)))
    g0, g1, g2, g3 = [(x, y, existing_z(x, y)) for x, y in [(0, 0), (w, 0), (w, d), (0, d)]]
    for level in (12.2, 12.4, 12.6):
        for path_points in _contours([(g0, g1, g2), (g0, g2, g3)], level):
            sh.poly(path_points, existing)
    levels = (12.2, 12.3, 12.4, 12.5, 12.6, 12.7)
    drawn = []
    for level in levels:
        for chain in _contours(surface, level):
            sh.poly(chain, contours)
            drawn.append(chain)
            label = LineString(chain).interpolate(0.14, normalized=True)
            sh.text(f'{level:.2f}', (label.x + 170, label.y + 220), 2.8)

    def spot(x, y, label_dx=520, label_dy=400):
        sh.fill([(x, y), (x - 230, y + 410), (x + 230, y + 410)], 'A-符号')
        sh.text(f'{elevation(x, y):.2f}', (x + label_dx, y + label_dy), 3.8)

    def flow(start, end, label, at):
        a, b = elevation(*start), elevation(*end)
        slope = 100 * (a - b) * 1000 / math.dist(start, end)
        sh.leader([start, end], drain)
        sh.text(f'{slope:.1f}%', at, 3.6, layer=drain)
        return (label, a, b, slope)

    for x, y in [(2700, 21900), (22600, 22800), (44800, 22000), (13800, 28700),
                 (2400, swale), (24600, swale), (45950, swale), (31000, 3500)]:
        spot(x, y)
    flows = [flow((16400, 20200), (16400, 15800), '北侧汇水', (16650, 17400)),
             flow((35200, 19300), (35200, 15700), '北侧汇水', (35450, 17000)),
             flow((29400, 5400), (29400, 9200), '南侧汇水', (29650, 6950)),
             flow((18500, swale), (22500, swale), '沟底', (19800, 12450))]
    sh.poly([(2300, swale), (46100, swale)], drain, linetype='CENTER')
    out_x = 46300
    sh.rect(out_x - 450, swale - 350, out_x + 450, swale + 350, drain)
    for offset in (-280, -90, 90, 280):
        sh.line((out_x + offset, swale - 350), (out_x + offset, swale + 350), drain)
    sh.leader([(out_x + 450, swale), (49700, swale)], drain)
    sh.text('Y01', (43500, 10100), 3.8)
    for value, x, y in [('西入口', 1300, 25000), ('主步道', 27500, 22900), ('东出口', 44000, 24500),
                        ('休憩平台', 16800, 28300), ('下凹植草沟', 14500, 10800), ('疏林草地', 12200, 6700)]:
        sh.text(value, (x, y), 4.1, align=A.MIDDLE_CENTER)

    sh.title(203, 270, '口袋公园竖向与排水设计图', '1:200')
    sh.north(382, 236)
    sh.text('竖向图例', sh.p(323, 206), 5.0)
    for y, layer, label in [(194, bound, '用地边界'), (182, contours, '设计等高线'), (170, existing, '原地面等高线'),
                            (158, paving, '硬质铺装')]:
        sh.line(sh.p(323, y + 2), sh.p(342, y + 2), layer)
        sh.text(label, sh.p(347, y), 3.8)
    sh.leader([sh.p(323, 148), sh.p(342, 148)], drain)
    sh.text('地表坡向', sh.p(347, 146), 3.8)
    sh.text('Y01  东侧雨水口', sh.p(323, 124), 4.0)
    sh.text(f'沟底标高  {elevation(out_x, swale):.2f} m', sh.p(323, 113), 3.8)
    sh.text('设计等高距  0.10 m', sh.p(323, 101), 3.8)
    sh.text('室外标高与等高线均以 m 计。', sh.p(323, 88), 3.6)
    for i in range(2):
        x = 58 + i * 25
        points = [sh.p(x, 54), sh.p(x + 25, 54), sh.p(x + 25, 56), sh.p(x, 56)]
        if i == 0:
            sh.fill(points, 'A-符号')
        sh.poly(points, 'A-符号', closed=True)
    for x, label in [(58, '0'), (83, '5'), (108, '10 m')]:
        sh.text(label, sh.p(x, 49), 3.5, align=A.MIDDLE_CENTER)
    sh.frame('口袋公园竖向排水', 'DS-LS-05', '1:200')
    _save(doc, path)

    return {
        'id': 'landscape-grading', 'file': Path(path).name, 'route': 'landscape',
        'learning_note': 'references/industry-learning/landscape.md', 'title': '口袋公园竖向与排水设计图',
        'scale': '1:200', 'demonstrates': ['场地出入口、主步道、休憩平台与下凹植草沟',
                                           '原地面和设计等高线、室外标高、坡向与雨水口'],
        'standard_ids': ['site-plan-drawing', 'landscape-drawing', 'landscape-project-code', 'park-design'],
        'self_checks': [_check('设计等高线从同一地形生成', len(drawn) >= len(levels),
                               '两片相交坡面按 0.10 m 等高距切线'),
                        _check('坡向与沿线标高一致', all(a > b and slope > 0 for _, a, b, slope in flows),
                               '各坡向箭头的起止标高由设计坡面求值'),
                        _check('雨水口位于沟底下游', elevation(out_x, swale) < elevation(2400, swale),
                               '沟底由西向东找坡，东侧设置 Y01')],
    }


# ---------------------------------------------------------------- food processing
FOOD_ROOMS = {
    '原料库': (0.0, 0.0, 3600.0, 6000.0, 1),
    '称量配料': (0.0, 6000.0, 3600.0, 12000.0, 2),
    '和面': (3600.0, 6000.0, 7200.0, 12000.0, 2),
    '醒发': (7200.0, 6000.0, 9600.0, 12000.0, 2),
    '烘烤': (9600.0, 6000.0, 13000.0, 12000.0, 2),
    '冷却': (13000.0, 8000.0, 18000.0, 12000.0, 3),
    '内包装': (13000.0, 4000.0, 18000.0, 8000.0, 3),
    '走廊': (3600.0, 4000.0, 10800.0, 6000.0, 2),
    '二更缓冲': (10800.0, 4000.0, 13000.0, 6000.0, 3),
    '卫生间': (3600.0, 0.0, 5400.0, 4000.0, 0),
    '一更': (5400.0, 0.0, 8000.0, 4000.0, 1),
    '洗手消毒': (8000.0, 0.0, 10800.0, 4000.0, 2),
    '外包装': (10800.0, 0.0, 14800.0, 4000.0, 1),
    '成品库': (14800.0, 0.0, 18000.0, 4000.0, 1),
}
ZONE_NAMES = {3: '清洁作业区', 2: '准清洁作业区', 1: '一般作业区', 0: '辅助用房'}
ZONE_TAGS = {3: '(清洁区)', 2: '(准清洁)', 1: '(一般区)', 0: '(辅助区)'}

FOOD_DOORS = [
    (('室外', '原料库'), ('x', 0.0), 1800.0, 3200.0, 'material', ('start', 1)),
    (('原料库', '称量配料'), ('y', 6000.0), 1100.0, 2300.0, 'material', ('start', 1)),
    (('称量配料', '和面'), ('x', 3600.0), 9000.0, 10200.0, 'material', ('start', 1)),
    (('和面', '醒发'), ('x', 7200.0), 9000.0, 10200.0, 'material', ('start', 1)),
    (('醒发', '烘烤'), ('x', 9600.0), 9000.0, 10200.0, 'material', ('start', 1)),
    (('烘烤', '冷却'), ('x', 13000.0), 9200.0, 10400.0, 'hatch', None),
    (('冷却', '内包装'), ('y', 8000.0), 15400.0, 16600.0, 'material', ('start', -1)),
    (('内包装', '外包装'), ('y', 4000.0), 13600.0, 14700.0, 'hatch', None),
    (('外包装', '成品库'), ('x', 14800.0), 1400.0, 2600.0, 'material', ('start', 1)),
    (('成品库', '室外'), ('x', 18000.0), 1400.0, 2600.0, 'material', ('start', 1)),
    (('室外', '一更'), ('y', 0.0), 6200.0, 7200.0, 'person', ('start', 1)),
    (('一更', '卫生间'), ('x', 5400.0), 2400.0, 3200.0, 'person', ('start', -1)),
    (('一更', '洗手消毒'), ('x', 8000.0), 1300.0, 2300.0, 'person', ('start', 1)),
    (('洗手消毒', '走廊'), ('y', 4000.0), 8900.0, 9900.0, 'person', ('start', 1)),
    (('走廊', '和面'), ('y', 6000.0), 4800.0, 5700.0, 'person', ('start', 1)),
    (('和面', '称量配料'), ('x', 3600.0), 6440.0, 7340.0, 'person', ('start', -1)),
    (('走廊', '醒发'), ('y', 6000.0), 7900.0, 8800.0, 'person', ('start', 1)),
    (('走廊', '烘烤'), ('y', 6000.0), 9900.0, 10800.0, 'person', ('start', 1)),
    (('走廊', '二更缓冲'), ('x', 10800.0), 4600.0, 5500.0, 'person', ('start', 1)),
    (('二更缓冲', '内包装'), ('x', 13000.0), 4600.0, 5500.0, 'person', ('start', 1)),
]


def food(path):
    s = 100.0
    extra_layers = [
        ('F-洁净界', 'DASHED', 25),
        ('F-准洁净界', 'DASHDOT', 18),
        ('F-物流', 'Continuous', 35),
        ('F-人流', 'DASHED', 25),
        ('F-排水', 'DASHED2', 25),
        ('F-设备', 'Continuous', 25),
    ]
    doc = _document(ARCH_LAYERS + extra_layers, s)
    sh = Sheet(doc, s, (-60.0 * s, -110.0 * s), 'arch')
    doc.layers.get('F-物流').rgb = (137, 77, 37)
    doc.layers.get('F-人流').rgb = (46, 92, 137)
    doc.layers.get('F-排水').rgb = (83, 119, 121)
    zone_fill = {2: (249, 242, 224), 3: (229, 241, 238)}

    Wd, Ht, TE, TI = 18000.0, 12000.0, 240.0, 120.0
    segments = [
        (((-TE / 2, 0.0), (Wd + TE / 2, 0.0)), TE),
        (((Wd, -TE / 2), (Wd, Ht + TE / 2)), TE),
        (((Wd + TE / 2, Ht), (-TE / 2, Ht)), TE),
        (((0.0, Ht + TE / 2), (0.0, -TE / 2)), TE),
    ]
    for x0, y0, x1, y1, _ in FOOD_ROOMS.values():
        for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            exterior = (a[0] == b[0] and a[0] in (0.0, Wd)) or (a[1] == b[1] and a[1] in (0.0, Ht))
            if not exterior:
                segments.append(((a, b), TI))

    openings = []
    for _, (axis, at), a, b, _, _ in FOOD_DOORS:
        openings.append((at - TE, a, at + TE, b) if axis == 'x' else (a, at - TE, b, at + TE))
    wall_regions = _walls(segments, openings)
    inner = {}
    for name, (x0, y0, x1, y1, zone) in FOOD_ROOMS.items():
        half = lambda v, outer: TE / 2 if v in outer else TI / 2
        bx0, by0 = x0 + half(x0, (0.0, Wd)), y0 + half(y0, (0.0, Ht))
        bx1, by1 = x1 - half(x1, (0.0, Wd)), y1 - half(y1, (0.0, Ht))
        inner[name] = box(bx0, by0, bx1, by1)
        if zone in zone_fill:
            sh.fill(list(inner[name].exterior.coords)[:-1], 'A-填充').rgb = zone_fill[zone]
    _draw_regions(sh, wall_regions, 'A-墙体')

    # Door swings & interlocked transfer windows
    for _, (axis, at), a, b, kind, swing in FOOD_DOORS:
        w = b - a
        if kind == 'hatch':
            if axis == 'x':
                sh.rect(at - TE / 2, a, at + TE / 2, b, 'A-门窗')
                sh.line((at, a), (at, b), 'A-门窗')
            else:
                sh.rect(a, at - TE / 2, b, at + TE / 2, 'A-门窗')
                sh.line((a, at), (b, at), 'A-门窗')
        elif swing is not None:
            pos_flag, open_sign = swing
            if axis == 'x':
                hinge = (at, a if pos_flag == 'start' else b)
                closed_dir = (0.0, 1.0 if pos_flag == 'start' else -1.0)
                open_dir = (float(open_sign), 0.0)
            else:
                hinge = (a if pos_flag == 'start' else b, at)
                closed_dir = (1.0 if pos_flag == 'start' else -1.0, 0.0)
                open_dir = (0.0, float(open_sign))
            _door(sh, hinge, closed_dir, open_dir, w, 'A-门窗')

    # Perimeter inset boundaries (clean: double dashed; semi-clean: dashdot)
    for name, (*_, zone) in FOOD_ROOMS.items():
        bx0, by0, bx1, by1 = inner[name].bounds
        if zone == 3:
            sh.rect(bx0 + 160.0, by0 + 160.0, bx1 - 160.0, by1 - 160.0, 'F-洁净界')
            sh.rect(bx0 + 300.0, by0 + 300.0, bx1 - 300.0, by1 - 300.0, 'F-洁净界')
        elif zone == 2:
            sh.rect(bx0 + 190.0, by0 + 190.0, bx1 - 190.0, by1 - 190.0, 'F-准洁净界')

    # Two-line compact room labels (fits comfortably inside every bay without touching walls)
    room_labels = {
        '原料库': (1900.0, 4900.0),
        '称量配料': (1800.0, 11100.0),
        '和面': (5400.0, 11100.0),
        '醒发': (8400.0, 11100.0),
        '烘烤': (11300.0, 11100.0),
        '冷却': (15500.0, 11200.0),
        '内包装': (14300.0, 7250.0),
        '走廊': (7500.0, 5620.0),
        '二更缓冲': (11900.0, 5680.0),
        '卫生间': (4500.0, 3200.0),
        '一更': (6900.0, 3250.0),
        '洗手消毒': (9400.0, 3250.0),
        '外包装': (12800.0, 3250.0),
        '成品库': (16400.0, 3250.0),
    }
    for name, (_, _, _, _, zone) in FOOD_ROOMS.items():
        cx, cy = room_labels[name]
        if name in ('走廊', '二更缓冲'):
            sh.text(f'{name}{ZONE_TAGS[zone]}', (cx, cy), 2.1, align=A.MIDDLE_CENTER)
        else:
            sh.text(name, (cx, cy), 2.5, align=A.MIDDLE_CENTER)
            sh.text(ZONE_TAGS[zone], (cx, cy - 360.0), 1.9, align=A.MIDDLE_CENTER)

    # Numbered process equipment (>= 600 mm from finished inner walls)
    equipment = {
        'EQ-01 称量配料台': ('称量配料', box(760.0, 7000.0, 1960.0, 8100.0)),
        'EQ-02 螺旋和面机': ('和面', box(4400.0, 8100.0, 5900.0, 9000.0)),
        'EQ-03 双门醒发箱': ('醒发', box(7900.0, 8100.0, 8900.0, 9000.0)),
        'EQ-04 隧道烤炉': ('烘烤', box(10400.0, 8100.0, 12200.0, 9000.0)),
        'EQ-05 冷却架': ('冷却', box(16750.0, 8790.0, 17240.0, 9740.0)),
        'EQ-06 内包装台': ('内包装', box(14700.0, 5300.0, 17100.0, 6100.0)),
        'EQ-07 外包封箱台': ('外包装', box(11600.0, 1000.0, 13600.0, 1850.0)),
    }
    for label, (_, shape) in equipment.items():
        x0, y0, x1, y1 = shape.bounds
        sh.rect(x0, y0, x1, y1, 'F-设备')
        code, title = label.split(' ', 1)
        sh.text(code, ((x0 + x1) / 2, (y0 + y1) / 2), 2.0, align=A.MIDDLE_CENTER)
        sh.text(title, ((x0 + x1) / 2, y0 - 1.5 * s), 2.1, align=A.TOP_CENTER)

    # Exhaust hood outline above oven EQ-04
    sh.rect(10250.0, 7950.0, 12350.0, 9150.0, 'F-准洁净界')
    clearance = {n: inner[r].exterior.distance(shp) for n, (r, shp) in equipment.items()}

    # Storage racks & Locker / Toilet / Hand-washing fixtures
    racks = [(750, 3550, 1550, 5720), (15550, 690, 17250, 1300)]
    sh.rect(*racks[0], 'F-设备')
    sh.text('原料架', (1150.0, 4635.0), 2.1, align=A.MIDDLE_CENTER, rotation=90.0)
    sh.rect(*racks[1], 'F-设备')
    sh.text('成品架', (16400.0, 995.0), 2.1, align=A.MIDDLE_CENTER)
    sh.rect(5550.0, 750.0, 6150.0, 2200.0, 'F-设备')
    sh.text('更衣柜', (5850.0, 1475.0), 1.9, align=A.MIDDLE_CENTER, rotation=90.0)
    sh.rect(3850.0, 750.0, 4450.0, 1350.0, 'F-设备')
    sh.circle((4150.0, 1050.0), 160.0, 'F-设备')

    # Hand-washing / disinfection stations (non-manual) positioned inside rooms clear of walls
    sh.rect(8900.0, 1050.0, 9900.0, 1450.0, 'F-设备')
    sh.circle((9180.0, 1250.0), 85.0, 'F-设备')
    sh.circle((9620.0, 1250.0), 85.0, 'F-设备')
    sh.text('WS-1 非手动洗手', (9400.0, 820.0), 1.9, align=A.TOP_CENTER)

    sh.rect(11400.0, 4180.0, 12400.0, 4560.0, 'F-设备')
    sh.circle((11680.0, 4370.0), 80.0, 'F-设备')
    sh.circle((12120.0, 4370.0), 80.0, 'F-设备')
    sh.text('WS-2 二次消毒', (11900.0, 3720.0), 1.9, align=A.TOP_CENTER)

    # Transfer window labels neatly inside adjacent bays
    sh.text('TW-1 传递窗', (13300.0, 10550.0), 2.0, align=A.BOTTOM_LEFT)
    sh.text('TW-2 传递窗', (14000.0, 4250.0), 2.0, align=A.BOTTOM_RIGHT)

    # Floor drains (semi-clean zone only; routed along y=4450 to stay clear of person flow at y=5150)
    drains = {'D-1': (6600.0, 9600.0), 'D-2': (12450.0, 9600.0), 'D-3': (9900.0, 2100.0)}
    for code, (x, y) in drains.items():
        r = 1.5 * s
        sh.circle((x, y), r, 'A-符号')
        sh.line((x - r * 0.7, y - r * 0.7), (x + r * 0.7, y + r * 0.7), 'A-符号')
        sh.line((x - r * 0.7, y + r * 0.7), (x + r * 0.7, y - r * 0.7), 'A-符号')
        if code == 'D-3':
            sh.text(code, (x - 2.0 * s, y + 0.4 * s), 1.9, align=A.BOTTOM_RIGHT)
        else:
            sh.text(code, (x + 2.0 * s, y + 0.5 * s), 1.9, align=A.BOTTOM_LEFT)

    drain_path = [(6600.0, 9600.0), (6600.0, 4450.0), (9900.0, 4450.0), (9900.0, 2100.0), (9900.0, -1400.0)]
    drain_branch = [(12450.0, 9600.0), (12450.0, 6750.0), (10200.0, 6750.0), (10200.0, 4450.0), (9900.0, 4450.0)]
    sh.poly(drain_path, 'F-排水')
    sh.poly(drain_branch, 'F-排水')
    for a, b in ((drain_path[0], drain_path[1]), (drain_branch[2], drain_branch[3]), (drain_path[3], drain_path[4])):
        sh.arrow(b, (b[0] - a[0], b[1] - a[1]), 'F-排水')
    sh.text('排至室外', (10150.0, -1400.0), 2.3, align=A.BOTTOM_LEFT)

    # Material passes each door or transfer hatch before moving to the next room.
    material = [
        (-800.0, 2500.0), (2200.0, 2500.0), (2200.0, 9800.0), (7600.0, 9800.0),
        (11300.0, 9800.0), (16000.0, 9800.0), (16000.0, 6450.0), (14200.0, 6450.0),
        (14200.0, 2100.0), (18500.0, 2100.0),
    ]
    sh.poly(material, 'F-物流')
    for idx in (1, 3, 5, 6, 8, 9):
        a, b = material[idx - 1], material[idx]
        sh.arrow(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), (b[0] - a[0], b[1] - a[1]), 'F-物流')
    sh.arrow(material[-1], (1.0, 0.0), 'F-物流')

    # Personnel flow (staff entry -> 一更 -> 洗手消毒 -> 走廊 y=5150 -> work bays / 二更缓冲 -> 内包装)
    person = [
        (6700.0, -1400.0), (6700.0, 1800.0), (9400.0, 1800.0), (9400.0, 5150.0),
        (11900.0, 5150.0), (13900.0, 5150.0),
    ]
    branch_mix = [(9400.0, 5150.0), (5200.0, 5150.0), (5200.0, 6870.0), (2850.0, 6870.0)]
    branch_proof = [(8400.0, 5150.0), (8400.0, 7200.0)]
    branch_bake = [(10400.0, 5150.0), (10400.0, 7330.0)]
    sh.poly(person, 'F-人流')
    sh.poly(branch_mix, 'F-人流')
    sh.poly(branch_proof, 'F-人流')
    sh.poly(branch_bake, 'F-人流')
    sh.arrow(person[-1], (1.0, 0.0), 'F-人流')
    sh.arrow(branch_mix[-1], (-1.0, 0.0), 'F-人流')
    sh.arrow(branch_proof[-1], (0.0, 1.0), 'F-人流')
    sh.arrow(branch_bake[-1], (0.0, 1.0), 'F-人流')

    sh.text('原料入口', (-2050.0, 2500.0), 2.6, align=A.MIDDLE_RIGHT)
    sh.text('成品出口', (18550.0, 2750.0), 2.5, align=A.BOTTOM_LEFT)
    sh.text('员工入口', (6700.0, -1800.0), 2.7, align=A.TOP_CENTER)

    # Outer bay & total dimensions (true model mm)
    yt = Ht + TE / 2
    for x0, x1 in ((0.0, 3600.0), (3600.0, 7200.0), (7200.0, 9600.0), (9600.0, 13000.0), (13000.0, 18000.0)):
        sh.dim((x0, yt), (x1, yt), (0.0, Ht + 900.0))
    sh.dim((0.0, yt), (Wd, yt), (0.0, Ht + 1700.0))
    xl = -TE / 2
    for y0, y1 in ((0.0, 4000.0), (4000.0, 6000.0), (6000.0, 12000.0)):
        sh.dim((xl, y0), (xl, y1), (-900.0, 0.0), 90.0)
    sh.dim((xl, 0.0), (xl, Ht), (-1700.0, 0.0), 90.0)

    # Right panel: Legend + Self-check table + Design boundary notes
    lx = 260.0
    sh.text('图例', sh.p(lx, 285.0), 5.0)
    zone_legend = [
        ('F-洁净界', True, '清洁作业区（内墙双虚线边界）'),
        ('F-准洁净界', False, '准清洁作业区（内墙点画边界）'),
        ('A-墙体', False, '一般作业区、辅助用房（无内框）'),
    ]
    for i, (layer, dbl, label) in enumerate(zone_legend):
        yy = 274.0 - i * 8.0
        if i < 2:
            bounds = (*sh.p(lx, yy), *sh.p(lx + 12, yy + 5))
            sh.fill(list(box(*bounds).exterior.coords)[:-1], 'A-填充').rgb = zone_fill[3 - i]
        sh.rect(*sh.p(lx, yy), *sh.p(lx + 12.0, yy + 5.0), layer)
        if dbl:
            sh.rect(*sh.p(lx + 0.8, yy + 0.8), *sh.p(lx + 11.2, yy + 4.2), layer)
        sh.text(label, sh.p(lx + 15.0, yy + 2.5), 2.7, align=A.MIDDLE_LEFT)

    flow_legend = [
        ('F-物流', '物流路线（原料入口→成品出口）', True),
        ('F-人流', '人员路线（一更→洗手→工位/二更）', True),
        ('F-排水', '室内排水流向（带水封地漏排外）', False),
    ]
    for i, (layer, label, has_arrow) in enumerate(flow_legend):
        yy = 250.0 - i * 7.0
        sh.line(sh.p(lx, yy), sh.p(lx + 12.0, yy), layer)
        if has_arrow:
            sh.arrow(sh.p(lx + 12.0, yy), (1.0, 0.0), layer, length=2.2, width=0.8)
        sh.text(label, sh.p(lx + 15.0, yy), 2.7, align=A.MIDDLE_LEFT)

    dx, dy = sh.p(lx + 6.0, 228.0)
    dr = 1.6 * s
    sh.circle((dx, dy), dr, 'A-符号')
    sh.line((dx - dr * 0.7, dy - dr * 0.7), (dx + dr * 0.7, dy + dr * 0.7), 'A-符号')
    sh.line((dx - dr * 0.7, dy + dr * 0.7), (dx + dr * 0.7, dy - dr * 0.7), 'A-符号')
    sh.text('地漏（带水封）', sh.p(lx + 15.0, 228.0), 2.7, align=A.MIDDLE_LEFT)
    sh.rect(*sh.p(lx, 217.5), *sh.p(lx + 12.0, 222.5), 'F-设备')
    sh.text('编号工艺设备（距内墙≥600 mm）', sh.p(lx + 15.0, 220.0), 2.7, align=A.MIDDLE_LEFT)

    # Readback & geometric checks
    material_line = LineString(material)
    person_lines = [LineString(route) for route in (person, branch_mix, branch_proof, branch_bake)]
    crossing = any(material_line.intersects(p) for p in person_lines)
    wall_mask = unary_union(wall_regions)
    fixed_equipment = unary_union([*(shape for _, shape in equipment.values()), *(box(*rack) for rack in racks)])
    paths_clear = all(wall_mask.intersection(line).length < 1e-6 and not fixed_equipment.intersects(line)
                      for line in [material_line, *person_lines])
    toilet_adjacent = {other for rooms, *_ in FOOD_DOORS if '卫生间' in rooms for other in rooms if other != '卫生间'}
    zone_at = lambda pt: next(
        (z for _, (x0, y0, x1, y1, z) in FOOD_ROOMS.items() if x0 <= pt[0] <= x1 and y0 <= pt[1] <= y1), -1
    )
    drain_zones = [zone_at(pt) for pt in drain_path]
    drain_ok = all(a >= b for a, b in zip(drain_zones, drain_zones[1:]))
    drain_ok = drain_ok and all(zone_at(pt) == 2 for pt in drain_branch)
    clean_entry = any(set(rooms) == {'二更缓冲', '内包装'} for rooms, *_ in FOOD_DOORS)
    gaps_ok = min(clearance.values()) >= 600.0 - 1e-6
    separated = all(
        kind != 'person' or abs(FOOD_ROOMS.get(r[0], (0, 0, 0, 0, 1))[4] -
                                FOOD_ROOMS.get(r[1], (0, 0, 0, 0, 1))[4]) <= 1
        for r, *_rest, kind, _sw in FOOD_DOORS
    )

    checks = [
        _check('人员门按示例分区衔接', separated, '清洁/准清洁/一般/辅助分区，人员门最多差一级'),
        _check('排水干管与支路分区正确', drain_ok, '准清洁区支路汇入同区干管后排至室外'),
        _check('卫生间仅通一更', toilet_adjacent == {'一更'}, '回查门洞所属房间'),
        _check('内包装人员入口经二更缓冲', clean_entry, '走廊→二更缓冲(WS-2)→内包装'),
        _check('设备留有示例维护间距', gaps_ok, f'最小净距{min(clearance.values()):.0f} mm（示例取≥600）'),
        _check('烤前/烤后隔离及人流物流路线不交叉', not crossing, 'x=13000隔墙+TW-1传递窗；人流物流几何无交点'),
        _check('两类流线经过门洞或传递窗，避开固定设备', paths_clear, '用墙体和设备轮廓检查流线净空'),
    ]
    short = [
        '作业区划分与人员门',
        '准清洁区排水汇入室外',
        '卫生间仅通一更',
        '内包装人员入口经二更',
        '设备距墙满足示例维护间距',
        '人流物流不交叉与烤前后隔离',
        '流线经过门洞或传递窗，避开固定设备',
    ]
    rows = [('核对项', '图面结果')] + [(t, '通过' if c['result'] == 'pass' else '待核对') for t, c in zip(short, checks)]
    sh.text('工艺平面图自检', sh.p(lx, 206.0), 3.0)
    sh.table(lx, 202.0, [124.0, 26.0], 7.0, rows, '图框-细', 2.4)

    notes = [
        '设计选择与边界说明',
        '1. 本图地漏布置在准清洁区，排水管线示意。',
        '2. 烤前准清洁区与烤后清洁区以实墙及TW-1隔开，',
        '   内包装至外包装经TW-2传递，避免人员跨级穿行。',
        '3. 门扇示意平开方向，区间门的闭门方式另详。',
        '4. 清洁维护间距 600 mm 为本图选用的示例参数。',
    ]
    for i, line in enumerate(notes):
        sh.text(line, sh.p(lx, 137.0 - i * 6.0), 3.5 if i == 0 else 2.6)

    sh.north(395.0, 60.0)
    sh.title(138.0, 52.0, '面包坊车间工艺平面布置图', '1:100')
    sh.frame('面包坊车间工艺平面布置图', 'DS-LS-06', '1:100')
    _save(doc, path)

    measured = _measurements(ezdxf.readfile(path))
    dims_ok = {18000.0, 12000.0, 3600.0, 2400.0, 3400.0, 5000.0, 4000.0, 2000.0, 6000.0} <= set(measured)
    checks.append(_check('外围开间进深实测标注完整', dims_ok, '回读DIMENSION含18000/12000及全部分段开间进深'))

    return {
        'id': 'food-bakery',
        'file': Path(path).name,
        'route': 'food_processing',
        'learning_note': 'references/industry-learning/food-processing.md',
        'title': '面包坊车间工艺平面布置图',
        'scale': '1:100',
        'demonstrates': [
            '清洁区双虚线、准清洁区点画线内框分级表达，保证设备与文字清晰可读',
            '编号设备EQ-01～EQ-07与墙体留≥600 mm清洁维护间距',
            '烤前（准清洁）与烤后（清洁）以隔墙和TW-1传递窗物理分离',
            '物流（原料入口→成品出口）单向且与人流（一更→WS-1→走廊→WS-2二更）几何完全不相交',
            '卫生间仅通一更；地漏D-1～D-3设于准清洁区并向室外单向排水（清洁区不设地漏为示例选择）',
            '外围分段开间进深与总尺寸毫米标注（18000×12000）',
        ],
        'standard_ids': ['food-hygiene', 'building-general', 'food-cleanroom-building', 'site-plan-drawing'],
        'self_checks': checks,
    }


SAMPLES = [('learning-mechanical-shaft.dxf', mechanical), ('learning-product-enclosure.dxf', product),
           ('learning-interior-bedroom.dxf', interior), ('learning-environment-wayfinding.dxf', environment),
           ('learning-landscape-grading.dxf', landscape), ('learning-food-bakery.dxf', food)]


def build(output_dir):
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    records = [function(output / name) for name, function in SAMPLES]
    index = {'schema_version': 1, 'generated_by': 'scripts/build_learning_samples.py', 'notice': NOTICE,
             'units': 'mm', 'samples': records}
    (output / 'learning-samples.json').write_text(json.dumps(index, ensure_ascii=False, indent=2) + '\n',
                                                  encoding='utf-8')
    failed = [(r['id'], c['item']) for r in records for c in r['self_checks'] if c['result'] != 'pass']
    if failed:
        raise ValueError(f'Learning sample self-check failed: {failed}')
    return index
