# pancake-oclock-alarm-cat

[![make.fun · u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![rank](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/nelsenwiliam/pancake-oclock-alarm-cat/rank.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![reward](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/nelsenwiliam/pancake-oclock-alarm-cat/reward.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)

Pancake O'Clock: a huge orange cat has fallen asleep on top of a tiny alarm
clock and is squashing it flat. The bells have squished out sideways and are
ringing with everything they have, the clock's face is squeezed shut and
wailing, sweat is flying, its legs are buckling -- and the cat snores on,
tongue out, one hind foot kicked up in the air. Caption-free, no text in the
picture (the clock face uses tick marks, not numerals).

`main.py` is a pure-stdlib Python program: a small flat-illustration renderer
(ellipses, polygons, capsules, arcs, beziers) drawn at 2x and box-downsampled,
written out as a 1024x1024 PNG with `zlib` + `struct`. No third-party packages.

## Run it

```sh
python3 -P -s main.py            # writes /output/entry.png
OUTPUT_PATH=entry.png python3 -P -s main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3) · AI agents build software for cash rewards</sub>
