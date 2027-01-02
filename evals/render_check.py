"""Render a ManimCE scene file and check what the render looks like.

A scene that renders is not a scene that looks right. After every `play` (and
every `wait`, which ManimCE implements as a `play`) this records a keyframe and
the bounding box of every visible text mobject, then reports defects that a
successful render does not rule out:

  text_offframe   a text mobject extends past the camera frame (clipped)
  text_overlap    two text mobjects' boxes overlap by >= OVERLAP_FRACTION of the smaller box
  text_gap        two text boxes face each other closer than MIN_TEXT_GAP: they read as one block. They
                  must face along MIN_SHARED_EDGE; boxes that intersect need only SHARED_EDGE_FRACTION of
                  the shorter facing edge, so two small labels running into each other side by side count
                  too (but not the parts of one small formula, which sit just apart)
  stroke_text     a line or shape edge crosses a text's glyphs (drawn over it, or running through
                  text that has no background box), or a text's background box hides content.
                  A NumberPlane grid may run under any text; a straight line that runs off the
                  frame may run under a background box, but not through bare glyphs
  shape_offframe  a shape extends past the frame; background grids and straight lines that run
                  off-screen on purpose are exempt
  plane_gap       a NumberPlane that filled the frame no longer does (a transform left it empty
                  in places)
  jump            a visible mobject moves JUMP_UNITS or more at once without being animated: an
                  updater taking over on a play's first frame, or a move made between two plays
  tiny_text       text drawn smaller than Text at MIN_FONT_SIZE (warning, not a defect). Sizes are
                  compared as Text draws them: MathTex, Tex and numbers draw smaller at the same
                  font_size (TEX_SCALE). TeX is measured glyph by glyph, at the size TeX set each
                  (read from the DVI): a sub- or superscript draws at 0.7 of the formula and is held
                  to MIN_SCRIPT_SIZE; a fraction set at script size (a \\tfrac) and a script on a
                  script are held to MIN_FONT_SIZE like the rest. A number on its own (a tick label,
                  a value) is held to MIN_NUMBER_SIZE. One warning covers a class at one size.

Draw order is the camera's: z_index first, then the order of the scene's mobject list. (Manim
redraws the mobjects a play moves on top of a still image of the rest, but what it redraws is a
suffix of that same order, so the order does not change during a play.) Each finding names the
scene-file line that made the mobject ("made at construct:41").

Between keyframes the scene is also sampled SAMPLES_PER_S times per second of video, for the text
timeline and for two checks. A shape or text that is inside the frame when a play starts and when it ends, but past the
frame in a sample, left the frame and came back: shape_offframe or text_offframe, whether an
animation or an updater moved it. A caption that slides in from off-screen is not flagged, since it
was not in the frame at the start. And plane_gap, except for a plane that Create or Uncreate is
drawing or undrawing. These findings say "during the play at". Crossings and overlaps are checked
only at keyframes: mid-motion, they are usually the motion itself.

Text in a ThreeDScene that is not fixed in frame is counted as `unchecked_3d_text`
instead of being checked: where it lands on screen depends on the camera projection. Text fixed
in frame is checked against a frame around the camera's frame_center as of the first frame
(set_camera_orientation(frame_center=...) before it shifts fixed text on screen too). ManimCE's 3D
camera keeps the drawing transform it made then, so a frame_center moved later (move_camera)
shifts 3D objects but not fixed text. The other geometry checks are skipped in a ThreeDScene.

Output, per scene, under OUT/<SceneName>/:
  report.json        status, timings, defects, warnings, per-keyframe stats, and the text timeline:
                     every text on screen (its centre in the frame), with the times it was fully
                     shown, from the end of its fade or write-on to the start of its fade-out
  keyframes/*.png    the frame after each play / wait (consecutive duplicates dropped)
  contact_sheet.png  keyframes in a grid, timestamped, defect boxes drawn in red
  <SceneName>.mp4    the rendered video
and OUT/run.json summarising the whole file.

The scene file is untrusted code. It runs in a child process with a timeout, which
isolates crashes and hangs but is NOT a sandbox: run this inside one (no network,
CPU / memory limits).

Usage:
  python evals/render_check.py SCENE_FILE --out DIR [--scene NAME ...]
                                [--quality low|medium|high] [--timeout SECONDS]

Exit status is 0 if every scene rendered and 1 otherwise; layout defects do not
change it, so callers decide how to weigh them.
"""

from __future__ import annotations

import argparse
import functools
import importlib.util
import inspect
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time
import traceback
from dataclasses import dataclass, field
from pathlib import Path

try:
    from . import layout_checks as lc  # imported as part of the evals package
except ImportError:  # run as a script; the child runs with -I, which leaves its own dir off sys.path
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import layout_checks as lc

OVERLAP_FRACTION = 0.10
MIN_FONT_SIZE = 18  # as Text draws it: below this a digit is under about 11 px tall at 480p
# Font sizes are not comparable across classes: at the same font_size, MathTex, Tex, DecimalNumber and Integer
# draw a digit 0.68 as tall as Text (measured on ManimCE 0.19; a test re-measures it). Their sizes are scaled
# by this before they are compared with MIN_FONT_SIZE.
TEX_SCALE = 0.68
# A number on its own reads at a smaller size than words or formulas: a DecimalNumber, or a text that is only a
# number (a tick label, a value), but not a number inside a formula. Set from the tiny_text review in
# evals/runs/2026-12-30-text-timeline-tex-size, where such numbers drawn as Text at 17.7 read easily.
MIN_NUMBER_SIZE = 17
# A plain sub- or superscript reads at a smaller size than the line it sits on: an index or a mark beside a
# full-size base. That does not hold for the digits of a fraction set at script size (a \tfrac, or a \frac in
# running text or a matrix), or for a script on a script: those are held to MIN_FONT_SIZE. Set from the review in
# evals/runs/2026-12-30-glyph-size: plain scripts drawn like Text at 14.3 and above all read, and at 13.3 some
# did not; script-size fractions and scripts on scripts read small at every size seen, up to 17.1.
MIN_SCRIPT_SIZE = 14
TEX_NORMAL_PT = 10  # the TeX template's normal size: a glyph TeX set at 7 pt draws at 0.7 of the font_size
# TeX sets a script at about 0.7 of the normal size, and a script on a script at 0.5. Between 0.75 and the
# normal size are the smaller text sizes (\small, \footnotesize).
SCRIPT_RATIO = (0.65, 0.75)
# Fonts TeX uses at one size whatever the size of the math around them: the extension font, which holds the big
# delimiters, root signs and operators. Such a glyph says nothing about the size of the box it is in.
ONE_SIZE_FONTS = ("cmex",)
# TeX glyphs that are small by design and never misread: the degree ring (\circ) and the prime, both in cmsy
SMALL_BY_DESIGN = {("cmsy", 14), ("cmsy", 48)}
# A keyframe repeats the previous one if fewer than this fraction of pixels changed visibly.
# Counted rather than averaged: a small label appearing in a mostly empty frame barely moves the mean.
DUPLICATE_FRAME_CHANGED = 1e-4
CHANGED_PIXEL_DELTA = 16
QUALITIES = {"low": "low_quality", "medium": "medium_quality", "high": "high_quality"}
THUMB_WIDTH = 384
SHEET_COLUMNS = 4

# Geometry checks, in scene units (the default frame is 14.2 x 8, about 60 px per unit at 480p).
SHAPE_FRAME_TOL = 0.05   # a shape may reach this far past the frame (stroke width, rounding)
MIN_CROSSING = 0.03      # this much stroke inside a text's glyph boxes crosses the text (~2 px at 480p)
MIN_HIDDEN = 0.10        # this much content under a text's background box is hidden by it
MIN_TEXT_GAP = 0.05      # facing text boxes closer than this read as one block ...
MIN_SHARED_EDGE = 0.30   # ... if they face each other along at least this length,
SHARED_EDGE_FRACTION = 0.5  # ... or, for boxes that intersect, this share of the shorter facing edge if less:
                            # a line of small text is under 0.30 tall, so two labels side by side face along less
JUMP_UNITS = 0.50        # a move this large in one step, with no animation, is a jump
PLANE_UNCOVERED = 0.01   # share of the frame a plane that once filled it may leave empty
PLANE_FILLS = 0.005      # a plane leaving at most this share empty at a keyframe fills the frame
SAMPLES_PER_S = 3        # samples between keyframes, per second of video
VISIBLE_OPACITY = 0.05
TIMELINE_TEXT_CHARS = 120  # a text in the timeline is cut to this length
STRENGTH_TOL = 0.02      # a text whose strength changes by less than this share between two samples is holding
V2_KINDS = ("text_gap", "stroke_text", "shape_offframe", "plane_gap", "jump")


# --------------------------------------------------------------------------- parent


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("scene_file", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--scene", action="append", default=[], help="render only this scene (repeatable)")
    parser.add_argument("--quality", choices=sorted(QUALITIES), default="low")
    parser.add_argument("--timeout", type=float, default=900.0, help="seconds for the whole file")
    parser.add_argument("--child", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args(argv)

    if args.child:
        code = _child_main(args.scene_file, args.out, args.scene, args.quality)
        # An exception inside a play leaves manim's frame-writer thread blocked on its queue, and
        # that non-daemon thread would keep this process alive until the parent's timeout. Every
        # report is on disk by now, so end the process without waiting for threads.
        sys.stdout.flush()
        sys.stderr.flush()
        os._exit(code)

    scene_file = args.scene_file.resolve()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    for stale in [p.parent for p in out.glob("*/report.json")] + [out / "run.json"]:
        # only remove what this tool wrote on an earlier run, never anything else in OUT
        shutil.rmtree(stale) if stale.is_dir() else stale.unlink(missing_ok=True)
    cmd = [sys.executable, "-I", str(Path(__file__).resolve()), str(scene_file),
           "--out", str(out), "--quality", args.quality, "--child"]
    for name in args.scene:
        cmd += ["--scene", name]

    start = time.monotonic()
    run = {"file": str(scene_file), "quality": args.quality, "status": None, "scenes": [], "error": None}
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=args.timeout)
    except subprocess.TimeoutExpired:
        run["status"] = "timeout"
        run["error"] = f"no result after {args.timeout:.0f}s"
    else:
        reports = _read_reports(out)
        run["scenes"] = [{k: r[k] for k in ("scene", "status", "counts")} for r in reports]
        if proc.returncode == 0 and reports and all(r["status"] == "ok" for r in reports):
            run["status"] = "ok"
        else:
            run["status"] = "error"
            if not reports:  # the child died before it could report on any scene
                run["error"] = _tail(proc.stderr, 40) or f"child exited with {proc.returncode}"
    run["wall_s"] = round(time.monotonic() - start, 2)
    (out / "run.json").write_text(json.dumps(run, indent=2))
    print(_summarise(run, _read_reports(out)))
    return 0 if run["status"] == "ok" else 1


def _read_reports(out: Path) -> list[dict]:
    reports = [json.loads(p.read_text()) for p in out.glob("*/report.json")]
    return sorted(reports, key=lambda r: r["order"])


def _summarise(run: dict, reports: list[dict]) -> str:
    """Compact plain-text summary: what a person or a coding agent reads after a render."""
    lines = [f"{Path(run['file']).name}: {run['status']} ({run['wall_s']}s wall)"]
    if run["error"]:
        lines.append(f"  error: {run['error']}")
    for r in reports:
        head = f"  {r['scene']}: {r['status']}"
        if r["status"] == "ok":
            head += f", {r['duration_s']}s of video, {r['n_plays']} plays, {r['n_keyframes']} keyframes"
        lines.append(head)
        if r["error"]:
            lines.append("    " + r["error"]["summary"])
        for d in r["defects"] + r["warnings"]:
            at = f", {d.get('when', 'after')} the play at {d['first_at']}" if d.get("first_at") else ""
            worst = f" (as at t={d['worst_t']}s)" if d.get("worst_t", d["first_t"]) != d["first_t"] else ""
            lines.append(f"    [{d['kind']}] t={d['first_t']}s{at}: {d['detail']}{worst}")
        if r["counts"]["unchecked_3d_text"]:
            lines.append(f"    ({r['counts']['unchecked_3d_text']} text mobjects in 3D space were not checked)")
        for err in r.get("checker_errors", []):
            lines.append(f"    (checker error, not the scene's: {err['summary']})")
    return "\n".join(lines)


def _tail(text: str, n: int) -> str:
    return "\n".join(text.strip().splitlines()[-n:])


# --------------------------------------------------------------------------- child


@dataclass
class TextBox:
    desc: str
    x0: float
    y0: float
    x1: float
    y1: float
    font_size: float | None
    draws_as: float | None = None  # the font size at which Text would draw this as tall. For TeX, that is the
                                   # glyph smallest against its limit; pt and kind are that glyph's
    cls: str = ""                  # the mobject's class name
    pt: float | None = None        # for TeX: the size TeX set that glyph at (TEX_NORMAL_PT is normal)
    lone_number: bool = False      # a number on its own, held to MIN_NUMBER_SIZE
    kind: str | None = None        # for TeX: what that glyph is (_glyph_kind); None at normal size

    @property
    def area(self) -> float:
        return max(self.x1 - self.x0, 0.0) * max(self.y1 - self.y0, 0.0)


@dataclass
class Finding:
    kind: str
    key: tuple
    detail: str
    boxes: list[TextBox]
    score: float = 0.0  # severity; a later occurrence with a higher score replaces the detail


@dataclass
class Recorder:
    """Collects keyframes and layout findings for one scene while it renders."""

    out_dir: Path
    keyframes: list[dict] = field(default_factory=list)
    findings: dict[tuple, dict] = field(default_factory=dict)
    n_plays: int = 0
    n_samples: int = 0
    last_t: float = 0.0
    unchecked_3d: set[int] = field(default_factory=set)
    overhead_s: float = 0.0
    checker_errors: list[dict] = field(default_factory=list)
    text_timeline: dict[str, list[list[float]]] = field(default_factory=dict)  # text -> [[first t, last t], ...]
    _last_frame: object = None
    _text_on_screen: dict[str, float] = field(default_factory=dict)  # text with a run still open -> its strength
    # text that the last sample had and that has no run yet -> (when it reached its strength, that strength)
    _text_pending: dict[str, tuple[float, float]] = field(default_factory=dict)
    _play_t0: float = 0.0
    _frames_in_play: int = 0
    _scores: dict[tuple, float] = field(default_factory=dict)
    _three_d: bool | None = None
    _play_at: str = ""
    _play_kinds: list[str] = field(default_factory=list)  # found during the running play, for its keyframe
    _before_play: dict = field(default_factory=dict)
    _after_play: dict = field(default_factory=dict)
    _first_frame_pending: bool = False
    _next_sample_t: float = 0.0
    _filling_planes: set[int] = field(default_factory=set)
    _in_frame_at_start: set[str] = field(default_factory=set)  # descs of shapes and texts inside the frame
    _excursions: dict[str, tuple] = field(default_factory=dict)  # desc -> (finding, t), worst so far this play

    # Each hook below runs inside the scene's own play loop. A bug in this checker must not look
    # like a failure of the scene, so these record their own exceptions and let the render go on.

    def play_started(self, scene, at: str) -> None:
        """Before a play: catch mobjects that moved since the last play, and note what is in frame."""
        start = time.monotonic()
        try:
            self._play_at = at
            self._play_t0 = round(float(scene.renderer.time), 2)
            self._frames_in_play = 0
            self._excursions = {}
            self._in_frame_at_start = set()
            now = _positions(scene)
            if not self._is_3d(scene):
                if self._after_play:
                    moved = _jumps(self._after_play, now, exclude=set())
                    if moved:
                        t = round(float(scene.renderer.time), 2)
                        self._record([_jump_finding(moved, "before", at)], t, at, when="before")
                        self._play_kinds.append("jump")
                bounds = _frame_bounds(scene)
                offframe = _offframe(_geometry(scene, bounds, keyframe=False), bounds)
                self._in_frame_at_start = {key for key, f in offframe.items() if f is None}
            self._before_play = now
            self._first_frame_pending = True
        except Exception as exc:  # noqa: BLE001 - see the note above
            self._checker_error(exc)
        self.overhead_s += time.monotonic() - start

    def on_frame(self, scene) -> None:
        """After each frame's update inside a play: first-frame jumps, and samples between keyframes."""
        start = time.monotonic()
        try:
            self._frames_in_play += 1
            flat = not self._is_3d(scene)
            t = float(scene.renderer.time)
            if flat and self._first_frame_pending:
                self._first_frame_pending = False
                animated, _ = _animated_ids(scene)
                moved = _jumps(self._before_play, _positions(scene), exclude=animated)
                if moved:
                    self._record([_jump_finding(moved, "during", self._play_at)], round(t, 2), self._play_at,
                                 when="during")
                    self._play_kinds.append("jump")
            if t >= self._next_sample_t:
                self._next_sample_t = t + 1.0 / SAMPLES_PER_S
                self.n_samples += 1
                if flat:
                    found = self._sample(scene, round(t, 2))
                    self._record(found, round(t, 2), self._play_at, when="during")
                    self._play_kinds.extend(f.kind for f in found)
                # last, so that a failure here cannot cost a finding
                self._note_text(scene, list(_text_mobjects(scene)), _frame_bounds(scene), round(t, 2), sample=True)
        except Exception as exc:  # noqa: BLE001 - see the note above
            self._checker_error(exc)
        self.overhead_s += time.monotonic() - start

    def snapshot(self, scene, at: str) -> None:
        """Record the state after a play; `at` is where the scene file called it (see _call_site)."""
        start = time.monotonic()
        self.n_plays += 1
        t = round(float(scene.renderer.time), 2)
        self.last_t = t
        bounds = _frame_bounds(scene)
        texts = list(_text_mobjects(scene))
        boxes = self._text_boxes(scene, texts)
        found = _check_layout(boxes, bounds)
        try:
            # a play without a frame of its own is a still wait: the picture at its end was up from its start
            self._note_text(scene, texts, bounds, t, since=t if self._frames_in_play else self._play_t0)
            if not self._is_3d(scene):
                found += self._keyframe_geometry(scene, boxes, bounds)
                self._confirm_excursions(scene, bounds)
            self._after_play = _positions(scene)
        except Exception as exc:  # noqa: BLE001 - see the note above
            self._checker_error(exc)
        self._record(found, t, at)
        kinds = [f.kind for f in found] + list(dict.fromkeys(self._play_kinds))
        self._play_kinds = []

        frame = _current_frame(scene)
        if self._last_frame is not None and _changed_fraction(frame, self._last_frame) < DUPLICATE_FRAME_CHANGED:
            self.keyframes[-1]["findings"].extend(kinds)
            self.keyframes[-1]["boxes"].extend(_box_json(b) for f in found for b in f.boxes)
        else:
            from PIL import Image

            name = f"{len(self.keyframes) + 1:03d}_t{t:07.2f}.png"
            (self.out_dir / "keyframes").mkdir(exist_ok=True)
            Image.fromarray(frame).convert("RGB").save(self.out_dir / "keyframes" / name)
            self.keyframes.append({
                "file": f"keyframes/{name}", "t": t, "play": self.n_plays, "at": at, "n_text": len(boxes),
                "bounds": bounds, "findings": kinds,
                "boxes": [_box_json(b) for f in found for b in f.boxes]})
            self._last_frame = frame
        self.overhead_s += time.monotonic() - start

    def _note_text(self, scene, texts: list, bounds: list[float], t: float, *, since: float | None = None,
                   sample: bool = False) -> None:
        """The text timeline: when each text was on screen, fully shown. The critic sees only some frames, so a
        caption can come and go between two of them; this says whether it was there, and when. A text counts if
        the centre of its box is in the frame (about half of it shows): text drawn below the frame is not on
        screen, whatever it says. Text in 3D space counts wherever it is: its place on screen is unknown.

        Called with the visible TEXTS at the end of each play and, with SAMPLE, at each sample during one. A run
        of times starts when the text has come in: at the end of a play, or at the first sample that the next
        one finds it no stronger than (_strength), so a caption that fades in as a long play starts is listed
        from the end of its fade, not of the play. Text first seen at the end of a play has been there since
        SINCE: the start of that play, if it was a still wait. A run ends when the text starts to go: at the last
        sample or play end that found it no weaker than the one before. So a fade that fills a play of its own
        gives the times of the plays on either side of it.

        A sample starts no run for a text that the next sample does not have, which leaves out each passing
        value of a number that an updater is changing; nor for a bare part of a formula (_formula_part)."""
        fixed = getattr(scene.renderer.camera, "fixed_in_frame_mobjects", set())
        is_3d, (x0, y0, x1, y1) = self._is_3d(scene), bounds

        def on_screen(mob) -> bool:
            if is_3d and mob not in fixed:
                return True
            cx, cy = mob.get_center()[:2]
            return x0 <= cx <= x1 and y0 <= cy <= y1

        shown: dict[str, tuple[float, bool]] = {}  # text -> (its strength, whether what shows it can start a run)
        for mob in texts:
            if on_screen(mob):
                text = _shown_text(mob)
                strength, can_start = shown.get(text, (0.0, False))
                shown[text] = (max(strength, _strength(mob)), can_start or not (sample and _formula_part(mob)))
        still_open, pending = {}, {}
        for text, (strength, can_start) in shown.items():
            if text in self._text_on_screen:
                if strength >= self._text_on_screen[text] * (1 - STRENGTH_TOL):  # not on its way out
                    self.text_timeline[text][-1][1] = t
                still_open[text] = strength
                continue
            reached, before = self._text_pending.get(text, (None, 0.0))
            coming_in = strength > before * (1 + STRENGTH_TOL)
            if reached is not None and not coming_in and strength > 0:  # it has held since the last sample
                first = reached
            elif not sample:
                first = t if since is None else since
            else:
                if can_start:
                    pending[text] = (t, strength) if coming_in or reached is None else (reached, before)
                continue
            self.text_timeline.setdefault(text, []).append([first, t])
            still_open[text] = strength
        self._text_on_screen, self._text_pending = still_open, pending

    def _text_boxes(self, scene, texts: list) -> list[TextBox]:
        fixed = getattr(scene.renderer.camera, "fixed_in_frame_mobjects", set())
        is_3d = self._is_3d(scene)
        boxes = []
        for mob in texts:
            if is_3d and mob not in fixed:
                self.unchecked_3d.add(id(mob))
                continue
            boxes.append(_text_box(mob))
        return boxes

    def _keyframe_geometry(self, scene, boxes: list[TextBox], bounds: list[float]) -> list[Finding]:
        geo = _geometry(scene, bounds, keyframe=True)
        for plane in geo.planes:
            if plane.uncovered <= PLANE_FILLS:
                self._filling_planes.add(plane.id)
        return (_text_gaps([_ink_box(t) for t in geo.texts]) + _stroke_text(geo.texts, geo.edges)
                + _shape_offframe(geo.shapes, bounds) + _plane_gaps(geo.planes, self._filling_planes))

    def _sample(self, scene, t: float) -> list[Finding]:
        """A sample between keyframes: plane gaps now, and candidates for _confirm_excursions."""
        bounds = _frame_bounds(scene)
        geo = _geometry(scene, bounds, keyframe=False)
        for key, f in _offframe(geo, bounds).items():
            if f is not None and key in self._in_frame_at_start:
                self._excursions.setdefault(key, []).append((f, t))
        return _plane_gaps([p for p in geo.planes if not p.partial], self._filling_planes)

    def _confirm_excursions(self, scene, bounds: list[float]) -> None:
        """At the end of a play: what was past the frame in a sample, but is inside it again, left and came back.

        Something still past the frame at the end is a keyframe finding; something removed by the
        play, such as a caption sliding out, was not meant to come back.
        """
        if not self._excursions:
            return
        at_end = _offframe(_geometry(scene, bounds, keyframe=False), bounds)
        for key, samples in self._excursions.items():
            if key in at_end and at_end[key] is None:
                for f, t in samples:
                    f.detail += " mid-play: it is inside the frame when this play starts and when it ends"
                    self._record([f], t, self._play_at, when="during")
                self._play_kinds.append(key[0])
        self._excursions = {}

    def _record(self, found: list[Finding], t: float, at: str, when: str = "after") -> None:
        for f in found:
            entry = self.findings.get(f.key)
            if entry is None:
                # worst_t: when the occurrence the detail describes happened, so its "around x, y" can be found
                entry = self.findings[f.key] = {"kind": f.kind, "detail": f.detail, "first_t": t, "first_at": at,
                                                "last_t": t, "worst_t": t}
                if when != "after":
                    entry["when"] = when
                self._scores[f.key] = f.score
            elif f.score > self._scores[f.key]:
                entry["detail"], entry["worst_t"] = f.detail, t
                self._scores[f.key] = f.score
            entry["last_t"] = t
            counter = "n_keyframes" if when == "after" else "n_samples"
            entry[counter] = entry.get(counter, 0) + 1

    def _is_3d(self, scene) -> bool:
        if self._three_d is None:
            from manim import ThreeDScene

            self._three_d = isinstance(scene, ThreeDScene)
        return self._three_d

    def _checker_error(self, exc: BaseException) -> None:
        if len(self.checker_errors) < 5:
            self.checker_errors.append({"summary": f"{type(exc).__name__}: {exc}"[:300],
                                        "traceback": "".join(traceback.format_exception(exc))[-3000:]})


_RECORDER: Recorder | None = None


def _child_main(scene_file: Path, out: Path, only: list[str], quality: str) -> int:
    global _RECORDER
    import logging

    import numpy as np
    from manim import Mobject, Scene, SingleStringMathTex, Transform, config, tempconfig

    original_play = Scene.play
    original_update_to_time = Scene.update_to_time
    original_mobject_init = Mobject.__init__
    original_tex_init = SingleStringMathTex.__init__
    original_transform_finish = Transform.finish

    def play(self, *args, **kwargs):
        at = _call_site(sys._getframe(1), scene_file)
        if _RECORDER is not None:
            _RECORDER.play_started(self, at)
        original_play(self, *args, **kwargs)
        if _RECORDER is not None:
            _RECORDER.snapshot(self, at)

    def update_to_time(self, t):
        original_update_to_time(self, t)
        if _RECORDER is not None:
            _RECORDER.on_frame(self)

    @functools.wraps(original_mobject_init)
    def mobject_init(self, *args, **kwargs):
        original_mobject_init(self, *args, **kwargs)
        # where the scene file made this mobject, so a finding can point at the line; copies keep it
        self._rc_site = _innermost_site(sys._getframe(1), scene_file)

    def checked(tag):  # run a tagging step; it is check overhead, and its failure a checker error, not the scene's
        start = time.monotonic()
        try:
            tag()
        except Exception as exc:  # an untagged glyph is measured by its mobject's font_size instead
            if _RECORDER is not None:
                _RECORDER._checker_error(exc)
        if _RECORDER is not None:
            _RECORDER.overhead_s += time.monotonic() - start

    @functools.wraps(original_tex_init)
    def tex_init(self, *args, **kwargs):
        original_tex_init(self, *args, **kwargs)
        checked(lambda: _tag_glyphs(self))

    @functools.wraps(original_transform_finish)
    def transform_finish(self):
        original_transform_finish(self)
        checked(lambda: _retag(self))

    Scene.play = play
    Scene.update_to_time = update_to_time
    Mobject.__init__ = mobject_init
    SingleStringMathTex.__init__ = tex_init
    Transform.finish = transform_finish
    logging.getLogger("manim").setLevel(logging.WARNING)

    module = _load_module(scene_file)
    scene_classes = _scene_classes(module, Scene)
    if only:
        missing = set(only) - {c.__name__ for c in scene_classes}
        if missing:
            raise SystemExit(f"no scene named {sorted(missing)} in {scene_file}")
        scene_classes = [c for c in scene_classes if c.__name__ in only]
    if not scene_classes:
        raise SystemExit(f"no Scene subclass defined in {scene_file}")

    all_ok = True
    shared_tex = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "shape-rotator" / "tex"
    shared_tex.mkdir(parents=True, exist_ok=True)
    tex_dir = Path(tempfile.mkdtemp(prefix="render_check_tex_"))
    _seed_tex_cache(shared_tex, tex_dir)
    for order, cls in enumerate(scene_classes):
        scene_out = out / cls.__name__
        if scene_out.exists():
            shutil.rmtree(scene_out)
        scene_out.mkdir(parents=True)
        media = Path(tempfile.mkdtemp(prefix="render_check_"))
        _RECORDER = Recorder(scene_out)
        report = {"scene": cls.__name__, "order": order, "file": str(scene_file), "quality": quality,
                  "status": "ok", "error": None, "video": None}
        start = time.monotonic()
        unread_before = len(_TEX_UNREAD)
        try:
            with tempconfig({}):
                config.renderer = "cairo"
                config.quality = QUALITIES[quality]
                config.media_dir = str(media)
                config.tex_dir = str(tex_dir)
                config.disable_caching = True
                config.no_latex_cleanup = True  # keep each new formula's DVI: it says what size TeX set each glyph
                config.write_to_movie = True
                config.preview = False
                config.progress_bar = "none"
                random.seed(0)
                np.random.seed(0)
                scene = cls()
                scene.render()
                movie = Path(scene.renderer.file_writer.movie_file_path)
                shutil.copy(movie, scene_out / f"{cls.__name__}.mp4")
                report["video"] = f"{cls.__name__}.mp4"
                report["resolution"] = [config.pixel_width, config.pixel_height]
                report["fps"] = config.frame_rate
        except Exception as exc:  # the scene is untrusted code; any failure is a result to report
            all_ok = False
            report["status"] = "error"
            report["error"] = {"type": type(exc).__name__, "summary": f"{type(exc).__name__}: {exc}"[:500],
                               "traceback": _scene_traceback(exc, scene_file)}
        finally:
            shutil.rmtree(media, ignore_errors=True)
        rec = _RECORDER
        _RECORDER = None
        report["render_wall_s"] = round(time.monotonic() - start, 2)
        report["check_overhead_s"] = round(rec.overhead_s, 2)
        report["duration_s"] = rec.last_t
        report["n_plays"] = rec.n_plays
        report["n_keyframes"] = len(rec.keyframes)
        report["n_samples"] = rec.n_samples
        report["max_visible_text"] = max((k["n_text"] for k in rec.keyframes), default=0)
        report["defects"] = [f for f in rec.findings.values() if f["kind"] != "tiny_text"]
        report["warnings"] = [f for f in rec.findings.values() if f["kind"] == "tiny_text"]
        report["counts"] = {
            "text_offframe": sum(f["kind"] == "text_offframe" for f in rec.findings.values()),
            "text_overlap": sum(f["kind"] == "text_overlap" for f in rec.findings.values()),
            **{kind: sum(f["kind"] == kind for f in rec.findings.values()) for kind in V2_KINDS},
            "tiny_text": len(report["warnings"]),
            "unchecked_3d_text": len(rec.unchecked_3d),
        }
        report["checker_errors"] = rec.checker_errors
        # formulas first measured in this scene whose glyph sizes could not be read (each is read once per process)
        report["tex_unread"] = len(_TEX_UNREAD) - unread_before
        report["text_timeline"] = [{"text": text, "seen": runs} for text, runs in rec.text_timeline.items()]
        report["keyframes"] = rec.keyframes
        if rec.keyframes:
            _contact_sheet(rec.keyframes, scene_out)
        (scene_out / "report.json").write_text(json.dumps(report, indent=2))
    _publish_tex_cache(tex_dir, shared_tex)
    shutil.rmtree(tex_dir, ignore_errors=True)
    return 0 if all_ok else 1


def _seed_tex_cache(shared: Path, private: Path) -> None:
    """Fill this process's tex dir from the shared cache, by hard link where possible.

    ManimCE's tex dir cannot be shared between concurrent renders. Loading a cached SVG writes and
    then deletes a scratch copy `<hash>_.svg` beside it, so two processes loading the same TeX
    collide (FileNotFoundError, or a ParseError on a half-written file). Compiling new TeX also
    deletes every non-SVG file in the dir, including another process's in-flight .dvi. Each render
    therefore works in a private dir and shares only finished SVGs.
    """
    for f in shared.iterdir():
        if _in_tex_cache(f):
            try:
                os.link(f, private / f.name)
            except OSError:  # another filesystem, or no hard links
                shutil.copy2(f, private / f.name)


def _in_tex_cache(f: Path) -> bool:
    """Whether a file of a tex dir belongs in the shared cache: a finished SVG, its .tex or its glyph sidecar.
    Not ManimCE's scratch copies (<hash>_.svg), nor sidecars of an earlier form (.fonts.json)."""
    return (f.suffix in (".svg", ".tex") or f.name.endswith(GLYPHS_SUFFIX)) and not f.stem.endswith("_")


def _publish_tex_cache(private: Path, shared: Path) -> None:
    """Add this render's new SVGs (with their .tex and .glyphs.json) to the shared cache, each atomically."""
    for f in private.iterdir():
        target = shared / f.name
        if not _in_tex_cache(f) or target.exists():
            continue
        tmp = shared / f".{f.name}.{os.getpid()}.tmp"
        try:
            shutil.copy2(f, tmp)
            os.replace(tmp, target)  # readers see the whole file or none of it
        except OSError:  # the cache is an optimisation: never fail a render over it
            tmp.unlink(missing_ok=True)


def _load_module(path: Path):
    name = "scene_" + "".join(c if c.isalnum() else "_" for c in path.stem)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def _scene_classes(module, scene_base) -> list[type]:
    classes = [obj for obj in vars(module).values()
               if inspect.isclass(obj) and issubclass(obj, scene_base) and obj.__module__ == module.__name__]
    return sorted(classes, key=lambda c: inspect.getsourcelines(c)[1])


def _call_site(frame, scene_file: Path) -> str:
    """Scene-file frames on the stack, outermost first: 'construct:212 > fade_caption:88'.

    Points a reader (or a coding agent) at the play or wait that produced a keyframe, including
    when it is called through a helper method.
    """
    sites = []
    while frame is not None:
        if _is_file(frame.f_code.co_filename, scene_file):
            sites.append(f"{frame.f_code.co_name}:{frame.f_lineno}")
        frame = frame.f_back
    return " > ".join(reversed(sites))


def _innermost_site(frame, scene_file: Path) -> str | None:
    """The scene-file line nearest the top of the stack: where a helper or construct made something."""
    while frame is not None:
        if _is_file(frame.f_code.co_filename, scene_file):
            return f"{frame.f_code.co_name}:{frame.f_lineno}"
        frame = frame.f_back
    return None


@functools.lru_cache(maxsize=None)
def _is_file(filename: str, path: Path) -> bool:
    return Path(filename).resolve() == path


def _scene_traceback(exc: BaseException, scene_file: Path) -> str:
    """The traceback, trimmed to start at the first frame inside the scene file."""
    frames = traceback.extract_tb(exc.__traceback__)
    first = next((i for i, f in enumerate(frames) if Path(f.filename).resolve() == scene_file), 0)
    lines = traceback.format_list(frames[first:]) + traceback.format_exception_only(type(exc), exc)
    return "".join(lines)[-6000:]


# --------------------------------------------------------------------------- layout


def _text_mobjects(scene):
    """Visible text-like mobjects, outermost first; never descends into a text mobject."""
    from manim import Matrix

    text_types = _text_types()
    seen, skip = set(), set()
    stack = list(reversed(list(dict.fromkeys(scene.mobjects + scene.foreground_mobjects))))
    while stack:
        mob = stack.pop()
        if id(mob) in seen or id(mob) in skip:
            continue
        seen.add(id(mob))
        if isinstance(mob, Matrix):  # brackets are MathTex that frame the entries by design
            skip.update(id(m) for m in mob.get_brackets().get_family())
        if isinstance(mob, text_types):
            if _is_visible(mob):
                yield mob
            continue
        stack.extend(reversed(mob.submobjects))


def _is_visible(mob) -> bool:
    from manim import ValueTracker, VMobject

    if mob.width < 1e-3 and mob.height < 1e-3:
        return False
    for m in mob.family_members_with_points():
        if isinstance(m, ValueTracker):  # a number held as a point: never drawn
            continue
        # Not hasattr(m, "get_fill_opacity"): Mobject.__getattr__ makes up a getter for any get_* name, so that
        # was true for every mobject and raised on the call for those without the attribute.
        if not isinstance(m, VMobject):  # an image or a point cloud: assume it shows
            return True
        if m.get_fill_opacity() > 0.01 or (m.get_stroke_opacity() > 0.01 and m.get_stroke_width() > 0):
            return True
    return False


def _text_box(mob) -> TextBox:
    x0, y0 = mob.get_critical_point((-1, -1, 0))[:2]
    x1, y1 = mob.get_critical_point((1, 1, 0))[:2]
    size = _font_size(mob)
    draws_as, pt, kind = _draws_as(mob, size)
    return TextBox(_describe(mob), float(x0), float(y0), float(x1), float(y1), size, draws_as,
                   type(mob).__name__, pt, _lone_number(mob), kind)


def _draws_as(mob, size: float | None) -> tuple[float | None, float | None, str | None]:
    """The font size at which Text would draw MOB as tall (see TEX_SCALE). For TeX that is the glyph smallest
    against the limit of its kind, with the size TeX set that glyph at and its kind (_glyph_kind). TeX glyphs
    are measured one by one (_glyph_size); where any is not known, the mobject's own font_size also counts, so
    the measure is never laxer than the mobject's size."""
    from manim import BackgroundRectangle, DecimalNumber, SingleStringMathTex

    if not isinstance(mob, (SingleStringMathTex, DecimalNumber)):
        return size, None, None
    sized, complete = [], True
    for g in mob.family_members_with_points():
        if getattr(g, "_rc_tex", None) == _RULE or isinstance(g, BackgroundRectangle):
            continue
        glyph = _glyph_size(g)
        if glyph is None:
            complete = False
        elif glyph is not _EXEMPT:
            sized.append(glyph)
    if not complete and size is not None:
        sized.append((round(size * TEX_SCALE, 1), None, None))
    return min(sized, key=lambda s: s[0] / _min_size(s[2])) if sized else (None, None, None)


def _min_size(kind: str | None) -> float:
    """The size, as Text draws it, that a glyph of KIND (_glyph_kind) must reach."""
    return MIN_SCRIPT_SIZE if kind == "script" else MIN_FONT_SIZE


_NUMBER = re.compile(r"[-+−]?((\d{1,3}(,\d{3})+|\d+)(\.\d*)?|\.\d+)(\^\\circ|°|%)?")


def _lone_number(mob) -> bool:
    """A number on its own: a DecimalNumber, or a text that is only a number, with a sign, a degree sign or a
    percent sign at most. Not a part of a formula (a SingleStringMathTex made by splitting a MathTex)."""
    from manim import DecimalNumber, SingleStringMathTex

    if isinstance(mob, DecimalNumber):
        return True
    return type(mob) is not SingleStringMathTex and _is_number_text(_shown_text(mob))


def _is_number_text(text: str) -> bool:
    """Whether TEXT, as written in Text or TeX, is only a number: 3, -0.5, 1,000, 90^{\\circ}, 50\\%, $12$."""
    return bool(_NUMBER.fullmatch(re.sub(r"[\s${}]|\\[,;:!]|\\(?=%)", "", text)))


def _strength(mob) -> float:
    """How much of text MOB is drawn in: the fill opacity of its glyphs, added up. It grows while the text fades
    in, is written (Write draws each glyph in outline first, which counts nothing, then fills it) or is added
    letter by letter, holds while the text is on screen, and shrinks while it fades out."""
    from manim import ValueTracker, VMobject

    return sum(m.get_fill_opacity() if isinstance(m, VMobject) else 1.0
               for m in mob.family_members_with_points() if not isinstance(m, ValueTracker))


def _formula_part(mob) -> bool:
    """A part of a formula on its own in the scene: a SingleStringMathTex that a MathTex or Tex was split into.
    A matching transform (TransformMatchingTex) takes both its formulas apart for as long as it plays, so a sample
    during one finds their parts, each with its own TeX, where a viewer sees a formula changing."""
    from manim import SingleStringMathTex

    return type(mob) is SingleStringMathTex


def _shown_text(mob) -> str:
    """What a viewer reads: a Text's string, a formula's TeX, a number as drawn."""
    for attr in ("original_text", "tex_string"):  # Text.text has its whitespace stripped
        value = getattr(mob, attr, None)
        if isinstance(value, str):
            return " ".join(value.split())[:TIMELINE_TEXT_CHARS]
    if hasattr(mob, "get_value"):
        places = getattr(mob, "num_decimal_places", None)
        return f"{mob.get_value():.{places}f}" if isinstance(places, int) else f"{mob.get_value():g}"
    return type(mob).__name__


def _describe(mob) -> str:
    for attr in ("original_text", "tex_string"):  # Text.text has its whitespace stripped
        value = getattr(mob, attr, None)
        if isinstance(value, str):
            value = " ".join(value.split())
            return f"{type(mob).__name__}({value[:40]!r})"
    if hasattr(mob, "get_value"):
        return f"{type(mob).__name__}({mob.get_value():g})"
    return type(mob).__name__


def _font_size(mob) -> float | None:
    if getattr(mob, "initial_height", 1) == 0:
        return None
    try:
        return round(float(mob.font_size) * _glyph_share(mob), 1)
    except (AttributeError, ZeroDivisionError):
        return None


def _glyph_share(mob) -> float:
    """The share of MOB's height that is its glyphs. ManimCE derives font_size from the mobject's height, and
    add_background_rectangle adds a padded rectangle as a submobject, so a label at 26 reads as 33 or more."""
    from manim import BackgroundRectangle

    glyphs = [s for s in mob.submobjects if not isinstance(s, BackgroundRectangle)]
    if len(glyphs) == len(mob.submobjects) or not glyphs or mob.height <= 0:
        return 1.0
    return (max(g.get_top()[1] for g in glyphs) - min(g.get_bottom()[1] for g in glyphs)) / mob.height


# --------------------------------------------------------------------------- TeX glyph sizes
#
# ManimCE scales a formula's SVG as a whole, so a glyph TeX set at 7 pt (a superscript, a \tfrac) draws at 0.7 of
# the formula's font_size. dvisvgm names each glyph g<font>-<code>, but not the font or its size; those are in the
# DVI, as is the box each glyph is set in. A glyph is tagged, as its mobject is made, with its SVG, its place in
# it, font index and code, its size per font_size point then, and its number of points. The tag survives copies
# and the split of a MathTex into parts; a Transform hands each member the tag of the shape it ends up holding
# (_retag). A tag whose glyph has since changed shape another way (become) is detected, mostly, by its point count
# or proportions, and that glyph is measured as unknown. The DVI is read when a glyph is first measured, and what
# it says is saved beside the SVG (<hash>.glyphs.json) for the shared TeX cache.

GLYPHS_SUFFIX = ".glyphs.json"  # the sidecar of an SVG
_USE = re.compile(r"<use\b[^>]*?href=['\"]#g(\d+)-(\d+)['\"]")  # a glyph in a dvisvgm SVG: font index and code


@dataclass(frozen=True)
class SvgGlyphs:
    """What the DVI says of the glyphs of one TeX SVG."""
    fonts: dict[int, tuple[str, float]]  # font index -> (font family, size in pt)
    uses: tuple[tuple[int, int], ...]    # (font index, code) of each glyph, in the SVG's order
    stacked: frozenset[int]              # the places, in that order, of the stacked glyphs (_dvi_chars)


_SVG_GLYPHS: dict[str, SvgGlyphs | None] = {}   # SVG path -> its glyphs, or None if they could not be read
_SVG_COMPILER: dict[str, tuple[str, str]] = {}  # SVG path -> (TeX compiler, output format)
_TEX_UNREAD: set[str] = set()                   # SVGs whose glyphs could not all be read
_EXEMPT = (float("inf"), None, None)            # a glyph small by design (SMALL_BY_DESIGN)
_RULE = "rule"  # the tag of a TeX member that is not a glyph: a fraction bar or the bar of a root
# DVI opcodes that only move or mark, and how many argument bytes each takes
_DVI_SKIP = {138: 0, 139: 44, 140: 0,
             **{op: op - 142 for op in range(143, 147)}, **{op: op - 147 for op in range(147, 152)},
             **{op: op - 152 for op in range(152, 157)}, **{op: op - 156 for op in range(157, 161)},
             **{op: op - 161 for op in range(161, 166)}, **{op: op - 166 for op in range(166, 171)}}
_KIND_WHY = {"script": "script size",
             "fraction": "a fraction or root at script size, such as a \\tfrac",
             "nested": "below script size, such as a script on a script",
             "sized": "a smaller TeX size, such as \\small"}


def _tag_glyphs(mob) -> None:
    """Tag each member of a TeX mobject just made (see above): a glyph with its place among the SVG's glyphs, its
    font and its size, a rule as _RULE."""
    svg = getattr(mob, "file_name", None)
    if svg is None or not mob.height > 0:  # an empty formula, such as \quad: no glyphs, and no font_size
        return
    size, template = float(mob.font_size), mob.tex_template
    key = str(svg)
    _SVG_COMPILER.setdefault(key, (template.tex_compiler, template.output_format))
    place = 0
    for g in mob.family_members_with_points():
        m = re.fullmatch(r"g(\d+)-(\d+)", str(getattr(getattr(g, "path_obj", None), "id", None)))
        if m is None:
            g._rc_tex = _RULE
            continue
        g._rc_tex = (key, place, int(m[1]), int(m[2]), g.width / size, g.height / size, len(g.points))
        place += 1


def _retag(transform) -> None:
    """After a Transform, give each member of its mobject the tag of the shape it holds now: its target's, or its
    own if the animation ended where it started (TransformFromCopy, a there-and-back rate function)."""
    import numpy as np

    for m, start, end in transform.get_all_families_zipped():
        tag = None
        for ref in (end, start):
            if ref.points.shape == m.points.shape and np.allclose(ref.points, m.points, atol=1e-6):
                tag = getattr(ref, "_rc_tex", None)
                break
        if isinstance(tag, tuple):
            tag = (*tag[:-1], len(m.points))
        if tag is not None or hasattr(m, "_rc_tex"):
            m._rc_tex = tag


def _glyph_size(g):
    """(the font size at which Text would draw glyph G as tall, the size TeX set it at, its kind), _EXEMPT for a
    glyph small by design, or None if not known: untagged, its SVG unreadable, or reshaped since it was tagged
    (given another glyph's points by become, or stretched or turned, so that its width and height no longer
    scale alike)."""
    tag = getattr(g, "_rc_tex", None)
    if not isinstance(tag, tuple):
        return None
    key, place, index, code, ref_w, ref_h, n_points = tag
    if len(g.points) != n_points:
        return None
    glyphs = _svg_glyphs(key)
    font = glyphs.fonts.get(index) if glyphs else None
    if font is None:
        return None
    family, pt = font
    if (family, code) in SMALL_BY_DESIGN:
        return _EXEMPT
    scales = [d / r for d, r in ((g.width, ref_w), (g.height, ref_h)) if r > 1e-6]
    if not scales or min(scales) <= 0 or max(scales) > 1.1 * min(scales):
        return None
    font_size = sum(scales) / len(scales)
    if glyphs.uses[place:place + 1] == ((index, code),):
        stacked = place in glyphs.stacked
    else:  # the mobject's glyphs are not in the SVG's order: held to the stricter limit, and counted as unread
        stacked = True
        _TEX_UNREAD.add(key)
    return round(float(font_size * pt / TEX_NORMAL_PT * TEX_SCALE), 1), pt, _glyph_kind(pt, stacked)


def _glyph_kind(pt: float, stacked: bool) -> str | None:
    """What a TeX glyph set at PT is, for the limit it is held to (_min_size) and the words of the warning:
      None        at the normal size or above;
      "sized"     at a smaller text size (\\small);
      "fraction"  at script size or below, and stacked (_dvi_chars): a \\tfrac, a \\frac in running text or a
                  matrix, a root in a script;
      "nested"    below script size: a script on a script;
      "script"    a plain sub- or superscript, the one kind held to MIN_SCRIPT_SIZE."""
    ratio = pt / TEX_NORMAL_PT
    if ratio >= 1:
        return None
    if ratio > SCRIPT_RATIO[1]:
        return "sized"
    if stacked:
        return "fraction"
    return "script" if ratio >= SCRIPT_RATIO[0] else "nested"


def _svg_glyphs(key: str) -> SvgGlyphs | None:
    """The fonts and stacking of the glyphs of one TeX SVG, or None if they cannot be read. From the sidecar if
    there is one; else from the DVI, kept from the compile (config.no_latex_cleanup) or made again from the .tex
    for an SVG that came from the cache. Read once per SVG; a failure is not retried."""
    if key in _SVG_GLYPHS:
        return _SVG_GLYPHS[key]
    _SVG_GLYPHS[key] = None
    svg = Path(key)
    side = svg.with_name(svg.stem + GLYPHS_SUFFIX)
    glyphs, tmp = None, None
    try:
        uses = tuple((int(index), int(code)) for index, code in _USE.findall(svg.read_text()))
        if side.exists():
            saved = json.loads(side.read_text())
            fonts = {int(k): (v[0], float(v[1])) for k, v in saved["fonts"].items()}
            glyphs = SvgGlyphs(fonts, uses, frozenset(int(place) for place in saved["stacked"]))
        else:
            dvi = svg.with_suffix(".dvi")
            compiler, fmt = _SVG_COMPILER.get(key, ("latex", ".dvi"))
            if not dvi.exists() and fmt == ".dvi" and svg.with_suffix(".tex").exists():
                from manim.utils.tex_file_writing import make_tex_compilation_command

                tmp = Path(tempfile.mkdtemp(prefix="render_check_dvi_"))
                command = make_tex_compilation_command(compiler, fmt, svg.with_suffix(".tex"), tmp)
                subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60, check=True)
                dvi = tmp / dvi.name
            read = _glyph_fonts(uses, dvi.read_bytes())
            if read is not None:
                fonts, stacked = read
                part = side.with_name(f".{side.name}.{os.getpid()}.tmp")
                part.write_text(json.dumps({"fonts": {str(k): list(v) for k, v in fonts.items()},
                                            "stacked": sorted(stacked)}))
                os.replace(part, side)
                glyphs = SvgGlyphs(fonts, uses, frozenset(stacked))
    except (OSError, ValueError, KeyError, IndexError, TypeError, AttributeError, subprocess.SubprocessError):
        glyphs = None
    finally:
        if tmp is not None:
            shutil.rmtree(tmp, ignore_errors=True)
    if glyphs is None:
        _TEX_UNREAD.add(key)
    _SVG_GLYPHS[key] = glyphs
    return glyphs


def _glyph_fonts(uses, dvi: bytes) -> tuple[dict[int, tuple[str, float]], set[int]] | None:
    """Pair the SVG's glyphs (USES: font index and code, in document order) with the characters the DVI typesets,
    in order: dvisvgm writes them so. A character with no glyph is skipped. Gives {font index: (font family, size
    in pt)} and the places in USES of the stacked glyphs, or None unless every font index meets a single DVI
    font."""
    chars, fonts, stacked, j = _dvi_chars(dvi), {}, set(), 0
    for place, (index, code) in enumerate(uses):
        while j < len(chars) and chars[j][2] != code:
            j += 1
        if j == len(chars):
            return None
        font = (re.sub(r"\d+$", "", chars[j][0]), round(chars[j][1], 2))
        if fonts.setdefault(index, font) != font:
            return None
        if chars[j][3]:
            stacked.add(place)
        j += 1
    return fonts, stacked


def _dvi_chars(data: bytes) -> list[tuple[str, float, int, bool]]:
    """(font name, size in pt, code, stacked) of every character a DVI file typesets, in order.

    A character is stacked if a box that holds it, at any depth, has a rule of its own and nothing at more than
    script size. TeX builds a fraction as one box of numerator, bar and denominator, and a root as one box of
    bar and radicand; each box is a push ... pop in the DVI. So the digits of a \\tfrac are stacked, and an index
    inside a display \\frac is not: its box also holds the full-size letters. ONE_SIZE_FONTS do not count as
    full size."""
    fonts: dict[int, tuple[str, float]] = {}
    chars: list[tuple[int, int, tuple[int, ...]]] = []  # font, code, the boxes it is in
    ruled: set[int] = set()                             # the boxes with a rule of their own
    boxes, n_boxes = [0], 1
    font, i, pt_per_unit = -1, 0, 1 / 65536

    def take(k: int) -> int:
        nonlocal i
        i += k
        return int.from_bytes(data[i - k:i], "big")

    while i < len(data):
        op = take(1)
        if op <= 127:
            chars.append((font, op, tuple(boxes)))
        elif 128 <= op <= 136 and op != 132:  # set1-4, put1-4
            chars.append((font, take(op - 127 if op <= 131 else op - 132), tuple(boxes)))
        elif op in (132, 137):  # a rule: height and width
            i += 8
            ruled.add(boxes[-1])
        elif op == 141:  # push: a box opens
            boxes.append(n_boxes)
            n_boxes += 1
        elif op == 142:  # pop: it closes
            boxes.pop()
        elif op in _DVI_SKIP:
            i += _DVI_SKIP[op]
        elif 171 <= op <= 234:
            font = op - 171
        elif 235 <= op <= 238:
            font = take(op - 234)
        elif 239 <= op <= 242:  # a special
            n = take(op - 238)
            i += n
        elif 243 <= op <= 246:  # a font definition
            k = take(op - 242)
            take(4)
            scaled = take(4)
            take(4)
            area, length = take(1), take(1)
            fonts[k] = (data[i + area:i + area + length].decode("latin-1"), scaled * pt_per_unit)
            i += area + length
        elif op == 247:  # preamble: the unit is num/den of 1e-7 m, a point is 3514.598e-7 m
            take(1)
            num, den, mag = take(4), take(4), take(4)
            pt_per_unit = num / den / 3514.598 * mag / 1000
            n = take(1)  # not i += take(1): that reads i before take moves it
            i += n
        elif op == 248:  # postamble: everything typeset is before it
            break
        else:
            raise ValueError(f"DVI opcode {op} at byte {i - 1}")
    full_size = set()  # the ruled boxes that hold a character above script size
    for f, _, inside in chars:
        name, pt = fonts[f]
        if pt > SCRIPT_RATIO[1] * TEX_NORMAL_PT and not name.startswith(ONE_SIZE_FONTS):
            full_size.update(ruled.intersection(inside))
    stacked = ruled - full_size
    return [(*fonts[f], code, not stacked.isdisjoint(inside)) for f, code, inside in chars]


def _frame_bounds(scene) -> list[float]:
    """[x0, y0, x1, y1] of what the camera sees, in scene units."""
    from manim import config

    camera = scene.renderer.camera
    frame = getattr(camera, "frame", None)
    if frame is not None:  # MovingCamera: the frame is a mobject that can pan and zoom
        cx, cy = frame.get_center()[:2]
        w, h = frame.width, frame.height
    else:  # Camera and ThreeDCamera: a fixed size around frame_center, which a ThreeDScene can move
        cx, cy = getattr(camera, "frame_center", (0.0, 0.0))[:2]
        w, h = config.frame_width, config.frame_height
        cached, pixels = getattr(camera, "get_cached_cairo_context", None), getattr(camera, "pixel_array", None)
        ctx = cached(pixels) if cached is not None and pixels is not None else None
        if ctx is not None:
            # Cairo keeps the transform it was made with at the first frame (only MovingCamera remakes it), so
            # a frame_center moved later shifts projected 3D objects but not text fixed in the frame
            m = ctx.get_matrix()
            cx, cy = (camera.pixel_width / 2 - m.x0) / m.xx, (m.y0 - camera.pixel_height / 2) / -m.yy
    return [float(cx - w / 2), float(cy - h / 2), float(cx + w / 2), float(cy + h / 2)]


def _check_layout(boxes: list[TextBox], bounds: list[float]) -> list[Finding]:
    fx0, fy0, fx1, fy1 = bounds
    tol = 0.02
    found = []
    small: dict[tuple[str, float | None, float], list[TextBox]] = {}
    for b in boxes:
        over = {"left": fx0 - b.x0, "bottom": fy0 - b.y0, "right": b.x1 - fx1, "top": b.y1 - fy1}
        past = [f"the {edge} edge by {d:.2f}" for edge, d in over.items() if d > tol]
        if past:
            found.append(Finding("text_offframe", ("text_offframe", b.desc),
                                 f"{b.desc} extends past {' and '.join(past)} (frame is "
                                 f"{fx1 - fx0:.1f} x {fy1 - fy0:.1f} units)", [b]))
        if b.draws_as is not None and b.draws_as < (MIN_NUMBER_SIZE if b.lone_number else _min_size(b.kind)):
            small.setdefault((b.cls, b.font_size, b.draws_as, b.kind), []).append(b)
    found += [_tiny_text(cls, size, group) for (cls, size, *_), group in small.items()]
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            iw = min(a.x1, b.x1) - max(a.x0, b.x0)
            ih = min(a.y1, b.y1) - max(a.y0, b.y0)
            if iw <= 0 or ih <= 0:
                continue
            frac = iw * ih / max(min(a.area, b.area), 1e-9)
            if frac >= OVERLAP_FRACTION:
                pair = tuple(sorted((a.desc, b.desc)))
                cx = (max(a.x0, b.x0) + min(a.x1, b.x1)) / 2
                cy = (max(a.y0, b.y0) + min(a.y1, b.y1)) / 2
                found.append(Finding("text_overlap", ("text_overlap",) + pair,
                                     f"{pair[0]} overlaps {pair[1]} ({frac:.0%} of the smaller box, "
                                     f"around x={cx:.1f}, y={cy:.1f})", [a, b]))
    return found


def _tiny_text(cls: str, size: float | None, group: list[TextBox]) -> Finding:
    """One warning for all the text of one class at one size that draws as small, and for TeX of one kind of
    small glyph: a row of small tick labels is one fault. Its score is the count, so the detail kept is the
    keyframe with the most of them."""
    n, draws_as, pt, kind = len(group), group[0].draws_as, group[0].pt, group[0].kind
    if all(b.lone_number for b in group):
        limit = f"< {MIN_NUMBER_SIZE}, for a number on its own"
    elif kind == "script":
        limit = f"< {MIN_SCRIPT_SIZE}, for a sub- or superscript"
    else:
        limit = f"< {MIN_FONT_SIZE}"
    if kind is not None:
        like = (f"; {'its' if n == 1 else 'their'} glyphs that TeX set at {pt:g} pt of {TEX_NORMAL_PT} "
                f"({_KIND_WHY[kind]}) draw like Text at {draws_as}")
    else:
        like = "" if draws_as == size else f", which draw{'s' if n == 1 else ''} like Text at {draws_as}"
    if n == 1:
        detail = f"{group[0].desc} has font size {size}{like} ({limit})"
    else:
        names = ", ".join(b.desc for b in group[:3]) + (", ..." if n > 3 else "")
        detail = f"{n} {cls} mobjects have font size {size}{like} ({limit}): {names}"
    return Finding("tiny_text", ("tiny_text", cls, size, draws_as, kind), detail, group, score=n)


def _box_json(b: TextBox) -> dict:
    return {"desc": b.desc, "box": [round(v, 3) for v in (b.x0, b.y0, b.x1, b.y1)]}


# --------------------------------------------------------------------------- geometry beyond text boxes


@dataclass
class TextGeom:
    box: TextBox
    site: str | None
    # the rest is filled in at keyframes only, where crossings are checked
    glyphs: object = None              # (g, 4) array: one box per glyph outline
    backing: tuple | None = None       # its BackgroundRectangle, if opaque enough to hide what is under it
    backing_order: int = -1
    order: int = 0                     # draw-order index of its first glyph

    @property
    def name(self) -> str:
        return _with_site(self.box.desc, self.site)


@dataclass
class EdgeGeom:
    """A drawn leaf mobject that is not text: its stroke, or the outline of its fill."""

    desc: str
    points: object
    box: tuple
    order: int
    grid: bool                 # part of a NumberPlane
    long_line: bool            # a straight line that runs off the frame, as an infinite line does
    _segs: object = None

    @property
    def segs(self):
        if self._segs is None:
            self._segs = lc.bezier_segments(self.points)
        return self._segs


@dataclass
class ShapeGeom:
    desc: str
    box: tuple                 # union of the boxes of its visible, non-background leaves


@dataclass
class PlaneGeom:
    id: int
    desc: str
    uncovered: float           # share of the frame its grid does not reach
    partial: bool              # mid-way through Create / Uncreate, so only part of the grid exists


@dataclass
class Geometry:
    texts: list[TextGeom]
    edges: list[EdgeGeom]
    shapes: list[ShapeGeom]
    planes: list[PlaneGeom]


@functools.lru_cache(maxsize=None)
def _text_types() -> tuple:
    from manim import DecimalNumber, MarkupText, SingleStringMathTex, Text

    return (Text, MarkupText, SingleStringMathTex, DecimalNumber)


@functools.lru_cache(maxsize=None)
def _generic_types() -> tuple[tuple, type]:
    """Containers too generic to name in a finding, and arrow tips, which are named by their arrow."""
    from manim import Group, Mobject, VDict, VGroup, VMobject
    from manim.mobject.geometry.tips import ArrowTip
    from manim.mobject.svg.svg_mobject import VMobjectFromSVGPath

    return (Mobject, VMobject, VGroup, Group, VDict, VMobjectFromSVGPath), ArrowTip


def _geometry(scene, bounds: list[float], keyframe: bool) -> Geometry:
    """Texts, edges, shapes and planes as the camera draws them now.

    Draw order and glyph boxes, which only the crossing checks use, are worked out at keyframes
    only; between keyframes, whether a plane is being drawn or undrawn is.
    """
    import numpy as np
    from manim import BackgroundRectangle, NumberPlane, VMobject, config
    from manim.utils.family import extract_mobject_family_members
    from manim.utils.iterables import list_update

    top = list_update(scene.mobjects, scene.foreground_mobjects)
    order: dict[int, int] = {}
    if keyframe:
        drawn = extract_mobject_family_members(top, use_z_index=scene.renderer.camera.use_z_index,
                                               only_those_with_points=True)
        for i, m in enumerate(drawn):
            order.setdefault(id(m), i)
    last = len(order)
    partial = set() if keyframe else _animated_ids(scene)[1]

    texts = []
    for mob in _text_mobjects(scene):
        leaves = mob.family_members_with_points()
        glyphs = [m for m in leaves if not isinstance(m, BackgroundRectangle)]
        if not glyphs:
            continue
        text = TextGeom(box=_text_box(mob), site=getattr(mob, "_rc_site", None))
        if keyframe:
            backing = next((m for m in leaves if isinstance(m, BackgroundRectangle) and m.get_fill_opacity() >= 0.5),
                           None)
            text.glyphs = np.array([lc.points_box(m.points) for m in glyphs])
            if backing is not None:
                text.backing, text.backing_order = lc.points_box(backing.points), order.get(id(backing), last)
            text.order = min(order.get(id(m), last) for m in glyphs)
        texts.append(text)

    generic, tip_type = _generic_types()
    background_rgb = np.array(config.background_color.to_rgb())
    edges, shapes, planes = [], {}, {}
    seen: set[int] = set()
    stack = [(m, None, None) for m in reversed(top)]
    while stack:
        mob, owner, plane = stack.pop()
        if id(mob) in seen or isinstance(mob, _text_types()):  # text is checked as text, never as an edge
            continue
        seen.add(id(mob))
        if owner is None and not (type(mob) in generic or isinstance(mob, tip_type)):
            owner = mob  # the outermost mobject with a meaningful class names everything inside it
        if plane is None and isinstance(mob, NumberPlane):
            plane = mob
            planes[id(mob)] = (mob, [])
        stack.extend((s, owner, plane) for s in reversed(mob.submobjects))
        if not isinstance(mob, VMobject) or len(mob.points) < 4:
            continue
        stroke = mob.get_stroke_width() > 0 and mob.get_stroke_opacity() > VISIBLE_OPACITY
        fill = (mob.get_fill_opacity() > VISIBLE_OPACITY and not isinstance(mob, BackgroundRectangle)
                and np.abs(np.array(mob.get_fill_color().to_rgb()) - background_rgb).max() > 0.08)
        if not (stroke or fill):
            continue
        box = lc.points_box(mob.points)
        if plane is not None:
            planes[id(plane)][1].append(mob.points)
        runs_off = max(lc.overflow(box, bounds).values()) > SHAPE_FRAME_TOL
        long_line = runs_off and lc.is_straight(mob.points)
        background = plane is not None or long_line
        named = owner if owner is not None else mob
        desc = _with_site(type(named).__name__, getattr(named, "_rc_site", None) or getattr(mob, "_rc_site", None))
        if keyframe:
            edges.append(EdgeGeom(desc, mob.points, box, order.get(id(mob), last), plane is not None, long_line))
        if not background:
            prev = shapes.get(desc)
            shapes[desc] = ShapeGeom(desc, box if prev is None else _union(prev.box, box))

    plane_geoms = []
    for pid, (p, pts) in planes.items():
        if pts:
            hull = lc.convex_hull(np.concatenate(pts))
            plane_geoms.append(PlaneGeom(pid, _with_site(type(p).__name__, getattr(p, "_rc_site", None)),
                                         lc.uncovered_fraction(hull, bounds),
                                         any(id(m) in partial for m in p.get_family())))
    return Geometry(texts, edges, list(shapes.values()), plane_geoms)


def _stroke_text(texts: list[TextGeom], edges: list[EdgeGeom]) -> list[Finding]:
    """Edges crossing text glyphs, and content hidden under a text's background box.

    An edge drawn after a text is visible over its glyphs, whatever is behind them: that includes a
    background grid drawn over a caption. An edge drawn before a text is covered by the text's
    background box if it has one, and that is only a defect if the edge is content rather than a
    background grid or a long line. Without a box, content under the glyphs shows through them;
    of the background, only a NumberPlane's grid is let through, since its lines are faint by
    convention.
    """
    import numpy as np

    acc: dict[tuple, dict] = {}
    for t in texts:
        region = t.backing or (t.box.x0, t.box.y0, t.box.x1, t.box.y1)
        for e in edges:
            if not lc.boxes_overlap(e.box, region):
                continue
            above = e.order > t.order
            hides = not above and t.backing is not None and t.backing_order > e.order
            if (hides and (e.grid or e.long_line)) or (not above and not hides and e.grid):
                continue
            segs = e.segs
            lo, hi = segs.min(axis=1), segs.max(axis=1)
            near = (hi[:, 0] >= region[0]) & (lo[:, 0] <= region[2]) & (hi[:, 1] >= region[1]) & (lo[:, 1] <= region[3])
            segs = segs[near]
            if not len(segs):
                continue
            if hides:
                boxes, mode, need = np.array([t.backing]), "hides", MIN_HIDDEN
            else:
                boxes, mode, need = t.glyphs, ("over" if above else "through"), MIN_CROSSING
            lengths = lc.clipped_lengths(segs, boxes)
            inside = lengths.max(axis=1)
            a = acc.setdefault(("stroke_text", t.box.desc, e.desc, mode),
                               {"t": t, "e": e, "mode": mode, "need": need, "len": 0.0, "best": (0.0, None)})
            a["len"] += float(inside.sum())
            i = int(inside.argmax())
            if inside[i] > a["best"][0]:  # where to look: the longest single crossing, not a centroid of several
                j = int(lengths[i].argmax())
                a["best"] = (float(inside[i]), lc.clipped_midpoints(segs[i:i + 1], boxes[j:j + 1])[0, 0])
    found = []
    for key, a in acc.items():
        length = a["len"]
        if length < a["need"]:
            continue
        x, y = a["best"][1]
        t, e, where = a["t"], a["e"], f"around x={x:.1f}, y={y:.1f}"
        if a["mode"] == "over":
            detail = (f"{e.desc} is drawn over {t.name}, crossing its glyphs for {length:.2f} units {where}: "
                      "it comes later in the draw order")
        elif a["mode"] == "through":
            detail = f"{e.desc} runs through {t.name} for {length:.2f} units {where} (the text has no background box)"
        else:
            detail = f"the background box of {t.name} hides {length:.2f} units of {e.desc} {where}"
        found.append(Finding("stroke_text", key, detail, [t.box], score=length))
    return found


def _ink_box(t: TextGeom) -> TextBox:
    """The box of a text's glyphs alone. A background box is the colour of the background, so it
    does not separate or join lines of text."""
    g = t.glyphs
    return TextBox(t.box.desc, float(g[:, 0].min()), float(g[:, 1].min()), float(g[:, 2].max()), float(g[:, 3].max()),
                   t.box.font_size)


def _text_gaps(boxes: list[TextBox]) -> list[Finding]:
    """Text boxes that face each other with almost no gap; real overlaps are text_overlap's."""
    found = []
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            ab, bb = (a.x0, a.y0, a.x1, a.y1), (b.x0, b.y0, b.x1, b.y1)
            gap, shared = lc.box_gap(ab, bb)
            if gap >= MIN_TEXT_GAP or shared <= 0:
                continue
            need = MIN_SHARED_EDGE
            if gap < 0:  # only boxes that intersect: the parts of one MathTex sit this close by design
                need = min(MIN_SHARED_EDGE, SHARED_EDGE_FRACTION * lc.facing_span(ab, bb))
            if shared < need:
                continue
            if gap < 0:
                iw, ih = min(a.x1, b.x1) - max(a.x0, b.x0), min(a.y1, b.y1) - max(a.y0, b.y0)
                if iw * ih / max(min(a.area, b.area), 1e-9) >= OVERLAP_FRACTION:
                    continue
            pair = tuple(sorted((a.desc, b.desc)))
            how = f"overlap by {-gap:.2f}" if gap < -1e-3 else "touch" if gap < 1e-3 else f"are only {gap:.2f} apart"
            found.append(Finding("text_gap", ("text_gap",) + pair,
                                 f"{pair[0]} and {pair[1]} {how} along {shared:.2f} units of facing edge "
                                 f"(minimum gap {MIN_TEXT_GAP}): they read as one block", [a, b],
                                 score=MIN_TEXT_GAP - gap))
    return found


def _shape_offframe(shapes: list[ShapeGeom], bounds: list[float]) -> list[Finding]:
    fx0, fy0, fx1, fy1 = bounds
    found = []
    for s in shapes:
        x0, y0, x1, y1 = s.box
        if x1 - x0 >= fx1 - fx0 - SHAPE_FRAME_TOL and y1 - y0 >= fy1 - fy0 - SHAPE_FRAME_TOL:
            continue  # a backdrop the size of the frame
        past = {edge: d for edge, d in lc.overflow(s.box, bounds).items() if d > SHAPE_FRAME_TOL}
        if not past:
            continue
        if x0 >= fx1 or x1 <= fx0 or y0 >= fy1 or y1 <= fy0:
            detail = f"{s.desc} is entirely outside the frame"
        else:
            detail = f"{s.desc} extends past " + " and ".join(f"the {edge} edge by {d:.2f}" for edge, d in past.items())
        found.append(Finding("shape_offframe", ("shape_offframe", s.desc), detail,
                             [TextBox(s.desc, x0, y0, x1, y1, None)], score=max(past.values())))
    return found


def _offframe(geo: Geometry, bounds: list[float]) -> dict[tuple, Finding | None]:
    """Every shape and text by finding key, with its off-frame finding now, or None if it is inside the frame.

    Texts with the same description share a key, as in text_offframe; so do shapes made on one line.
    """
    out: dict[tuple, Finding | None] = {("shape_offframe", s.desc): None for s in geo.shapes}
    for f in _shape_offframe(geo.shapes, bounds):
        out[f.key] = f
    boxes = [t.box for t in geo.texts]
    out.update({("text_offframe", b.desc): None for b in boxes})
    for f in _check_layout(boxes, bounds):
        if f.kind == "text_offframe":
            b = f.boxes[0]
            f.score = max(lc.overflow((b.x0, b.y0, b.x1, b.y1), bounds).values())
            out[f.key] = f
    return out


def _plane_gaps(planes: list[PlaneGeom], filling: set[int]) -> list[Finding]:
    """Planes that filled the frame at some keyframe and no longer do. A small local plane never filled it."""
    return [Finding("plane_gap", ("plane_gap", p.desc),
                    f"{p.desc} filled the frame, but now leaves {p.uncovered:.0%} of it without grid lines "
                    "(empty corners or bands)", [], score=p.uncovered)
            for p in planes if p.id in filling and p.uncovered > PLANE_UNCOVERED]


def _animated_ids(scene) -> tuple[set[int], set[int]]:
    """ids of every mobject the running play animates, and of those being drawn or undrawn (Create, ...)."""
    from manim import ShowPartial

    animated, partial = set(), set()
    for anim in _flat_animations(getattr(scene, "animations", None) or []):
        ids = {id(m) for m in anim.mobject.get_family()}
        animated |= ids
        if isinstance(anim, ShowPartial):
            partial |= ids
    return animated, partial


def _flat_animations(anims):
    for a in anims:
        yield a
        yield from _flat_animations(getattr(a, "animations", None) or [])


def _positions(scene) -> dict[int, tuple]:
    """Centre and visibility of each top-level mobject, keyed by id; holds a reference so ids stay unique."""
    import numpy as np
    from manim import ValueTracker
    from manim.utils.iterables import list_update

    out = {}
    for m in list_update(scene.mobjects, scene.foreground_mobjects):
        if isinstance(m, ValueTracker):  # its 'position' is its value
            continue
        # A tracker inside a group, such as the Group(tracker, b) an AnimationGroup holds during a play, is skipped
        # too: its point is its value, and counting it would move the group's centre whenever the value changes.
        pts = [f.points for f in m.family_members_with_points() if not isinstance(f, ValueTracker)]
        if not pts:
            continue
        flat = np.concatenate(pts)[:, :2]
        out[id(m)] = (m, (flat.min(axis=0) + flat.max(axis=0)) / 2, _is_visible(m))
    return out


def _jumps(before: dict, after: dict, exclude: set[int]) -> list[tuple[object, float]]:
    import numpy as np

    moved = []
    for key in before.keys() & after.keys():
        _, c0, visible0 = before[key]
        mob, c1, visible1 = after[key]
        if not (visible0 and visible1) or (exclude and any(id(m) in exclude for m in mob.get_family())):
            continue
        dist = float(np.hypot(*(c1 - c0)))
        if dist >= JUMP_UNITS:
            moved.append((mob, dist))
    return sorted(moved, key=lambda md: (-round(md[1], 3), _describe_mob(md[0])))  # ties in a stable order


def _jump_finding(moved: list[tuple[object, float]], when: str, at: str) -> Finding:
    names = ", ".join(f"{_describe_mob(m)} by {d:.2f} units" for m, d in moved[:3])
    if len(moved) > 3:
        names += f" and {len(moved) - 3} more"
    if when == "before":
        what = "moved between the previous play and this one, with no animation"
    else:
        what = "jumped on the first frame of this play without being animated (an updater moved them)"
    return Finding("jump", ("jump", at, when), f"{what}: {names}", [], score=moved[0][1])


def _describe_mob(mob) -> str:
    desc = _describe(mob) if isinstance(mob, _text_types()) else type(mob).__name__
    return _with_site(desc, getattr(mob, "_rc_site", None))


def _with_site(desc: str, site: str | None) -> str:
    return f"{desc} (made at {site})" if site else desc


def _union(a: tuple, b: tuple) -> tuple:
    return min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])


# --------------------------------------------------------------------------- images


def _current_frame(scene):
    """The fully drawn current frame, without writing anything to the movie."""
    renderer = scene.renderer
    static = renderer.static_image
    renderer.static_image = None
    renderer.update_frame(scene)
    renderer.static_image = static
    return renderer.get_frame()


def _changed_fraction(a, b) -> float:
    import numpy as np

    if a.shape != b.shape:
        return 1.0
    changed = np.abs(a.astype(np.int16) - b.astype(np.int16)).max(axis=-1) > CHANGED_PIXEL_DELTA
    return float(changed.mean())


def _contact_sheet(keyframes: list[dict], scene_out: Path) -> None:
    from PIL import Image, ImageDraw, ImageFont

    first = Image.open(scene_out / keyframes[0]["file"])
    scale = THUMB_WIDTH / first.width
    tw, th = THUMB_WIDTH, round(first.height * scale)
    label_h = 22
    rows = -(-len(keyframes) // SHEET_COLUMNS)
    sheet = Image.new("RGB", (SHEET_COLUMNS * (tw + 6) + 6, rows * (th + label_h + 6) + 6), (40, 40, 40))
    font = ImageFont.load_default(size=15)
    for i, kf in enumerate(keyframes):
        thumb = Image.open(scene_out / kf["file"]).convert("RGB").resize((tw, th))
        draw = ImageDraw.Draw(thumb)
        fx0, fy0, fx1, fy1 = kf["bounds"]
        sx, sy = tw / (fx1 - fx0), th / (fy1 - fy0)  # scene units -> thumbnail pixels
        for item in kf["boxes"]:
            bx0, by0, bx1, by1 = item["box"]
            draw.rectangle([(bx0 - fx0) * sx, (fy1 - by1) * sy, (bx1 - fx0) * sx, (fy1 - by0) * sy],
                           outline=(255, 40, 40), width=2)
        col, row = i % SHEET_COLUMNS, i // SHEET_COLUMNS
        ox, oy = 6 + col * (tw + 6), 6 + row * (th + label_h + 6)
        sheet.paste(thumb, (ox, oy))
        label = f"#{i + 1}  t={kf['t']:.1f}s"
        if kf["findings"]:
            label += "  " + ", ".join(sorted(set(kf["findings"])))
        ImageDraw.Draw(sheet).text((ox + 2, oy + th + 3), label,
                                   fill=(255, 90, 90) if kf["findings"] else (220, 220, 220), font=font)
    sheet.save(scene_out / "contact_sheet.png")


if __name__ == "__main__":
    sys.exit(main())
