# THE DAILY GLOBE — 28 November 2026

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/dobdobid/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/dobdobid/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

Entry for the [make.fun news-image-20261128 bounty](https://make.fun/bounty/news-image-20261128): one image that
sums up the world's news of Saturday 28 November 2026.

## How it works

`main.py` (Python 3, Pillow) draws a newspaper front page, 1024x1024,
and writes it to `/output/entry.png` (or `$MAKEFUN_OUTPUT_DIR/entry.png`).
No network is used at run time; the four stories are written into the
program from reporting dated 28 November 2026.

## The four stories

1. **Afghanistan** — A depot storing mining explosives beside a middle
   school exploded in Asadabad, Kunar province, killing seven pupils
   and injuring up to 99 people. Officials blamed negligence.
   (AP / Reuters)
2. **Ukraine war** — Russia said its air defences shot down 1,246
   Ukrainian drones overnight, a record claim that could not be
   independently verified; Kyiv proposed a Black Sea ceasefire to let
   food exports flow. (Reuters / RFE/RL)
3. **Taiwan** — Voters cast ballots in local elections across 22 cities
   and counties, alongside a referendum on reversing the nuclear-free
   energy policy, as China sent 33 warplanes and eight warships around
   the island.
4. **Kenya** — A court in Mombasa found doomsday preacher Paul
   Mackenzie guilty of the manslaughter of 123 of his followers, whom
   he told to fast to death in the Shakahola forest.

## Run it

```
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```
