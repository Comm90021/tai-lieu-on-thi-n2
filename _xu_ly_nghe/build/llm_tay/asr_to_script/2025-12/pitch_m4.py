"""Check the speaker changes in the question and answer audio."""

from array import array
from collections import Counter
from math import sqrt
from pathlib import Path
from statistics import median
import sys
import wave

build = Path(__file__).resolve().parents[3]
root = build / "asr" / "2025-12"
first, last = map(int, sys.argv[1:]) if len(sys.argv) == 3 else (2292, 2688)
with wave.open(str(root / "full.wav"), "rb") as stream:
    rate = stream.getframerate()
    stream.setpos(first * rate)
    samples = array("h", stream.readframes((last - first) * rate))


def pitch(start, end):
    pitches = []
    for offset in range((start - first) * rate, (end - first) * rate - 960, 2400):
        frame = [sum(samples[k:k+8]) / 8 for k in range(offset, offset+960, 8)]
        mean = sum(frame) / len(frame)
        centered = [x - mean for x in frame]
        if sum(x * x for x in centered) < 35_000_000:
            continue
        scores = []
        for lag in range(5, 34):
            left, right = centered[:-lag], centered[lag:]
            scale = sqrt(sum(x*x for x in left) * sum(x*x for x in right))
            scores.append(sum(x*y for x, y in zip(left, right)) / scale if scale else 0)
        peaks = [(index, value) for index, value in enumerate(scores[1:-1], 1)
                 if value > 0.80 and value > scores[index-1] and value >= scores[index+1]]
        if peaks:
            limit = 0.94 * max(value for _, value in peaks)
            lag = next(index + 5 for index, value in peaks if value >= limit)
            pitches.append(2000 / lag)
    return (round(median(pitches)), Counter(round(x / 25) * 25 for x in pitches).most_common(3)) if pitches else ""


for sec in range(first, last, 4):
    result = pitch(sec, min(sec + 4, last))
    if result:
        print(sec, result)
