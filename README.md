# PxP Broadcast Guide

A Claude skill, plus a small Python toolkit, for building printable broadcaster's guides for high school games. The PDFs are made for the booth: one section per page, team colors, spotting boards, a labeled court or rink map, verbs, a fill-in sheet and a one-page game sheet.

Built for Wisconsin (WIAA) basketball and hockey broadcasts, with notes for football and volleyball.

## What's here

```
SKILL.md               The skill: what to build, page by page, plus data and research rules
toolkit/pxp.py         Reusable reportlab building blocks (team-neutral)
examples/              Two demo builds with made-up teams and players
  demo_basketball.py
  demo_hockey.py
requirements.txt
```

## Using it as a Claude skill

Zip the folder (with `SKILL.md` at the top level) and add it to Claude as a custom skill. Then ask for a guide in plain words, for example:

- "Build a broadcast guide for Mayville vs. Poynette girls basketball."
- "I need a hockey one for Waupun vs. West Bend."
- "I'm doing color tonight, make it color-friendly."

Paste stat sheets and rosters when you have them. The skill researches the rest, flags anything it can't confirm on a "Verify before air" page, and never fills in pronunciations.

## Using the toolkit directly

```bash
pip install -r requirements.txt
python3 examples/demo_basketball.py
python3 examples/demo_hockey.py
```

Each demo writes a PDF to `examples/output/`. In your own build script:

```python
import sys; sys.path.insert(0, "toolkit")
from pxp import *

story = []
story += spotting_board("HOME \u00b7 SPOTTING BOARD", "6-2 \u00b7 HOME", color, light, players, sections)
story += court_page(light)                 # or rink_page(light)
story += verb_page("BASKETBALL VERBS", BASKETBALL_OFFENSE, boys=False)
story += half_totals_page(...)             # or scoring_log_page(...) for hockey
story += game_sheet(...)                   # one-page landscape sheet
build_pdf("guide.pdf", "Home", "Away", story)
```

Use `NextPageTemplate("L")` before a `PageBreak()` to switch to landscape (spotting boards, game sheet) and `NextPageTemplate("p")` to switch back.

## A note on sharing

The toolkit and demos contain no real players. Game builds you make with real rosters and stats of high school athletes are best kept out of a public repository.

## License

Add one before publishing (for example MIT).
