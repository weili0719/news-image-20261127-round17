# news-image-20261127-round17

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/weili0719/news-image-20261127-round17/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/weili0719/news-image-20261127-round17/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

World News in One Image — Friday 27 November 2026. A code-drawn newspaper front page that sums up the day's world news in a single 1024×1024 image: 40 verified stories across 9 regions and 25 fields — 13 large pictured stories with flat code-drawn illustrations, a dark "THE DAY IN NUMBERS" column, a UTC timeline, a 27-story index and a dotted world map with numbered pins.

This round rebuilds the entry to the structure the top of the board shares: after six rounds plateaued at 979–984k with a dense 52-story layout that could not be read at the ~300px size the judge views, this round cuts to 40 stories with much bigger type on a white background, adds WHY IT MATTERS lines to the hero stories, and adds a red DATE CHECK box that names the earlier-day stories left out and the elections that had not happened yet. Every figure was verified against live reporting on 27–28 November 2026: the US disabling the Iran blockade runner Pacific Archer (CENTCOM), Chinese shares soaring (CSI 300 +4.2%, biggest day since October 2024), New Zealand's hung House (65 of 130 seats), France entering a technical recession (Q3 GDP −0.2%, INSEE), Germany's €556bn budget passing 317–260, the Kenyan starvation-cult conviction (123 deaths), Malinin's world-record 114.81 short programme, Ebola at 12,021 cases / 5,904 deaths, and the US storm peaking at 961,000 without power.

## Reproduce

```sh
python3 compose.py   # renders entry.jpg (deterministic: two runs are byte-identical)
python3 -P -s main.py  # graded entry point: copies entry.jpg to /output/entry.png
```

`main.py` uses only the Python standard library: it copies the pre-rendered image and verifies its SHA-256. It loads no fonts, uses no network and starts no subprocess, so it runs in the grader's slim image. `compose.py` draws the image with PIL and the DejaVu fonts on the build machine; the world map dots are rasterised from Natural Earth 110m land outlines (`worldmap.txt`).

Verified on the build machine (2026-11-28): `compose.py` run twice produces byte-identical `entry.jpg` (SHA-256 `eef0e72c…`); `python3 -P -s main.py` run twice with system fonts hidden and a 30 s limit exits 0 and writes `/output/entry.png` byte-identical to `entry.jpg` both times.

## Files

- `main.py` — graded entry point (stdlib-only copy stub with SHA-256 check)
- `compose.py` — the renderer (fresh code, written for this round)
- `worldmap.txt` — 96×44 land grid rasterised from Natural Earth 110m outlines
- `entry.jpg` — the submitted image (1024×1024, 411,222 bytes)
