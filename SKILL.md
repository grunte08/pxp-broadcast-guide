---
name: "pxp-broadcast-guide"
description: "Build a printable play-by-play or color broadcaster's guide PDF for a high school game (basketball, hockey, football, volleyball) from pasted stats, rosters and web research."
---

# PxP Broadcaster's Guide

The user is a high school play-by-play (and sometimes color) broadcaster in Wisconsin (WIAA). Given a matchup (e.g. "Lomira/Bonduel", "laconia boys hoops vs cwc", "Waupun boys vs West Bend hockey") and sometimes pasted stats, rosters or screenshots, produce a printable PDF guide they keep on the desk during the broadcast. Games are often the same day, so work fast and deliver a first version quickly, then update as they send more.

The `toolkit/pxp.py` module in this skill's folder has tested building blocks (styles, tables, spotting boards, court and rink maps, verbs, logs, one-page game sheet, PDF builder with portrait + landscape templates). Import it rather than redrawing these by hand; `examples/` shows a basketball and a hockey build.

## Output format (non-negotiable)
- A PDF (letter size, 0.5" margins), built with reportlab. Not a doc, not an artifact.
- **One section per page. Nothing splits across pages.** Use PageBreak before each section, then check page count and render previews (pdftoppm) to confirm nothing spilled. If a page overflows, trim (shorter storylines, tighter table padding, drop duplicated items) rather than letting it spill. Also check that header bands don't wrap.
- Readable type: body ~10 pt, tables ~9.3 pt. Footer on every page: "<Team A> vs. <Team B> · page N".
- Team accent colors on each team's pages, header bands and tables. Use the team's real colors when the user gives them. Otherwise pick neutral distinct accents and leave a "Colors: ____" blank. Shared pages use a neutral slate, so a black team color still stands out.
- Deliver with SendUserFile (display: render). Short reply: what's in it, key storylines, what's missing/needs verifying, sources.

## Packet structure (current default)
1. **Cover:** sport/level, date · time · site; a color band per team with a small table (record, conference, coach, players to know, last result, up next); a box of blanks (Play-by-play, Color, Producer, Stream/station, Officials, Game type); an "Inside" contents table with page numbers.
2. **Spotting boards (landscape), one per team.** Card per player: number block (filled for projected starters / top scorers / starting goalie), name, class · position · height, a blank "Say: ____" pronunciation line, a stat line and a short note. Right panel: RESULTS, BY THE NUMBERS, STORYLINES, KEYS. 3 cards across for basketball (12 per page); 4 across for hockey (~24).
3. **Matchup overview:** tale-of-the-tape table, common opponents (each team's own score first, e.g. "L 3-5"), numbered storylines, "Keys to the game" two-column table.
4. **Team stats pages:** results table with notes, team averages, full player table with class.
5. **Rosters** with a **blank Pronunciation column. Never fill in pronunciations.** (Can be skipped when the spotting boards already carry every player.)
6. **Verbs: two pages** for the sport (offense; defense/game flow), plus call structure. Use the right pronouns for boys/girls.
7. **Map page:** basketball half court or hockey half rink with every spot labeled, plus a table giving 4-5 ways to say each spot.
8. **Calling cheat sheet** (rules, stat credits, common whistles).
9. **Verify before air + Sources.**
10. **Fill-in sheet:** basketball = first-half/second-half points per player, score by half, team fouls (bonus on 7, double bonus on 10) and timeouts. Hockey = goals log, penalty log, shots and goals by period. Only build full basketball scorecards if the user asks for them.
11. **One-page game sheet (landscape, last page):** both rosters as compact rows (number block + name/meta + stat line, no Say boxes), a narrow verbs column, and on the right the mini court/rink, the spot names, a team comparison table, a writing box (team fouls or shots by period) and quick notes per team.

## Color-commentator version
When the user is doing color, replace the verbs pages and call structure with: **talking points** (an angle + the numbers behind it, per team), **player angles** (stat-based notes on key players plus blanks for warmup notes: lines, starting goalies, captains, scratches) and **period-by-period themes** (pregame open, each period, intermissions, postgame wrap with three stars/turning point blanks, running notes). The game sheet's verbs column becomes "COLOR NOTES". Derive splits in code: wins vs. losses, home vs. road, goals or points by period, per-game rates, pace.

## Sport specifics
**Basketball:** team averages (ppg, FG/3PT/FT %, rpg, apg, steals, turnovers), player table (#, yr, GP, PTS, PPG, RPG, APG, SPG, TO, FG, 3P, FT), results. WIAA: two 18-minute halves, 4-min OT, bonus on 7th team foul per half, double bonus on 10th, foul out on 5th. A 35-second shot clock is allowed in 2026-27 only if both schools (or the conference) agreed: check at the table.

**Hockey:** skaters (GP, G, A, PTS, PPG, PPA, SHG, GWG, PIM), goalies (MIN, W-L, shots, GA, saves, GAA, SV%, SO), team PP/PK, shots for/against, goals by period. Per-player shots on wisconsinprephockey.net usually equal goals (not tracked): say so. GAA there uses 51-minute games (three 17-minute periods); confirm period length and OT format at the table. Goalie GA often runs one short of team GA (empty-net goal): flag, don't guess. Classes come from grad year. Co-ops: list member schools from the roster's school column. Cheat sheet: assists are credited by the official scorer to teammates who set up the goal (usually the last two teammates to touch it, not if the opponent had control in between); a delayed penalty ends when the offending team gains possession and control.

**Football:** season snapshot table (total offense, plays/yards per play, run-pass split, rushing, passing, TDs by type, conversions/kicking, takeaways, defense totals, return game); derived points total (TD×6 + PAT + 2-pt×2 + FG×3; note safeties unknown) and per-game numbers; Offense (projected starters with season line + "say on air"), Defense (TOT/solo/TFL/sacks/takeaways) and Special Teams pages; all-purpose totals for stars; projected OL/DL; size comparisons from rosters; results table; fill-in depth grid when rosters are missing. Verbs: run/pass/catch/defense/kicks/turnovers/penalties/scores + call structure (down & distance, play, result, next down).

**Volleyball:** tale of the tape (hitting %, kills/aces/blocks/digs per set, serve %), projected lineup with roles, stat leaders, storylines, a blank court rotation box (zones IV-III-II / V-VI-I) per team, verbs sheet and calling cheat sheet (stat credits, rally scoring, whistles).

## Data handling
- Use pasted stats exactly; compute derived numbers in code and assert the arithmetic (player points = 2·FGM + 3PM + FTM; columns sum to the team row; game scores sum to points for; goals and assists sum to team totals; saves = shots − GA).
- **Label season clearly.** Early in a season, pasted stats are often last season's. Show this season's class next to each name.
- Projected starters are labeled "projected" (top scorers when there's no box score).
- Jersey numbers or positions can differ between a stat sheet, a game sheet and a roster page: prefer the user's source and the current season's roster, and note conflicts. Old season roster pages look current: check the season label.
- Never invent names, first names, coaches, colors or scores. Unknown = a blank ("______").
- **Family names:** when players share a surname (or match a coach/other-sport athlete), flag "confirm before saying so"; never state they're related.
- Watch for source errors: MaxPreps rosters with last year's classes; MaxPreps recaps mixing boys and girls games; wiathlete schedules listing a game twice or wrong opponents; stat sheets missing a few points vs. game scores. Use the verified number and put the conflict on the "Verify before air" checklist.
- Format scores consistently: each team's own score first in tables ("L 3-5"); winner first is fine in prose.

## Research
- Search for: date/time/site, records, conference standings, results, coaches, rosters, stats, last season, playoff history, common opponents, upcoming schedule.
- **wisbca.org** (WBCA, basketball): team schedule, roster (classes, positions, heights, coaches) and stats. Pages render with JavaScript and sit behind Cloudflare, so page fetches come back empty: read them in a browser. Boys and girls teams have different team IDs; open the girls team from the Teams list.
- **wisconsinprephockey.net** (hockey): schedule, roster, player stats, team stats (PP/PK, goals by period), standings and coaches. It blocks page fetches: use a browser.
- Also: MaxPreps, wiathlete.com, Bound (gobound.com), Daily Dodge, WIAA brackets/score lists, local outlets.
- Look for connections to the user's recent broadcasts (common opponents, rematches, same-night doubleheaders) and use them as storylines.
- Put a Sources list in the PDF and in the reply.
- When nothing is posted, still deliver: build with what exists, leave clear blanks, ask for stat sheets/rosters and update.

## Updates
When the user sends more (stats, rosters, screenshots, corrections, colors, audits), check each claim against the source before changing anything, edit the existing build script, rebuild the same file name, recheck page fit, resend, and say briefly what changed and what was checked but left alone.
