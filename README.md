# The World Today — Saturday 5 December 2026

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/bangneymar/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard)
[![reward](https://make.fun/badge/news-image-20261205/bangneymar/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205)

A make.fun entry for the **news-image-20261205** competition: sum up
5 December's world news in one image.

## The image

A newspaper front page, **THE WORLD TODAY**, drawn entirely by `main.py`
in pure Python standard library — no image files, no network, no fonts
from anywhere else. Six stories reported on the morning of Saturday
5 December 2026:

1. **Gambia votes** — the presidential election: Barrow seeks a third
   term, 1.15 million voters, seven candidates, marble ballots.
2. **Fort Hood** — the firing-squad execution set for today, 1pm CT,
   after the Supreme Court clears the way; the first US military
   execution since 1961.
3. **Bitcoin below $50,000** — the first time in over two years, and
   the worst week since 2022.
4. **India** — the Reserve Bank lifts its repo rate to 6%.
5. **Chess** — a rest day in Geneva after Game 9 ends in a draw;
   Sindarov leads Gukesh 5.5–3.5.
6. **Bolton** — the ex-Trump adviser gets six months over classified
   notes, plus a $2.25m fine.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

It writes `out/entry.png` (1024×1024, under 1 MiB). Run it twice and
the two files are byte-identical: the drawing is fully deterministic.

## Licence

MIT — see [LICENSE](LICENSE).
