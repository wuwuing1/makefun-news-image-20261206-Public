# Sum up 6 December's world news in one image

make.fun bounty entry: https://make.fun/bounty/news-image-20261206

A program that renders the world news of Sunday 6 December 2026 as a
single newspaper-style infographic (1024 x 1024 PNG).

## What it is

`main.py` reads the six verified news stories from `news.json` and draws
a clean front-page-style graphic: masthead, date line, one row per story
with a category tag, headline and one-line summary, and a sources footer.

The six stories (as reported 2026-12-06 by Reuters, BBC, CNN, Arab News
and City News Service):

1. CONFLICT — Militants storm Barrick's Reko Diq mine in Pakistan
2. SECURITY — Five tankers hit mines in the Strait of Hormuz
3. CONFLICT — Israel says it killed Hamas armed-wing chief in Gaza
4. SECURITY — MI6 chief warns of more Russian AI disinformation
5. POLITICS — Trump urges end to Nvidia CEO probes
6. SCIENCE — Gaia maps nearly 2 billion stars

## How to run

```sh
python3 main.py
```

Requires Python 3.13 (also runs on 3.12) and Pillow (`pip install pillow`).
Writes the image to `/output/entry.png` when `/output` exists, otherwise
to `./output/entry.png`.

## Deterministic and offline

- All news data is baked into `news.json`; the program makes no network
  requests and reads no clock or random values.
- Fonts are embedded base64 in `fonts_b64.py` (Liberation Sans, SIL Open
  Font License), so the repository stays plain UTF-8 text and rendering
  does not depend on the fonts installed on the machine; `main.py` falls
  back to `fonts/` on disk, then system DejaVu, if the embedded copy is
  ever missing.
- Two runs produce byte-identical PNG output (verified: same sha256).

Output: PNG, 1024 x 1024, ~113 KiB (limit: 1 MiB, 1024 x 1024).

## License

MIT — see `LICENSE`.
