"""One scene per way to fail, plus a good one. Each is rendered for real except in the code and judge tests."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import promptset  # noqa: E402
import verify  # noqa: E402

ITEM = next(i for i in promptset.load() if i["id"] == "determinant-transform")
SCENE = "from manim import *\nclass A({base}):\n    def construct(self):\n{body}"
CAPTIONS = '''
        for s in ["Take the unit square.", "Apply the matrix.", "Its area grows.", "The determinant is 11"]:
            t = Text(s); self.play(Write(t)); self.wait(1.5); self.remove(t)
'''
GOOD = '''
        plane = NumberPlane(x_range=[-1, 8], y_range=[-1, 6], x_length=7.2, y_length=5.6).shift(LEFT * 2.5)
        def quad(m):
            pts = [(0, 0), (1, 0), (1, 1), (0, 1)]
            return Polygon(*[plane.c2p(m[0][0]*x + m[0][1]*y, m[1][0]*x + m[1][1]*y) for x, y in pts],
                           color=YELLOW, fill_opacity=0.5)
        square, area = quad([[1, 0], [0, 1]]), Text("area 1").to_edge(RIGHT).shift(UP * 2)
        self.play(Create(plane)); self.play(Create(square), Write(area)); self.wait(1.5)
        self.play(Transform(square, quad([[3, 1], [1, 4]])), run_time=3)
        self.play(FadeOut(area)); self.play(Write(Text("3 · 4 − 1 · 1 = 11").scale(0.8).to_edge(RIGHT))); self.wait(3)
'''


def run(tmp_path, body, base="Scene", **kw):
    r = verify.verify(SCENE.format(base=base, body=body), ITEM, tmp_path, **kw)
    return r, {k: c["status"] for k, c in r["checks"].items()}


def test_good_scene_is_unknown_until_judged(tmp_path):
    r, status = run(tmp_path, GOOD)
    assert status.pop("judge") == "unknown" and set(status.values()) == {"pass"}, r
    assert r["verdict"] == "unknown" and r["score"] == 1.0


@pytest.mark.parametrize("name,body,base,failed", [
    ("text only", CAPTIONS, "Scene", "content"),
    ("faint drawing", "        self.add(Square(stroke_opacity=0.02).scale(2))" + CAPTIONS, "Scene", "content"),
    ("static", "        self.add(Circle(), Text('11').shift(UP * 3)); self.wait(10)\n", "Scene", "content"),
    ("wrong value", GOOD.replace("= 11", "= 13"), "Scene", "claims"),
    ("answer missing", GOOD.replace(" = 11", ""), "Scene", "answers"),
    ("cut off", GOOD.replace("scale(0.8).to_edge(RIGHT)", "shift(RIGHT * 6)"), "Scene", "layout"),
    ("3D to skip the layout check", GOOD, "ThreeDScene", "layout"),
    ("crash", "        self.play(ShowCreation(Circle()))\n", "Scene", "render"),
])
def test_bad_scene_fails_the_right_check(tmp_path, name, body, base, failed):
    r, status = run(tmp_path, body, base)
    assert r["verdict"] == "fail" and status[failed] == "fail", (name, r)
    if failed in ("content", "render"):
        assert r["score"] == 0


def test_out_dir_can_be_reused_for_a_renamed_scene(tmp_path):
    for name in ("First", "Second"):
        code = SCENE.format(base="Scene", body="        self.play(Create(Circle()))\n").replace("class A", f"class {name}")
        r = verify.verify(code, ITEM, tmp_path)
        assert r["checks"]["render"]["status"] == "pass", r


@pytest.mark.parametrize("line", [
    "import os", "from subprocess import run", "Scene.play = lambda *a, **k: None", "open('report.json', 'w')",
    "().__class__.__bases__", "from . import render_check", "class B(Scene): pass", "def ("])
def test_code_check_refuses(line):
    assert verify.check_code(f"{line}\n" + SCENE.format(base="Scene", body="        pass"))[0] == "fail"


def grade(tmp_path, monkeypatch, reply):
    """check_judge on a stand-in report, with a scripted model."""
    import agent
    (tmp_path / "k.png").write_bytes(b"png")
    seen = {}

    def llm(msgs, system, model):
        seen["msgs"] = msgs
        return SimpleNamespace(content=[SimpleNamespace(type="text", text=reply)])
    monkeypatch.setattr(agent, "llm", llm)
    report = {"keyframes": [{"t": 1.0, "file": "k.png"}], "text_timeline": [{"text": "hi", "seen": [[1.0, 1.0]]}]}
    return *verify.check_judge(report, tmp_path, ITEM), seen["msgs"]


def judge_reply(met, errors=()):
    return "```json\n" + json.dumps({"rubric": [{"met": m, "why": ""} for m in met], "errors": list(errors)}) + "\n```"


@pytest.mark.parametrize("reply,status,share", [
    (judge_reply([True, True]), "pass", 1), (judge_reply([True, False]), "fail", 0.5),
    (judge_reply([True, True], ["says 2 + 2 = 5"]), "fail", 0.5),
    (judge_reply([True]), "unknown", None), ("Looks great!", "unknown", None), ("{}", "unknown", None)])
def test_judge_reply_is_read_strictly(tmp_path, monkeypatch, reply, status, share):
    (got, _), got_share, msgs = grade(tmp_path, monkeypatch, reply)
    assert (got, got_share) == (status, share)
    assert ITEM["prompt"] in msgs[0]["content"][0]["text"]
    assert "class A" not in str(msgs)  # the judge sees the video, never the code
