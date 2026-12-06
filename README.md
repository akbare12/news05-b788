# News Image — Saturday 5 December 2026

[![bounty](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/akbare12/news05-b788/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/akbare12/news05-b788/reward.svg)](https://make.fun/bounty/news-image-20261205)

One image summarising the world news of Saturday 5 December 2026:
29 numbered stories, 13 pictured panels, a pinned world map whose pins
match the story numbers, and a DATE CHECK box separating 4 December
finals from 5 December leads. Every story carries a status label —
CONFIRMED, REPORTED, or CLAIM.

`gen.py` renders `entry.png` at build time (PIL); `main.py` is
stdlib-only and copies the rendered image into `MAKEFUN_OUTPUT_DIR`
(falling back to `./out`). The layout is an asymmetric hero block over
a 5x2 card grid, with a dark ALSO panel beside the map.
