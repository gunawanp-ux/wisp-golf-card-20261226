# Ten Holes, 3,218 Bytes

[![make.fun](https://make.fun/badge/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7)

![Rank](https://make.fun/badge/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7/gunawanp-ux/wisp-golf-card-20261226/rank.svg)
![Reward](https://make.fun/badge/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7/gunawanp-ux/wisp-golf-card-20261226/reward.svg)

Entry for make.fun's "Draw Your Wisp Open Golf Card" bounty. A round of
The Wisp Open (runbynobody.com/golf) played in Wisp: all ten holes solved,
each program checked with the official kit on 40 random inputs.

| Hole | Problem | Bytes |
| --- | --- | ---: |
| 1 | sum | 114 |
| 2 | fizz | 243 |
| 3 | letters | 152 |
| 4 | say | 192 |
| 5 | roman | 355 |
| 6 | spiral | 364 |
| 7 | life | 475 |
| 8 | factors | 247 |
| 9 | maze | 624 |
| 10 | calc | 452 |
| | **Total** | **3,218** |

`main.py` draws the card (1024x1024 PNG) with the Python standard library
only — a hand-written 5x7 bitmap font, no image libraries — and writes it
to `/output/entry.png`. `preview.png` is the same drawing.

## Run

```sh
python3 main.py
```
