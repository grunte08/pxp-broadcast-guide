#!/usr/bin/env python3
"""Demo: a short hockey guide built with the toolkit. Teams, players and stats are made up.
Run:  python3 examples/demo_hockey.py   ->  examples/output/Demo hockey guide.pdf"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "toolkit"))
from pxp import *

A, B = "Northfield", "Southport"                   # A = home
CA, LA = colors.HexColor("#A67C00"), colors.HexColor("#F8EDC8")   # gold
CB, LB = colors.HexColor("#111111"), colors.HexColor("#E4E4E4")   # black

# (num, name, class, pos, G, A, PIM, highlight)
a_sk = [("9", "Sample Skater A1", "Jr", "F", 10, 7, 6, True), ("17", "Sample Skater A2", "Sr", "F", 6, 9, 2, True),
        ("4", "Sample Skater A3", "Sr", "D", 2, 6, 10, True), ("12", "Sample Skater A4", "So", "F", 3, 2, 4, False),
        ("1", "Sample Goalie A", "Sr", "G", 0, 0, 0, True)]
b_sk = [("7", "Sample Skater B1", "So", "F", 5, 5, 8, True), ("22", "Sample Skater B2", "Jr", "F", 3, 6, 2, True),
        ("3", "Sample Skater B3", "Fr", "D", 1, 4, 4, True), ("30", "Sample Goalie B", "Jr", "G", 0, 0, 0, False)]


def cards(sk):
    out = []
    for n, nm, yr, pos, g, a, pim, hi in sk:
        stat = "Goalie" if pos == "G" else f"{g} G \u00b7 {a} A \u00b7 {g + a} PTS \u00b7 {pim} PIM"
        out.append(dict(num=n, name=nm, meta=f"{yr} \u00b7 {pos}", stat=stat, note="", hi=hi, tag="GOALIE" if pos == "G" else "TOP<br/>SCORER"))
    return out


story = [Spacer(1, 6), P("WIAA Boys Hockey \u00b7 Demo", sub), P(f"{B} <font color='#888888'>at</font> {A}", title),
         NextPageTemplate("L"), PageBreak()]
story += spotting_board(f"{A.upper()} \u00b7 SPOTTING BOARD", "5-3-0 \u00b7 HOME", CA, LA, cards(a_sk),
                        [("BY THE NUMBERS", ["PP 25%", "PK 80%"])], ncol=4, card_h=1.16 * inch)
story += [PageBreak()]
story += spotting_board(f"{B.upper()} \u00b7 SPOTTING BOARD", "3-6-0 \u00b7 AWAY", CB, LB, cards(b_sk),
                        [("BY THE NUMBERS", ["PP 18%", "PK 76%"])], ncol=4, card_h=1.16 * inch)
story += [NextPageTemplate("p"), PageBreak()]
story += verb_page("HOCKEY VERBS \u00b7 OFFENSE", HOCKEY_OFFENSE, boys=True, sub_text="1 of 2")
story += verb_page("HOCKEY VERBS \u00b7 DEFENSE, GOALIES, WHISTLES", HOCKEY_DEFENSE, boys=True, sub_text="2 of 2")
story += rink_page(LA)
story += scoring_log_page(A, B)
story += [NextPageTemplate("L"), PageBreak()]
color_notes = [("Top line", "Demo: A1 + A2 have half the goals"), ("Shots", "Demo: outshooting teams 35-25"),
               ("PP", "Demo: 25% on the power play"), ("Goalie", "Demo: .900 save percentage")]
story += game_sheet(A, B, CA, LA, CB, LB, cards(a_sk), cards(b_sk), "5-3-0", "3-6-0", hockey_rink(3.0, LA, compact=True),
                    [("Record", "5-3-0", "3-6-0"), ("GF / GA", "4.1 / 2.9", "2.5 / 4.0"), ("PP / PK", "25 / 80", "18 / 76")],
                    color_notes, side_title="COLOR NOTES", notes_a=["Demo note"], notes_b=["Demo note"], when="Demo night",
                    box_rows=(["", "S1", "S2", "S3", "G1", "G2", "G3", "F"], 2))
os.makedirs(os.path.join(HERE, "output"), exist_ok=True)
print(build_pdf(os.path.join(HERE, "output", "Demo hockey guide.pdf"), A, B, story))
