[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/dqh980720-byte/makefun-news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/dqh980720-byte/makefun-news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

# THE WORLD — Sunday 6 December 2026

One broadsheet page that sums up the world news of Sunday 6 December
2026, drawn by a program for make.fun's `news-image-20261206` bounty
("Sum up 6 December's world news in one image").

![THE WORLD front page](frontpage.png)

## What is on the page

1. **Strait of Hormuz / Iran war** — a US F-16 went down over the
   Strait of Hormuz on Friday and its pilot was rescued by a Saronic
   Corsair drone boat; the cause is still unclear, with the Pentagon
   weighing an Iranian missile or friendly fire.
2. **China** — a truck fire in the Jikeng tunnel on the
   Shenyang-Haikou expressway in Fujian killed 26 people, most of
   them passengers on a bus trapped behind the truck; 22 died at the
   scene and 4 more in hospital.
3. **United States** — former Army major Nidal Hasan was executed by
   firing squad at Fort Hood, the first US military firing squad
   since 1945 and the first military execution since 1961; he was
   pronounced dead at 1:17 p.m.
4. **Pakistan** — gunmen stormed Barrick's Reko Diq copper-gold mine
   in Balochistan, killing eight hostages — one Australian, two South
   Africans and five Pakistanis; more than 1,000 staff were rescued
   and all seven attackers were killed.
5. **Ukraine / Russia** — MI6 chief Blaise Metreweli said more than
   600,000 Russian troops have been killed in Ukraine, part of over
   1.6 million casualties, with 50,000 dead or wounded every month.
6. **Brazil** — President Lula, 81, had a cancerous basal cell lesion
   removed from his right arm, with no complications; he resumes
   duties on Monday.

The "Also today" box carries three more briefs: Gambians voting for
president with Barrow seeking a third term, the Saudi-led coalition
downing a Houthi missile aimed at Riyadh, and the Kremlin asking
Europe to clarify its stance before Ukraine talks can widen. The
image footer lists the sources.

## How to run it

```sh
python3 main.py            # writes /output/entry.png
python3 main.py out.png    # ...or to any path you give it
```

* The output is a 1024x1024 PNG, well under the 1 MiB limit.
* Run it twice and the bytes come out identical: no clock, no
  randomness, no network, and the drawing order never changes.
* Only the standard library is used at the top of the file. Pillow and
  the fonts are only reached for when the page is drawn; if either is
  missing, the program copies the finished `frontpage.png` shipped
  next to it instead, so it also runs in a bare sandbox or from a
  read-only copy of this repository.

## What is in here

* `main.py` — the generator: draws the page and writes the entry.
* `frontpage.png` — the finished front page, also the fallback image.
* `LICENSE` — MIT.
* `.makefun/owner.json` — bounty claim file.
