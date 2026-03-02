# -*- coding: utf-8 -*-
"""QElectroTech (.elmt) collection importer for SGK ELEKTRO.

Goal:
- Read a QET collection folder (recursively).
- Build category tree from folders (optionally guided by qet_directory files).
- Parse each .elmt (XML) and convert drawing primitives to SVG.
- Extract terminals as pins.

Normalization mode (B):
- Compute bounding box of all primitives + terminals.
- Translate all coordinates so minX/minY become 0 (with margin).
- Store SVG with viewBox starting at (0,0).
- Store pins in the same normalized coordinate space.

This module does NOT touch the GUI; it is used by the Library Manager dialog.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import math
import re
import xml.etree.ElementTree as ET
from typing import Dict, Iterable, List, Optional, Tuple


# -----------------------------
# Data models
# -----------------------------

@dataclass
class QETPin:
    name: str
    x: float
    y: float
    orientation: str = ""
    pin_type: str = "Generic"


@dataclass
class QETSymbol:
    name: str
    code: str
    svg: str
    viewbox: Tuple[float, float, float, float]  # x,y,w,h (after normalization)
    pins: List[QETPin]
    names_by_lang: Dict[str, str]


@dataclass
class ScanResult:
    root: Path
    categories: List[str]          # relative folder paths
    symbols: List[Tuple[str, Path]]  # (category_rel_path, elmt_file_path)


# -----------------------------
# Helpers
# -----------------------------

_STYLE_COLOR_RE = re.compile(r"(?:^|;)color:([^;]+)")
_STYLE_FILL_RE = re.compile(r"(?:^|;)filling:([^;]+)")
_STYLE_WEIGHT_RE = re.compile(r"(?:^|;)line-weight:([^;]+)")

def _parse_style(style: str) -> Tuple[str, str, float]:
    """Return (stroke, fill, stroke_width) in SVG terms."""
    stroke = "black"
    fill = "none"
    stroke_width = 1.0

    if style:
        m = _STYLE_COLOR_RE.search(style)
        if m:
            stroke = m.group(1).strip()

        m = _STYLE_FILL_RE.search(style)
        if m:
            f = m.group(1).strip()
            if f and f.lower() != "none":
                # QET uses 'black' or '#rrggbb'
                fill = f
            else:
                fill = "none"

        m = _STYLE_WEIGHT_RE.search(style)
        if m:
            w = m.group(1).strip().lower()
            # QET uses keywords like "normal" – keep 1.0 for now.
            if w.isdigit():
                stroke_width = float(w)

    return stroke, fill, stroke_width


def _float(v: Optional[str], default: float = 0.0) -> float:
    try:
        return float(v)
    except Exception:
        return default


def _bbox_union(b: Optional[Tuple[float,float,float,float]], b2: Tuple[float,float,float,float]) -> Tuple[float,float,float,float]:
    if b is None:
        return b2
    x1,y1,x2,y2 = b
    a1,b1,a2,b2_ = b2
    return (min(x1,a1), min(y1,b1), max(x2,a2), max(y2,b2_))


def _arc_to_svg_path(x: float, y: float, w: float, h: float, start_deg: float, angle_deg: float) -> str:
    """Convert QET arc (ellipse bbox + start + angle) to SVG path.

    QET arc:
      bbox at (x,y) with width/height, start angle degrees, sweep angle degrees.
    SVG arc needs endpoints. We'll compute endpoints on the ellipse.
    """
    rx = w / 2.0
    ry = h / 2.0
    cx = x + rx
    cy = y + ry

    def pt(deg: float) -> Tuple[float,float]:
        rad = math.radians(deg)
        return (cx + rx * math.cos(rad), cy + ry * math.sin(rad))

    a0 = start_deg
    a1 = start_deg + angle_deg
    x0,y0 = pt(a0)
    x1,y1 = pt(a1)

    large_arc = 1 if abs(angle_deg) > 180 else 0
    sweep = 1 if angle_deg >= 0 else 0

    return f"M {x0:.3f} {y0:.3f} A {rx:.3f} {ry:.3f} 0 {large_arc} {sweep} {x1:.3f} {y1:.3f}"


# -----------------------------
# Scanning
# -----------------------------

def scan_qet_collection(root_folder: str) -> ScanResult:
    root = Path(root_folder).expanduser().resolve()
    if not root.exists():
        raise FileNotFoundError(str(root))

    categories = set()
    symbols: List[Tuple[str, Path]] = []

    for p in root.rglob("*.elmt"):
        try:
            rel_folder = str(p.parent.relative_to(root)).replace("\\", "/")
        except Exception:
            rel_folder = ""
        categories.add(rel_folder)
        symbols.append((rel_folder, p))

    # keep root category as "" if symbols exist in root
    categories_list = sorted(categories, key=lambda s: (s.count("/"), s))
    symbols.sort(key=lambda t: (t[0], t[1].name.lower()))
    return ScanResult(root=root, categories=categories_list, symbols=symbols)


# -----------------------------
# Parsing / Conversion
# -----------------------------

_XML10_VALID_RANGES = (
    (0x9, 0x9), (0xA, 0xA), (0xD, 0xD),
    (0x20, 0xD7FF),
    (0xE000, 0xFFFD),
    (0x10000, 0x10FFFF),
)


def _is_valid_xml10_codepoint(cp: int) -> bool:
    for a, b in _XML10_VALID_RANGES:
        if a <= cp <= b:
            return True
    return False


_NUMREF_RE = re.compile(r"&#(x[0-9A-Fa-f]+|\d+);")


def _sanitize_xml_text(s: str) -> str:
    """Sanitize invalid XML 1.0 chars and numeric refs in QET .elmt files."""
    # Drop illegal literal characters (except TAB/LF/CR)
    s = "".join(ch for ch in s if _is_valid_xml10_codepoint(ord(ch)))

    def _fix_ref(m: re.Match) -> str:
        token = m.group(1)
        try:
            cp = int(token[1:], 16) if token.lower().startswith("x") else int(token, 10)
        except Exception:
            return ""
        return m.group(0) if _is_valid_xml10_codepoint(cp) else ""

    return _NUMREF_RE.sub(_fix_ref, s)


def _sanitize_xml_bytes(raw: bytes) -> bytes:
    try:
        s = raw.decode("utf-8")
    except Exception:
        s = raw.decode("utf-8", errors="replace")
    s = _sanitize_xml_text(s)
    return s.encode("utf-8")




def parse_elmt_to_symbol(elmt_path: Path, normalize: bool = True, margin: float = 2.0) -> QETSymbol:
    raw = _sanitize_xml_bytes(elmt_path.read_bytes())
    root = ET.fromstring(raw)

    # Name: prefer english, fallback to any.
    # Also collect all localized names for DB i18n storage.
    name = elmt_path.stem
    names_by_lang: Dict[str, str] = {}
    names = root.find("names")
    if names is not None:
        en = None
        anyn = None
        for n in names.findall("name"):
            lang = (n.attrib.get("lang") or "").lower()
            val = (n.text or "").strip()
            if not val:
                continue
            if lang:
                names_by_lang[str(lang)] = val
            if anyn is None:
                anyn = val
            if lang == "en":
                en = val
        name = en or anyn or name

    code = elmt_path.stem

    desc = root.find("description")
    if desc is None:
        # no drawing: create minimal empty SVG
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"></svg>'
        return QETSymbol(name=name, code=code, svg=svg, viewbox=(0,0,10,10), pins=[], names_by_lang=names_by_lang)

    pins: List[QETPin] = []
    svg_elems: List[str] = []
    bbox = None  # (minx,miny,maxx,maxy)

    # iterate primitives
    for node in list(desc):
        tag = node.tag

        if tag == "terminal":
            px = _float(node.attrib.get("x"))
            py = _float(node.attrib.get("y"))
            pins.append(QETPin(
                name=node.attrib.get("name",""),
                x=px, y=py,
                orientation=node.attrib.get("orientation",""),
                pin_type=node.attrib.get("type","Generic"),
            ))
            bbox = _bbox_union(bbox, (px, py, px, py))
            continue

        if tag == "line":
            x1 = _float(node.attrib.get("x1"))
            y1 = _float(node.attrib.get("y1"))
            x2 = _float(node.attrib.get("x2"))
            y2 = _float(node.attrib.get("y2"))
            style = node.attrib.get("style","")
            stroke, fill, sw = _parse_style(style)
            svg_elems.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{sw}" fill="none" />')
            bbox = _bbox_union(bbox, (min(x1,x2), min(y1,y2), max(x1,x2), max(y1,y2)))
            continue

        if tag == "rect":
            x = _float(node.attrib.get("x"))
            y = _float(node.attrib.get("y"))
            w = _float(node.attrib.get("width"))
            h = _float(node.attrib.get("height"))
            style = node.attrib.get("style","")
            stroke, fill, sw = _parse_style(style)
            svg_elems.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" stroke="{stroke}" stroke-width="{sw}" fill="{fill}" />')
            bbox = _bbox_union(bbox, (x, y, x+w, y+h))
            continue

        if tag == "ellipse":
            x = _float(node.attrib.get("x"))
            y = _float(node.attrib.get("y"))
            w = _float(node.attrib.get("width"))
            h = _float(node.attrib.get("height"))
            cx = x + w/2.0
            cy = y + h/2.0
            rx = w/2.0
            ry = h/2.0
            style = node.attrib.get("style","")
            stroke, fill, sw = _parse_style(style)
            svg_elems.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" stroke="{stroke}" stroke-width="{sw}" fill="{fill}" />')
            bbox = _bbox_union(bbox, (x, y, x+w, y+h))
            continue

        if tag == "circle":
            cx = _float(node.attrib.get("cx"))
            cy = _float(node.attrib.get("cy"))
            r = _float(node.attrib.get("r"))
            style = node.attrib.get("style","")
            stroke, fill, sw = _parse_style(style)
            svg_elems.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke="{stroke}" stroke-width="{sw}" fill="{fill}" />')
            bbox = _bbox_union(bbox, (cx-r, cy-r, cx+r, cy+r))
            continue

        if tag == "polygon":
            # QET polygon: x1,y1,x2,y2,... in attributes
            pts = []
            i = 1
            while True:
                kx = f"x{i}"
                ky = f"y{i}"
                if kx not in node.attrib or ky not in node.attrib:
                    break
                pts.append((_float(node.attrib.get(kx)), _float(node.attrib.get(ky))))
                i += 1
            if pts:
                pts_s = " ".join([f"{x},{y}" for x,y in pts])
                style = node.attrib.get("style","")
                stroke, fill, sw = _parse_style(style)
                svg_elems.append(f'<polygon points="{pts_s}" stroke="{stroke}" stroke-width="{sw}" fill="{fill}" />')
                xs = [p[0] for p in pts]; ys=[p[1] for p in pts]
                bbox = _bbox_union(bbox, (min(xs), min(ys), max(xs), max(ys)))
            continue

        if tag == "arc":
            x = _float(node.attrib.get("x"))
            y = _float(node.attrib.get("y"))
            w = _float(node.attrib.get("width"))
            h = _float(node.attrib.get("height"))
            start = _float(node.attrib.get("start"))
            angle = _float(node.attrib.get("angle"))
            style = node.attrib.get("style","")
            stroke, fill, sw = _parse_style(style)
            d = _arc_to_svg_path(x, y, w, h, start, angle)
            svg_elems.append(f'<path d="{d}" stroke="{stroke}" stroke-width="{sw}" fill="none" />')
            bbox = _bbox_union(bbox, (x, y, x+w, y+h))
            continue

        if tag in ("text", "dynamic_text"):
            # QET text stored in attrib 'text'
            t = node.attrib.get("text","")
            x = _float(node.attrib.get("x"))
            y = _float(node.attrib.get("y"))
            # QET y is baseline-ish; keep as is
            fill = node.attrib.get("color","#000000")
            rot = _float(node.attrib.get("rotation"), 0.0)
            # font parsing: take size after comma if possible
            font = node.attrib.get("font","")
            size = 5
            try:
                parts = font.split(",")
                if len(parts) >= 2 and parts[1].strip().lstrip("-").isdigit():
                    size = abs(int(parts[1].strip()))
            except Exception:
                pass
            if rot:
                svg_elems.append(f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" transform="rotate({rot} {x} {y})">{_escape_xml(t)}</text>')
            else:
                svg_elems.append(f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}">{_escape_xml(t)}</text>')
            bbox = _bbox_union(bbox, (x, y, x, y))
            continue

    # fallback bbox
    if bbox is None:
        bbox = (0.0, 0.0, 10.0, 10.0)

    minx,miny,maxx,maxy = bbox
    if normalize:
        dx = -minx + margin
        dy = -miny + margin
        vb_w = (maxx - minx) + margin*2
        vb_h = (maxy - miny) + margin*2

        # translate SVG elements by wrapping in <g transform>
        body = "\n  ".join(svg_elems)
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" '
            f'viewBox="0 0 {vb_w:.3f} {vb_h:.3f}">\n'
            f'  <g transform="translate({dx:.3f},{dy:.3f})">\n  {body}\n  </g>\n'
            '</svg>'
        )

        # translate pins
        for p in pins:
            p.x += dx
            p.y += dy

        viewbox = (0.0, 0.0, float(vb_w), float(vb_h))
    else:
        vb_w = maxx - minx
        vb_h = maxy - miny
        body = "\n  ".join(svg_elems)
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" '
            f'viewBox="{minx:.3f} {miny:.3f} {vb_w:.3f} {vb_h:.3f}">\n'
            f'  {body}\n'
            '</svg>'
        )
        viewbox = (float(minx), float(miny), float(vb_w), float(vb_h))

    return QETSymbol(name=name, code=code, svg=svg, viewbox=viewbox, pins=pins, names_by_lang=names_by_lang)


def _escape_xml(s: str) -> str:
    return (s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
             .replace('"',"&quot;").replace("'","&apos;"))
