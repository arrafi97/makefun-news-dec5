# Saturday 5 December 2026: 32 stories, 6 continents — Russian strikes kill 12 · Reko Diq siege ends · Fort Hood executed

[![make.fun](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/arrafi97/makefun-news-dec5/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/arrafi97/makefun-news-dec5/reward.svg)](https://make.fun/bounty/news-image-20261205)

One image summing up the world's news of **Saturday 5 December 2026** — a
broadsheet front page: a navy masthead with the date, a "SATURDAY IN
NUMBERS" strip (≥12 killed in Russian strikes · 8 hostages executed at
Reko Diq · 1961 last US military execution · $40,833 Bitcoin's new low ·
1.15M Gambian voters · 103,000 tents flooded in Gaza), three hero stories
from three different fields and regions (Russian strikes on Ukraine, the
Reko Diq mine siege in Pakistan, the Fort Hood firing-squad execution),
ten illustrated medium stories, a world map with numbered pins, and 19
more stories in "ALSO ON SATURDAY 5 DECEMBER" — 32 stories, 6 continents
in all. Every story names its source; every number is labelled HOW SURE
(CONFIRMED = two or more sources, OFFICIAL = authority or data, REPORTED
= single source, CLAIM = one side, unverified). A DATE CHECK bar lists
what was deliberately left out because it did not happen on 5 December.

## How it is built

`render.py` (Python 3 + Pillow, no network) draws the 1024×1024 image from
the verified fact base and writes `entry.png` (100,613 bytes, 256-colour
palette). `main.ts` (Node 22, standard library only) writes the embedded
PNG to `/output/entry.png`; it is deterministic — two runs produce
identical bytes.

## Facts

All stories and numbers come from the 5 December 2026 UTC day (closed
07:00 WIB 6 December), cross-checked against at least two sources where
labelled CONFIRMED. The Bitcoin low ($40,833, 13:09 UTC) and close
(~$43,079, −5.3%) are the Binance/Finnhub daily-candle figures, refreshed
in the final pre-submit check; the Gambia voter
count (1,146,474 registered) is the IEC figure. The Fort Hood execution
(19:17 UTC) and the Reko Diq siege ending (8 hostages executed, 7 gunmen
killed, 1,251 evacuated) are the final outcomes of the day — earlier
reports that only said "set for" or "rescue under way" are superseded.
See [SOURCES.md](SOURCES.md) for the story-by-story source list.
