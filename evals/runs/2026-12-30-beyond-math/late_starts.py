"""EVAL TOOLING: for every render a critic was shown, find the captions the text timeline lists
later than the video shows them. A caption counts as late by d seconds if the caption band is inked continuously from
d seconds before its listed start, and no other long text is listed in that stretch.

  python evals/runs/2026-12-30-beyond-math/late_starts.py

The band can hold other things than captions (labels, the first line of a two-line caption), so each line printed is
a candidate to check on a frame, not a finding. It reads each render's own mp4, which is not committed: re-render the
scene files under jobs/*/scenes/*/renders/ to get them back."""
import glob
import json
import subprocess
from pathlib import Path

import numpy as np

W, H, Y0, Y1 = 854, 480, 392, 476
JOBS = str(Path(__file__).resolve().parent / "jobs")


def band_on(video: str) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", video, "-vf", f"crop={W}:{Y1 - Y0}:0:{Y0},format=gray",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return (np.frombuffer(raw, np.uint8).reshape(-1, Y1 - Y0, W) > 110).sum(axis=(1, 2)) > 150


total = late1 = late2 = 0
for outcome_path in sorted(glob.glob(f"{JOBS}/*/scenes/Part*/outcome.json")):
    job, part = outcome_path.split("/")[-4], outcome_path.split("/")[-2]
    outcome = json.load(open(outcome_path))
    shown = sorted({c["render"] for c in outcome["critiques"]} | ({outcome["audit"]["render"]} if outcome.get("audit") else set()))
    for n in shown:
        base = f"{JOBS}/{job}/scenes/{part}/renders/{n:02d}/render/{part}"
        report = json.load(open(f"{base}/report.json"))
        fps = report["fps"]
        on = band_on(glob.glob(f"{base}/*.mp4")[0])
        long_texts = [e for e in report["text_timeline"] if len(e["text"]) >= 24]
        spans = sorted((a, b, e["text"]) for e in long_texts for a, b in e["seen"])
        for a, b, text in spans:
            total += 1
            # the latest end of any other long text listed before this one starts
            prev_end = max([b2 for a2, b2, t2 in spans if t2 != text and a2 < a and b2 <= a] + [0.0])
            i = int(round(a * fps))
            j = i
            while j > 0 and on[j - 1] and (j - 1) / fps > prev_end + 0.5:
                j -= 1
            d = round((i - j) / fps, 2)
            if d > 1.0:
                late1 += 1
                late2 += d > 2.0
                print(f"{job} {part} r{n}: listed from {a:6.2f} (to {b:6.2f}), band inked from {j / fps:6.2f}: {d:5.2f} s late  | {text[:58]}")
print(f"long texts listed: {total}; listed more than 1 s late: {late1}; more than 2 s late: {late2}")
