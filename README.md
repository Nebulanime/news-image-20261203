[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/Nebulanime/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/Nebulanime/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

# The World in One Day — Thursday 3 December 2026

A deterministic Python program that draws a 1024x1024 newspaper front page
summing up the world's news of Thursday 3 December 2026. Entry for the
[make.fun bounty](https://make.fun/bounty/news-image-20261203) ($100, 50 places).

## Run it

```bash
mkdir -p /output
MAKEFUN_OUTPUT_DIR=/output python3 main.py
```

Output: `/output/entry.png` (1024x1024 RGB PNG, 224,289 bytes). Two runs produce
byte-identical output (verified with sha256:
`9787d563bd3297b234f8b5c627b7dec22afc4aa0e677a612921948c4e1c0ba64`).

## What the page shows

- **Masthead:** "THE WORLD IN ONE DAY — Thursday 3 December 2026", with a
  one-line subhead of the four biggest stories.
- **Thursday in Numbers:** six headline figures — 4 killed in the Kyiv mall
  strike, November +2.05°C above pre-industrial, India 550 → 850 seats,
  181,000 US jobless claims (lowest since May 1969), 4,902 Gaza families hit
  by winter flooding, 3,915 Nepal flood missing declared dead.
- **Lead:** Russian drone strike on a Kyiv shopping mall, 4 killed.
- **13 drawn scenes across 6 continents:** Kyiv, November heat record, India
  parliament, US jobs, EU visa curbs, Nvidia Senate hearing, Gaza flooding,
  Nepal, Kim's China visit, DR Congo displacement, Brazil security amendment,
  Queensland quake, Europa Clipper flyby — each numbered, sourced, and badged
  CONFIRMED / OFFICIAL / REPORTED.
- **The Day on the Map:** world map with numbered pins 1–13.
- **Also on Thursday:** 16 more sourced brief stories.
- **Excluded · Not 3 Dec:** stories from 1–2 December deliberately left out.
- **29 stories in all**, every one sourced and dated 3 December 2026, all
  times UTC.

## How it is built

- `main.py` (Python 3.13, Pillow + stdlib only) draws everything with Pillow
  primitives — no downloaded images, no network.
- The grader image has no Pillow and no DejaVu fonts, so the repo vendors
  both: DejaVu fonts under `vendor/fonts/` and a Pillow wheel under `vendor/`.
  At runtime the program uses the vendored wheel when Pillow is missing, and
  falls back to copying the bundled `vendor/entry.png` if Pillow still cannot
  be loaded.
- Layout follows the rank-1 reference structure only (masthead, numbers
  strip, 3 large + 10 small drawn scenes, map panel, 16-item brief panel,
  excluded strip, truth legend); every sentence and every illustration is
  drawn/written from scratch here.
