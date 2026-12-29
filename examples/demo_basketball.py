#!/usr/bin/env python3
"""Demo: a short basketball guide built with the toolkit. Teams, players and stats are made up.
Run:  python3 examples/demo_basketball.py   ->  examples/output/Demo basketball guide.pdf"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "toolkit"))
from pxp import *

A, B = "Riverside", "Lakeview"                     # A = home
CA, LA = colors.HexColor("#1F4FA8"), colors.HexColor("#E2E9F7")
CB, LB = colors.HexColor("#B3121B"), colors.HexColor("#F7E0E1")

# (num, name, class, pos, ppg, rpg, apg, starter)
a_roster = [("3", "Sample Player A1", "Sr", "G", 14.2, 3.1, 4.0, True), ("10", "Sample Player A2", "Jr", "F", 9.8, 7.4, 1.2, True),
            ("12", "Sample Player A3", "So", "G", 8.1, 2.0, 2.2, True), ("22", "Sample Player A4", "Sr", "F", 6.5, 6.0, 0.8, True),
            ("33", "Sample Player A5", "Jr", "C", 5.0, 5.5, 0.4, True), ("5", "Sample Player A6", "So", "G", 2.1, 0.9, 0.7, False)]
b_roster = [("1", "Sample Player B1", "Sr", "G", 16.0, 4.0, 3.1, True), ("4", "Sample Player B2", "Sr", "F", 11.3, 8.2, 1.0, True),
            ("11", "Sample Player B3", "Jr", "G", 7.7, 2.5, 3.4, True), ("21", "Sample Player B4", "So", "F", 4.9, 4.1, 0.6, True),
            ("30", "Sample Player B5", "Jr", "C", 4.0, 6.3, 0.2, True), ("15", "Sample Player B6", "Fr", "F", 1.5, 1.0, 0.1, False)]


def cards(roster):
    return [dict(num=n, name=nm, meta=f"{yr} \u00b7 {pos}", stat=f"{p} ppg \u00b7 {r} rpg \u00b7 {a} apg", note="", hi=s)
            for n, nm, yr, pos, p, r, a, s in roster]


story = [Spacer(1, 6), P("WIAA Boys Basketball \u00b7 Demo", sub), P(f"{B} <font color='#888888'>at</font> {A}", title), Spacer(1, 10),
         band(f"{A.upper()}", CA, "Colors: blue, white"), tbl([["Record", "6-2"], ["Coach", "______"]], [1.9 * inch, 5.6 * inch], header=False, light=LA),
         Spacer(1, 8), band(f"{B.upper()}", CB, "Colors: red, white"), tbl([["Record", "4-4"], ["Coach", "______"]], [1.9 * inch, 5.6 * inch], header=False, light=LB),
         NextPageTemplate("L"), PageBreak()]
story += spotting_board(f"{A.upper()} \u00b7 SPOTTING BOARD", "6-2 \u00b7 HOME", CA, LA, cards(a_roster),
                        [("RESULTS", ["W 60-50 Sample Opp", "L 44-48 Sample Opp"]), ("KEYS", ["Rebound", "Defend the arc"])])
story += [PageBreak()]
story += spotting_board(f"{B.upper()} \u00b7 SPOTTING BOARD", "4-4 \u00b7 AWAY", CB, LB, cards(b_roster),
                        [("RESULTS", ["W 55-41 Sample Opp"]), ("KEYS", ["Push the pace"])])
story += [NextPageTemplate("p"), PageBreak()]
story += verb_page("BASKETBALL VERBS \u00b7 OFFENSE", BASKETBALL_OFFENSE, boys=True, sub_text="1 of 2")
story += verb_page("BASKETBALL VERBS \u00b7 DEFENSE & FLOW", BASKETBALL_DEFENSE, boys=True, sub_text="2 of 2")
story += court_page(LA)
story += half_totals_page(A, B, CA, LA, CB, LB, [(r[0], r[1]) for r in a_roster], [(r[0], r[1]) for r in b_roster])
story += [NextPageTemplate("L"), PageBreak()]
story += game_sheet(A, B, CA, LA, CB, LB, cards(a_roster), cards(b_roster), "6-2", "4-4", basketball_court(3.0, LA, compact=True),
                    [("Record", "6-2", "4-4"), ("PPG / Opp", "55.0 / 47.1", "51.2 / 50.0"), ("FG / 3P / FT", "44 / 33 / 68", "41 / 30 / 61")],
                    [(a, b.split(",")[0] + "," + b.split(",")[1]) for a, b in BASKETBALL_OFFENSE[:8]], side_title="VERBS",
                    notes_a=["Demo note 1", "Demo note 2"], notes_b=["Demo note 1"], when="Demo night",
                    box_rows=(["", "1st H", "2nd H", "OT", "Final"], 2))
os.makedirs(os.path.join(HERE, "output"), exist_ok=True)
print(build_pdf(os.path.join(HERE, "output", "Demo basketball guide.pdf"), A, B, story))
