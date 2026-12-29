"""
pxp.py - building blocks for printable high school play-by-play guides (reportlab).

Import it from a game's build script:
    import sys; sys.path.insert(0, "path/to/toolkit")
    from pxp import *

Everything here is team-neutral. A game build supplies the data (records, players,
stats, storylines) and stacks these pieces into a `story` list, then calls build_pdf().

Pieces:
    Styles + helpers ........ P, band, tbl, bare, tstyle, small/body/cell styles
    Document ................ build_pdf(out, team_a, team_b, story)  (portrait "p" + landscape "L" templates)
    Spotting boards ......... spotting_board(...)  landscape card grid + side panel
    Maps .................... basketball_court(width_in, paint)  hockey_rink(width_in, paint)
                              court_page(...), rink_page(...)  full pages with "also call it" tables
    Verbs ................... BASKETBALL_OFFENSE, BASKETBALL_DEFENSE, HOCKEY_OFFENSE, HOCKEY_DEFENSE, verb_page(...)
    Logs .................... half_totals_page(...) (basketball)  scoring_log_page(...) (hockey)
    One-page game sheet ..... game_sheet(...)  both rosters + notes/verbs column + map + team stats
"""
import math
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Table, TableStyle,
                                PageBreak, NextPageTemplate)
from reportlab.graphics.shapes import Drawing, Rect, Line, PolyLine, Circle, String, Group, Polygon

# ---------------------------------------------------------------- styles
GREY = colors.HexColor("#555555")
LG = colors.HexColor("#EFEFEF")
NEUTRAL = colors.HexColor("#4A5568")     # shared pages (matchup, verbs, maps); keeps clear of a black team color
VERIFY_RED = colors.HexColor("#8A1C1C")
GRIDC = colors.HexColor("#9A9A9A")

body = ParagraphStyle("body", fontName="Helvetica", fontSize=10, leading=12.6)
small = ParagraphStyle("small", parent=body, fontSize=8.6, leading=10.4, textColor=GREY)
cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=9.3, leading=11)
cellb = ParagraphStyle("cellb", parent=cell, fontName="Helvetica-Bold")
h2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=12, leading=15, spaceBefore=6, spaceAfter=3)
title = ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=24, leading=28, alignment=TA_CENTER)
sub = ParagraphStyle("sub", fontName="Helvetica", fontSize=12.5, leading=16, alignment=TA_CENTER)
band_style = ParagraphStyle("band", fontName="Helvetica-Bold", fontSize=15, leading=18, textColor=colors.white)
s6 = ParagraphStyle("s6", fontName="Helvetica", fontSize=6.6, leading=7.8)
s6b = ParagraphStyle("s6b", parent=s6, fontName="Helvetica-Bold")
s7 = ParagraphStyle("s7", fontName="Helvetica", fontSize=7.4, leading=8.7)
s7b = ParagraphStyle("s7b", parent=s7, fontName="Helvetica-Bold")
s7w = ParagraphStyle("s7w", parent=s7b, textColor=colors.white)
s8w = ParagraphStyle("s8w", fontName="Helvetica-Bold", fontSize=8.6, leading=10, textColor=colors.white)

PORTRAIT_W = 7.5 * inch     # letter, 0.5" margins
LANDSCAPE_W = 10.2 * inch   # landscape letter, 0.4" margins
NB = "&nbsp;"


def P(t, s=cell):
    return Paragraph(str(t), s)


def band(text, color, right="", width=PORTRAIT_W):
    """Colored header band for the top of a page."""
    t = Table([[P(text, band_style), P(right, ParagraphStyle("br", parent=band_style, fontSize=10, alignment=2))]],
              colWidths=[width * 0.66, width * 0.34], rowHeights=[0.42 * inch])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), color), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8)]))
    return t


def tbl(rows, widths, color=None, light=None, header=True, pad=3, bold_first_col=False, zebra=True):
    """Grid table. Strings become Paragraphs; header row is white on `color` (built before Table so it stays readable)."""
    data = [[c if not isinstance(c, str) else P(c, cellb if (header and i == 0) or (bold_first_col and j == 0) else cell)
             for j, c in enumerate(r)] for i, r in enumerate(rows)]
    if header and color is not None:
        data[0] = [P(h, ParagraphStyle("hw", parent=cellb, textColor=colors.white)) if isinstance(h, str) else h for h in rows[0]]
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    st = [("GRID", (0, 0), (-1, -1), 0.4, GRIDC), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
          ("TOPPADDING", (0, 0), (-1, -1), pad), ("BOTTOMPADDING", (0, 0), (-1, -1), pad),
          ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4)]
    if header and color is not None:
        st.append(("BACKGROUND", (0, 0), (-1, 0), color))
    if zebra and light is not None:
        st += [("BACKGROUND", (0, i), (-1, i), light) for i in range(1 if header else 0, len(rows)) if i % 2 == 0]
    t.setStyle(TableStyle(st))
    return t


def tstyle(extra=(), pad=1.6):
    return TableStyle([("GRID", (0, 0), (-1, -1), 0.4, GRIDC), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                       ("TOPPADDING", (0, 0), (-1, -1), pad), ("BOTTOMPADDING", (0, 0), (-1, -1), pad),
                       ("LEFTPADDING", (0, 0), (-1, -1), 2.5), ("RIGHTPADDING", (0, 0), (-1, -1), 2.5)] + list(extra))


def bare(rows, widths, valign="TOP"):
    """Layout-only table (no grid, no padding) for placing blocks side by side."""
    t = Table(rows, colWidths=widths)
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), valign)] +
                          [(k, (0, 0), (-1, -1), 0) for k in ("LEFTPADDING", "RIGHTPADDING", "TOPPADDING", "BOTTOMPADDING")]))
    return t


# ---------------------------------------------------------------- document
def build_pdf(out, team_a, team_b, story, title_text=None):
    """Portrait template "p" and landscape template "L". Switch with NextPageTemplate("L") before a PageBreak.
    Footer on every page: '<A> vs. <B> · page N'."""
    def footer(canv, doc):
        canv.saveState()
        canv.setFont("Helvetica", 8.5)
        canv.setFillColor(GREY)
        canv.drawCentredString(canv._pagesize[0] / 2, 0.3 * inch, f"{team_a} vs. {team_b} \u00b7 page {doc.page}")
        canv.restoreState()
    doc = BaseDocTemplate(out, pagesize=letter, leftMargin=0.5 * inch, rightMargin=0.5 * inch, topMargin=0.5 * inch,
                          bottomMargin=0.5 * inch, title=title_text or f"{team_b} at {team_a} PxP guide")
    fp = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="fp", leftPadding=0, rightPadding=0,
               topPadding=0, bottomPadding=0)
    LS = landscape(letter)
    fl = Frame(0.4 * inch, 0.45 * inch, LS[0] - 0.8 * inch, LS[1] - 0.85 * inch, id="fl", leftPadding=0, rightPadding=0,
               topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id="p", frames=[fp], onPage=footer, pagesize=letter),
                          PageTemplate(id="L", frames=[fl], onPage=footer, pagesize=LS)])
    doc.build(story)
    return out


# ---------------------------------------------------------------- spotting board (landscape)
_num = ParagraphStyle("num", fontName="Helvetica-Bold", fontSize=26, leading=28, alignment=TA_CENTER)
_tag = ParagraphStyle("tag", fontName="Helvetica-Bold", fontSize=6.8, leading=8, alignment=TA_CENTER, textColor=colors.white)
_pan_h = ParagraphStyle("panh", fontName="Helvetica-Bold", fontSize=9.4, leading=11, textColor=colors.white)
_pan_b = ParagraphStyle("panb", fontName="Helvetica", fontSize=8.4, leading=10)


def _card(p, color, light, w, h, compact, tag_text):
    """p = dict(num, name, meta, stat, note, hi[, tag]). hi=True fills the number block (starter / top scorer / goalie)."""
    sc = 0.78 if compact else 1.0
    num_s = ParagraphStyle("n2", parent=_num, fontSize=26 * sc, leading=28 * sc, textColor=colors.white if p.get("hi") else color)
    cname = ParagraphStyle("cn", fontName="Helvetica-Bold", fontSize=11.2 * (0.85 if compact else 1), leading=13 * (0.85 if compact else 1))
    cmeta = ParagraphStyle("cm", fontName="Helvetica", fontSize=8.8 * (0.85 if compact else 1), leading=10.4 * (0.85 if compact else 1))
    cstat = ParagraphStyle("cs", parent=cmeta, fontName="Helvetica-Bold")
    cnote = ParagraphStyle("cno", parent=cmeta, fontSize=cmeta.fontSize * 0.95)
    left = [P(p.get("num") or NB, num_s)]
    if p.get("hi"):
        left.append(P(p.get("tag", tag_text), _tag))
    right = [P(p.get("name") or NB, cname), P(p.get("meta") or NB, cmeta),
             P("Say: ____________________", ParagraphStyle("pr", parent=cmeta, textColor=GREY)),   # pronunciation stays blank
             P(p.get("stat") or NB, cstat), P(p.get("note") or NB, cnote)]
    lw = (0.48 if compact else 0.62) * inch
    t = Table([[left, right]], colWidths=[lw, w - lw - 0.06 * inch], rowHeights=[h - 0.06 * inch])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("VALIGN", (0, 0), (0, 0), "MIDDLE"),
                           ("BACKGROUND", (0, 0), (0, 0), color if p.get("hi") else light),
                           ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 2),
                           ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
                           ("BOX", (0, 0), (-1, -1), 1.5 if p.get("hi") else 0.6, color if p.get("hi") else colors.HexColor("#8A8A8A"))]))
    return t


def spotting_board(title_text, right_text, color, light, players, sections, ncol=3, card_h=1.74 * inch,
                   tag_text="PROJ.<br/>STARTER", panel_w=2.75 * inch):
    """Landscape page: player cards (ncol across) + right panel of (heading, [lines]) sections.
    12 players fit at ncol=3; ~24 at ncol=4 with card_h ~1.15in (hockey)."""
    grid_w = LANDSCAPE_W - panel_w - 0.12 * inch
    cw = grid_w / ncol
    players = list(players)
    while len(players) % ncol or len(players) < 12:
        players.append({})
    cards = [_card(p, color, light, cw, card_h, ncol > 3, tag_text) for p in players]
    grid = Table([cards[i:i + ncol] for i in range(0, len(cards), ncol)], colWidths=[cw] * ncol,
                 rowHeights=[card_h] * (len(cards) // ncol))
    grid.setStyle(TableStyle([(k, (0, 0), (-1, -1), 1.5) for k in ("LEFTPADDING", "RIGHTPADDING", "TOPPADDING", "BOTTOMPADDING")]))
    rows, st = [], [("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                    ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
                    ("BOX", (0, 0), (-1, -1), 0.8, color), ("VALIGN", (0, 0), (-1, -1), "TOP")]
    for head, lines in sections:
        st.append(("BACKGROUND", (0, len(rows)), (0, len(rows)), color))
        rows.append([P(head, _pan_h)])
        rows.append([[P("\u2022 " + l, _pan_b) for l in lines]])
        st.append(("BACKGROUND", (0, len(rows) - 1), (0, len(rows) - 1), light))
    panel = Table(rows, colWidths=[panel_w])
    panel.setStyle(TableStyle(st))
    hb = Table([[P(title_text, band_style), P(right_text, ParagraphStyle("br2", parent=band_style, fontSize=9.6, leading=12, alignment=2))]],
               colWidths=[LANDSCAPE_W * 0.56, LANDSCAPE_W * 0.44], rowHeights=[0.42 * inch])
    hb.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), color), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                            ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8)]))
    return [hb, Spacer(1, 4), bare([[grid, panel]], [grid_w + 0.12 * inch, panel_w])]


# ---------------------------------------------------------------- map drawing helpers
def _label(X, Y, x, y, t, size, bold=True, box=True, color=colors.HexColor("#222222")):
    g = Group()
    w = len(t) * size * 0.52
    if box:
        g.add(Rect(X(x) - w / 2 - 1.5, Y(y) - 2, w + 3, size + 2.5, fillColor=colors.white, strokeColor=None, fillOpacity=0.88))
    g.add(String(X(x), Y(y), t, fontName="Helvetica-Bold" if bold else "Helvetica-Oblique", fontSize=size, fillColor=color,
                 textAnchor="middle"))
    return g


def _arc_pts(cx, cy, r, a0, a1, n=48):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


def basketball_court(width_in, paint=colors.HexColor("#DDE6F5"), compact=False):
    """High school half court (84 x 50 court): 19'9" arc, 12 ft lane, FT line 15 ft from the board.
    Baseline at top, time line at bottom. Left/right = the offense facing the basket."""
    S = width_in * inch / (56.0 if not compact else 52.0)
    MX = (3 if not compact else 1) * S
    MT, MB = 3.2 * S, 2.6 * S
    DW, DH = 50 * S + 2 * MX, 42 * S + MT + MB
    LINE = colors.HexColor("#5A4632")
    X = lambda x: MX + (x + 25) * S
    Y = lambda y: DH - MT - y * S
    pl = lambda pts, w=1.2: PolyLine(sum(([X(a), Y(b)] for a, b in pts), []), strokeColor=LINE, strokeWidth=w)
    fs = max(5.0, S * (1.75 if compact else 1.65))
    d = Drawing(DW, DH)
    d.add(Rect(X(-25), Y(42), 50 * S, 42 * S, fillColor=colors.HexColor("#F3E3C3"), strokeColor=LINE, strokeWidth=1.6))
    d.add(Rect(X(-6), Y(19), 12 * S, 19 * S, fillColor=paint, strokeColor=LINE, strokeWidth=1))
    d.add(pl(_arc_pts(0, 19, 6, 0, 180)))
    for a in range(180, 360, 30):
        d.add(pl(_arc_pts(0, 19, 6, a, a + 15, 6)))
    for sx in (-1, 1):
        d.add(Line(X(sx * 19.75), Y(0), X(sx * 19.75), Y(5.25), strokeColor=LINE, strokeWidth=1.2))
    d.add(pl(_arc_pts(0, 5.25, 19.75, 0, 180, 90)))
    d.add(Line(X(-3), Y(4), X(3), Y(4), strokeColor=colors.black, strokeWidth=2.2))
    d.add(Circle(X(0), Y(5.25), 0.75 * S, fillColor=None, strokeColor=colors.HexColor("#E0601B"), strokeWidth=1.4))
    d.add(pl(_arc_pts(0, 42, 6, 180, 360)))
    L = lambda *a, **k: d.add(_label(X, Y, *a, **k))
    L(0, -2.0, "BASELINE", fs, box=False)
    L(0, 40.0, "TIME LINE", fs, box=False)
    L(0, 12.3, "PAINT", fs)
    L(0, 9.0, "low post", fs, False)
    L(0, 16.4, "high post", fs, False)
    L(0, 20.0, "FT line", fs, False)
    L(0, 28.0, "TOP OF THE KEY" if not compact else "TOP", fs)
    L(0, 35.5, "logo / deep", fs, False)
    for sx, sd in ((-1, "L"), (1, "R")):
        L(sx * 9.4, 7.8, sd + " block", fs)
        L(sx * 12.0, 2.0, "short corner" if not compact else "short crnr", fs, False)
        L(sx * 22.4, 2.0, "corner", fs * 0.95, False, False)
        L(sx * 8.8, 21.4, sd + " elbow", fs)
        L(sx * 12.6, 14.0, "mid-range" if not compact else "mid", fs, False, False)
        L(sx * 20.0, 23.2, sd + " wing", fs)
        L(sx * 10.6, 30.6, sd + " slot", fs, False)
    d.hAlign = "CENTER"
    return d


def hockey_rink(width_in, paint=colors.HexColor("#BBD3F2"), compact=False):
    """Half rink (200 x 85 standard): end boards at top, center red line at bottom.
    Goal line 11 ft, blue line 75 ft from the end boards. Left/right = the attacking team facing the net."""
    S = width_in * inch / (85 + (6 if compact else 14))
    MX = (3 if compact else 7) * S
    MT, MB = (3 if compact else 4) * S, (2 if compact else 3) * S
    DW, DH = 85 * S + 2 * MX, 100 * S + MT + MB
    LINE, RED, BLUE = colors.HexColor("#4A4A4A"), colors.HexColor("#C62828"), colors.HexColor("#1F5FBF")
    X = lambda x: MX + (x + 42.5) * S
    Y = lambda y: DH - MT - y * S
    flat = lambda pts: sum(([X(a), Y(b)] for a, b in pts), [])
    d = Drawing(DW, DH)
    outline = [(-42.5, 100), (-42.5, 28)] + _arc_pts(-14.5, 28, 28, 180, 270) + [(14.5, 0)] + _arc_pts(14.5, 28, 28, 270, 360) + [(42.5, 100)]
    d.add(Polygon(flat(outline), fillColor=colors.HexColor("#F4F8FC"), strokeColor=LINE, strokeWidth=1.8))
    gx = 14.5 + math.sqrt(28 ** 2 - 17 ** 2)
    d.add(Line(X(-gx), Y(11), X(gx), Y(11), strokeColor=RED, strokeWidth=1))
    d.add(Polygon(flat([(-4, 11), (-4, 15.5)] + _arc_pts(0, 11, 6, 138, 42) + [(4, 15.5), (4, 11)]), fillColor=paint, strokeColor=RED, strokeWidth=0.8))
    d.add(Rect(X(-3), Y(11), 6 * S, 3.3 * S, fillColor=colors.white, strokeColor=RED, strokeWidth=1.1))
    for sx in (-1, 1):
        d.add(PolyLine(flat(_arc_pts(sx * 22, 31, 15, 0, 360, 60)), strokeColor=RED, strokeWidth=1))
        d.add(Circle(X(sx * 22), Y(31), 1 * S, fillColor=RED, strokeColor=None))
        d.add(Circle(X(sx * 22), Y(80), 1 * S, fillColor=RED, strokeColor=None))
    d.add(Rect(X(-42.5), Y(76), 85 * S, 1.6 * S, fillColor=BLUE, strokeColor=None))
    d.add(Rect(X(-42.5), Y(100.6), 85 * S, 1.4 * S, fillColor=RED, strokeColor=None))
    d.add(PolyLine(flat(_arc_pts(0, 100, 15, 180, 360, 40)), strokeColor=BLUE, strokeWidth=1))
    fs = max(5.0, S * (2.4 if compact else 2.15))
    L = lambda *a, **k: d.add(_label(X, Y, *a, **k))
    L(0, 4.2, "behind the net", fs)
    L(0, 17.6, "crease", fs, False)
    L(0, 25, "SLOT", fs)
    L(0, 21.3, "low slot / doorstep", fs * 0.9, False)
    L(0, 45, "high slot", fs, False)
    L(0, 73, "BLUE LINE", fs * 0.95, color=BLUE)
    L(0, 88, "NEUTRAL ZONE", fs)
    L(0, 95.4, "RED LINE \u00b7 center ice", fs * 0.9, color=RED)
    for sx, sd in ((-1, "L"), (1, "R")):
        L(sx * 33, 7.5, sd + " corner", fs)
        L(sx * 22, 34.5, sd + " circle", fs)
        L(sx * 22, 50.5, "top of circle", fs * 0.9, False)
        L(sx * 37.5, 22, "half wall", fs * 0.9, False)
        L(sx * 32, 66, sd + " point", fs)
        L(sx * 13.5, 12.6, "goal line", fs * 0.8, False, False, RED)
    d.hAlign = "CENTER"
    return d


BASKETBALL_SPOTS = [
    ("Corner", "corner, corner pocket, deep corner, short-side three, baseline three"),
    ("Short corner", "short corner, baseline pocket, along the baseline, baseline 10-footer"),
    ("Block", "block, low block, on the box, first lane mark"),
    ("Low post", "low post, down low, deep in the paint, under the basket, at the rim"),
    ("Paint", "paint, lane, key, the painted area, inside"),
    ("High post", "high post, middle of the lane, high in the paint, just below the line"),
    ("Free-throw line", "free-throw line, foul line, charity stripe, the stripe, the nail (dead center)"),
    ("Elbow", "elbow, corner of the free-throw line, top of the lane, elbow jumper"),
    ("Mid-range", "mid-range, 15-footer, inside the arc, a long two, pull-up range"),
    ("Wing", "wing, the 45, free-throw line extended, side of the floor, out on the wing"),
    ("Slot", "slot, the gap, high wing, just off the top, between the top and the wing"),
    ("Top of the key", "top of the key, up top, out front, the point, top of the arc"),
    ("Deep", "deep, from the logo, way downtown, well beyond the arc"),
    ("Time line", "time line, half court, midcourt, division line, center stripe"),
    ("Baseline", "baseline, end line, under the basket, behind the backboard"),
    ("Sideline", "sideline, along the sideline, in front of the ___ bench, near side, far side"),
]
HOCKEY_SPOTS = [
    ("Behind the net", "behind the goal, the office, below the goal line, out from behind"),
    ("Corner", "corner boards, down low, deep in the zone, below the dots"),
    ("Crease", "blue paint, doorstep, top of the crease, in tight"),
    ("Slot", "low slot, high slot, home plate area, the middle, between the circles"),
    ("Circle", "left/right circle, the dot, faceoff dot, the hash marks"),
    ("Half wall", "half boards, along the wall, the wall, off the boards"),
    ("Point", "left/right point, the blue line, top of the zone, from the back end"),
    ("Blue line", "the line, offside line, the zone entry, the defending blue"),
    ("Neutral zone", "center ice area, between the blue lines, the NZ"),
    ("Red line", "center ice, the red, center dot, the center circle"),
]


def _spots_table(spots):
    cs = ParagraphStyle("csh", parent=cell, fontSize=8.2, leading=9.6)
    csb = ParagraphStyle("cshb", parent=cs, fontName="Helvetica-Bold")
    csh = ParagraphStyle("cshh", parent=csb, textColor=colors.white)

    def half(rows):
        data = [[P("Spot", csh), P("Also call it", csh)]] + [[P(a, csb), P(b, cs)] for a, b in rows]
        t = Table(data, colWidths=[0.95 * inch, 2.73 * inch])
        t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, GRIDC), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                               ("TOPPADDING", (0, 0), (-1, -1), 2.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.2),
                               ("BACKGROUND", (0, 0), (-1, 0), NEUTRAL)] + [("BACKGROUND", (0, k), (-1, k), LG) for k in range(2, len(data), 2)]))
        return t
    m = (len(spots) + 1) // 2
    return bare([[half(spots[:m]), half(spots[m:])]], [3.75 * inch, 3.75 * inch])


def court_page(paint, footnote="Left and right are the offense's (facing the basket). That flips every trip, so calling it from "
                                "your seat (\"far corner\", \"in front of the home bench\") is fine if you stay consistent."):
    return [band("COURT MAP \u00b7 CALL THE SPOT", NEUTRAL, "Half court, NFHS lines"), Spacer(1, 3), basketball_court(6.2, paint),
            P(footnote, small), Spacer(1, 3), _spots_table(BASKETBALL_SPOTS),
            P("Three-point line 19'9\" \u00b7 free-throw line 15 ft from the backboard \u00b7 lane 12 ft wide \u00b7 HS court 84 x 50.", small),
            PageBreak()]


def rink_page(paint, footnote="Left and right are the attacking team's (facing the net). Calling it from your seat "
                               "(\"near-side boards\", \"far point\") is fine if you stay consistent."):
    return [band("RINK MAP \u00b7 CALL THE SPOT", NEUTRAL, "Offensive zone + neutral zone"), Spacer(1, 3), hockey_rink(5.4, paint),
            P(footnote, small), Spacer(1, 3), _spots_table(HOCKEY_SPOTS), PageBreak()]


# ---------------------------------------------------------------- verbs
BASKETBALL_OFFENSE = [
    ("Bringing it up", "brings it across, walks it up, pushes it, gets it over the time line, sets up the offense, calls the play"),
    ("Ball movement", "swings it, reverses it, skips it to the far corner, kicks it out, makes the extra pass, works it inside-out"),
    ("Passing", "dishes, feeds, threads the needle, zips it, bounces it in, lobs it over the top, hits the cutter, entry pass"),
    ("Dribble moves", "crosses over, between the legs, behind the back, spins, hesitates, jab step, attacks the gap, gets downhill"),
    ("Screens / off-ball", "sets the pick, comes off the screen, rolls to the rim, pops out, curls, flares, backdoor cut, flashes"),
    ("Post play", "seals {his} defender, posts up, drop step, up-and-under, turnaround, jump hook, face-up, spins baseline"),
    ("Jump shots", "lets it fly, rises up, pulls up, fires, knocks down, buries, drains, splashes, catch-and-shoot, fades away"),
    ("Threes", "from downtown, from the corner, from the top of the key, off the wing, from deep, beyond the arc, triple, trey"),
    ("Finishes", "lays it in, scoops, finger-rolls, kisses it off the glass, puts it back, euro-steps, finishes through contact, and one!"),
    ("Transition", "fast break, leaks out, 2-on-1, 3-on-2, numbers going the other way, coast-to-coast, all alone, trailer"),
    ("Misses", "front rim, back iron, rims out, in and out, short, long, off the side, no good, won't go, airball"),
]
BASKETBALL_DEFENSE = [
    ("On-ball defense", "picks {his} pocket, pokes it away, strips {him}, walls up, cuts {him} off, stays in front, forces {him} baseline"),
    ("Team defense", "jumps the passing lane, denies, switches, traps, doubles, rotates over, helps and recovers, closes out, press, zone"),
    ("Blocks", "swats, rejects, sends it back, gets a piece, gets all ball, pins it on the glass, alters the shot"),
    ("Rebounds", "skies for it, cleans the glass, boxes out, rips it down, offensive board, second chance, loose ball, tie-up"),
    ("Turnovers", "travels, throws it away, steps out, loses the handle, double dribble, over and back, 3 seconds, offensive foul"),
    ("Free throws", "goes to the line, one-and-one, front end, back end, splits the pair, the bonus, the double bonus"),
    ("Scoring calls", "ties it, puts them in front, extends the lead, cuts it to ___, ___-0 run, answers right back, double digits"),
    ("Momentum", "timeout to stop the run, they won't go away, a statement bucket, can't buy a basket, a scoring drought"),
    ("Clock / late", "under a minute to play, holding for the last shot, they'll foul, one-possession game, beats the buzzer"),
    ("Bench / subs", "checks in, gets a breather, picks up {his} 2nd foul and sits, comes off the bench, fresh legs"),
    ("Swap-outs for \"basket\"", "bucket, hoop, deuce, field goal, triple, and-one, putback, layup, jumper, floater, freebie"),
]
HOCKEY_OFFENSE = [
    ("Carrying it", "picks it up, wheels, carries it in, gains the line, gets it deep, breaks out, cuts to the middle, protects the puck"),
    ("Dump and chase", "dumps it in, chips it in, rings it around the boards, wins the race to the puck, works it out of the corner"),
    ("Passing", "feeds, threads it through, saucer pass, backhand feed, drop pass, cross-ice, stretch pass, D-to-D, cycles it low"),
    ("Zone time", "sets up in the zone, cycles down low, works it back to the point, walks the line, keeps it in"),
    ("Shooting", "fires, rips, snaps one off, wrister, slap shot, one-timer, backhander, from the point, from the slot"),
    ("Net-front", "parks at the net, screens, tips it, redirects, jams at it, whacks at the rebound, battling in the crease"),
    ("Goals", "SCORES!, lights the lamp, buries it, five-hole, top shelf, glove side, blocker side, short side, roofs it, tucks it in"),
    ("Misses", "wide, high, off the post, off the crossbar, rings the iron, fans on it, shot blocked, can't get it through"),
    ("Rushes", "2-on-1, 3-on-2, odd-man rush, breakaway, alone in on goal, dangles, toe-drag, forehand-backhand"),
    ("Swap-outs for \"goal\"", "tally, marker, strike, snipe, equalizer, go-ahead goal, insurance goal, empty-netter, hat trick"),
]
HOCKEY_DEFENSE = [
    ("Saves", "turns it away, kicks it out with the pad, glove save, blocker save, stacks the pads, smothers it, covers up, robs {him}"),
    ("Rebounds", "spits out a rebound, rebound in the slot, second chance, scramble in front, loose puck in the crease"),
    ("Defense", "pokes it away, lifts {his} stick, steps up, angles {him} off, ties up {his} stick, blocks the shot"),
    ("Hits", "lays a hit, finishes the check, rubs {him} into the boards, separates {him} from the puck, pins {him} on the wall"),
    ("Clearing", "clears it, chips it out, off the glass and out, ices it, flips it to center, can't clear"),
    ("Faceoffs", "wins the draw, draws it back, ties up the center, kicks it to the point, thrown out of the circle"),
    ("Penalties", "goes to the box, two for tripping, hooking, slashing, interference, holding, roughing, delayed penalty coming"),
    ("Power play / PK", "on the man advantage, 5-on-4, 5-on-3, the kill, killed off, back to full strength, shorthanded break"),
    ("Whistles", "icing, waved off, offside, delayed offside, tag up, hand pass, goalie covers, high stick on the puck"),
    ("Late game", "pulls the goalie, extra attacker, empty net, 6-on-5, holds on, overtime, sudden death, final horn"),
]


def verb_page(title_text, rows, boys=True, sub_text="", call_structure=None):
    """One verbs page. Rows use {his}/{him}/{he} placeholders, filled for boys or girls."""
    pr = dict(his="his", him="him", he="he") if boys else dict(his="her", him="her", he="she")
    out = [band(title_text, NEUTRAL, sub_text), Spacer(1, 5),
           tbl([["Situation", "Verbs / phrases"]] + [[a, b.format(**pr)] for a, b in rows], [1.75 * inch, 5.75 * inch],
               color=NEUTRAL, light=LG, bold_first_col=True, pad=3.6)]
    if call_structure:
        out.append(P("Call structure", h2))
        out += [P(t, body) for t in call_structure]
    out.append(PageBreak())
    return out


# ---------------------------------------------------------------- logs
def half_totals_page(team_a, team_b, ca, la, cb, lb, roster_a, roster_b):
    """Basketball: points by half for every player + score by half + team fouls/timeouts. roster_x = [(num, name), ...]"""
    hw = ParagraphStyle("hw2", parent=cellb, textColor=colors.white)

    def side(name, color, light, roster):
        rows = [[P("#", hw), P(name, hw), P("1st H", hw), P("2nd H", hw), P("Total", hw)]]
        rows += [[P(n, cellb), P(nm, cell), P(NB), P(NB), P(NB)] for n, nm in sorted(roster, key=lambda x: int(x[0]))]
        rows.append([P(""), P("TEAM", cellb), P(NB), P(NB), P(NB)])
        t = Table(rows, colWidths=[0.35 * inch, 1.55 * inch, 0.58 * inch, 0.58 * inch, 0.62 * inch],
                  rowHeights=[0.26 * inch] + [0.3 * inch] * (len(rows) - 1))
        t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, GRIDC), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                               ("BACKGROUND", (0, 0), (-1, 0), color), ("BACKGROUND", (0, -1), (-1, -1), light),
                               ("LINEABOVE", (0, -1), (-1, -1), 1.4, color)]))
        return t
    return [band("FIRST HALF / SECOND HALF TOTALS", NEUTRAL, "Points by half"), Spacer(1, 6),
            bare([[side(team_a, ca, la, roster_a), side(team_b, cb, lb, roster_b)]], [3.75 * inch, 3.75 * inch]),
            P("Score by half", h2),
            tbl([["Team", "1st half", "2nd half", "OT", "Final"], [team_a, NB, NB, NB, NB], [team_b, NB, NB, NB, NB]],
                [2.3 * inch] + [1.3 * inch] * 4, color=NEUTRAL, pad=7, zebra=False, bold_first_col=True),
            P("Team fouls and timeouts", h2),
            tbl([["Team", "1st-half fouls (bonus on 7, double bonus on 10)", "2nd-half fouls", "Timeouts used"],
                 [team_a, NB, NB, NB], [team_b, NB, NB, NB]], [1.3 * inch, 2.4 * inch, 2.1 * inch, 1.7 * inch],
                color=NEUTRAL, pad=7, zebra=False, bold_first_col=True)]


def scoring_log_page(team_a, team_b, rows=10):
    """Hockey: goals log, penalties log, shots and goals by period."""
    w = [0.4 * inch, 0.6 * inch, 0.8 * inch, 1.7 * inch, 2.3 * inch, 0.7 * inch, 1.0 * inch]
    return [band("SCORING AND PENALTY LOG", NEUTRAL, "Fill in during the game"), Spacer(1, 4),
            P("Goals", h2), tbl([["Per", "Time", "Team", "Goal by", "Assists", "Type", "Score"]] + [[NB] * 7 for _ in range(rows)],
                                w, color=NEUTRAL, light=LG, pad=5.2),
            P("Penalties", h2), tbl([["Per", "Time", "Team", "Player", "Infraction", "Min", "Off at"]] + [[NB] * 7 for _ in range(rows)],
                                    w, color=NEUTRAL, light=LG, pad=5.2),
            P("Shots and goals by period", h2),
            tbl([["", "Shots 1st", "2nd", "3rd", "OT", "Total", "Goals 1st", "2nd", "3rd", "OT", "Final"],
                 [team_a] + [NB] * 10, [team_b] + [NB] * 10], [1.0 * inch] + [0.65 * inch] * 10,
                color=NEUTRAL, zebra=False, bold_first_col=True, pad=7)]


# ---------------------------------------------------------------- one-page game sheet (landscape)
def game_sheet(team_a, team_b, ca, la, cb, lb, players_a, players_b, record_a, record_b, map_drawing,
               compare_rows, side_column, side_title="VERBS", notes_a=(), notes_b=(), when="", box_rows=None):
    """Both rosters (one row per player: number block + name/meta + stat line), a narrow side column
    (verbs for play-by-play, or quick notes for color), and on the right: the map, a team comparison table,
    an optional writing box (fouls/shots) and quick notes per team.
      players_x: dicts with num, name, meta, stat, hi
      compare_rows: [(label, team_a_value, team_b_value), ...]
      side_column: [(heading, text), ...]
      box_rows: optional (header_list, n_rows) writing grid, e.g. (["", "1st H", "2nd H", "OT", "F"], 2)"""
    RW, VW, GAP = 3.0 * inch, 1.55 * inch, 0.1 * inch
    col = (LANDSCAPE_W - RW - VW - 3 * GAP) / 2
    n = max(len(players_a), len(players_b))
    rh = min(0.47 * inch, 6.6 * inch / max(n, 1))

    def roster(name, color, light, players, rec):
        head = Table([[P(name.upper(), s8w), P(rec, ParagraphStyle("rh", parent=s7w, alignment=2))]],
                     colWidths=[col * 0.62, col * 0.38], rowHeights=[0.25 * inch])
        head.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), color), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                                  ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4)]))
        rows, st = [], []
        for i, p in enumerate(players):
            ns = ParagraphStyle("gn", fontName="Helvetica-Bold", fontSize=12 if rh > 0.36 * inch else 10.5, leading=13,
                                alignment=TA_CENTER, textColor=colors.white if p.get("hi") else color)
            rows.append([P(p.get("num", ""), ns), [P(f"<b>{p.get('name', '')}</b> <font size=6.2 color='#555555'>{p.get('meta', '')}</font>", s7),
                                                    P(p.get("stat", ""), s6)]])
            st.append(("BACKGROUND", (0, i), (0, i), color if p.get("hi") else light))
        t = Table(rows, colWidths=[0.34 * inch, col - 0.34 * inch], rowHeights=[rh] * len(rows))
        t.setStyle(tstyle(st, pad=0.8))
        return [head, t]

    vr = [[P(side_title, s7w)]] + [[P(f"<b>{a}</b><br/>{b}", s6)] for a, b in side_column]
    vt = Table(vr, colWidths=[VW])
    vt.setStyle(tstyle([("BACKGROUND", (0, 0), (-1, 0), NEUTRAL)] + [("BACKGROUND", (0, k), (-1, k), LG) for k in range(2, len(vr), 2)], pad=2.2))
    cr = [[P("", s7w), P(team_a, s7w), P(team_b, s7w)]] + [[P(a, s6b), P(b, s6), P(c, s6)] for a, b, c in compare_rows]
    cw = (RW - 0.75 * inch) / 2
    ct = Table(cr, colWidths=[0.75 * inch, cw, cw])
    ct.setStyle(tstyle([("BACKGROUND", (0, 0), (0, 0), NEUTRAL), ("BACKGROUND", (1, 0), (1, 0), ca), ("BACKGROUND", (2, 0), (2, 0), cb)]
                       + [("BACKGROUND", (0, k), (-1, k), LG) for k in range(2, len(cr), 2)], pad=1.3))
    right = [map_drawing, Spacer(1, 3), ct, Spacer(1, 4)]
    if box_rows:
        hdr, _ = box_rows
        bx = [[P(h, ParagraphStyle("bh", parent=s6b, textColor=colors.white)) for h in hdr], [P(team_a, s6b)] + [P("")] * (len(hdr) - 1),
              [P(team_b, s6b)] + [P("")] * (len(hdr) - 1)]
        w0 = 0.75 * inch
        bt = Table(bx, colWidths=[w0] + [(RW - w0) / (len(hdr) - 1)] * (len(hdr) - 1), rowHeights=[0.17 * inch, 0.25 * inch, 0.25 * inch])
        bt.setStyle(tstyle([("BACKGROUND", (0, 0), (-1, 0), NEUTRAL)], pad=1))
        right += [bt, Spacer(1, 4)]
    if notes_a or notes_b:
        nt = Table([[P(team_a, s7w), P(team_b, s7w)],
                    [P("<br/>".join("\u2022 " + x for x in notes_a), s6), P("<br/>".join("\u2022 " + x for x in notes_b), s6)]],
                   colWidths=[RW / 2] * 2)
        nt.setStyle(tstyle([("BACKGROUND", (0, 0), (0, 0), ca), ("BACKGROUND", (1, 0), (1, 0), cb), ("VALIGN", (0, 1), (-1, 1), "TOP")], pad=2))
        right.append(nt)
    bodyt = bare([[roster(team_a, ca, la, players_a, record_a), "", roster(team_b, cb, lb, players_b, record_b), "", vt, "", right]],
                 [col, GAP, col, GAP, VW, GAP, RW])
    return [band("GAME SHEET", NEUTRAL, f"{team_b} at {team_a}" + (f" \u00b7 {when}" if when else ""), width=LANDSCAPE_W),
            Spacer(1, 4), bodyt]
