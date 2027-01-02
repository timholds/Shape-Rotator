"""Tests for evals/blind_packet.py (no rendering: the videos are stand-in files)."""

import hashlib
import json
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent.parent))
import blind_packet  # noqa: E402

ARMS = ["baseline", "report", "report_sheet"]


def fake_run(root: Path, prompts: list[str]) -> Path:
    for prompt in prompts:
        for arm in ARMS:
            video = root / prompt / arm / "render" / "Scene" / "Scene.mp4"
            video.parent.mkdir(parents=True)
            video.write_text(f"{prompt}/{arm}")  # content identifies the arm
    (root / "notes").mkdir()  # not a prompt: must be skipped
    return root


def test_every_arm_appears_once_per_prompt_under_its_label(tmp_path):
    run = fake_run(tmp_path, ["cholesky_psd", "mse_vs_mae"])
    key = blind_packet.build(run, ARMS, seed=3)
    assert set(key) == {"cholesky_psd", "mse_vs_mae"}
    for prompt, labels in key.items():
        assert sorted(labels.values()) == sorted(ARMS) and sorted(labels) == ["X", "Y", "Z"]
        for label, arm in labels.items():
            assert (run / "blind" / prompt / f"{label}.mp4").read_text() == f"{prompt}/{arm}"


def test_same_seed_same_labels_and_key_hash_matches(tmp_path):
    a = blind_packet.build(fake_run(tmp_path / "a", ["mse_vs_mae"]), ARMS, seed=7)
    b = blind_packet.build(fake_run(tmp_path / "b", ["mse_vs_mae"]), ARMS, seed=7)
    assert a == b
    blind = tmp_path / "a" / "blind"
    digest = hashlib.sha256((blind / "key.json").read_bytes()).hexdigest()
    assert (blind / "key.sha256").read_text().split()[0] == digest
    assert json.loads((blind / "key.json").read_text()) == a


def test_grade_sheet_parses_with_one_slot_per_rubric_item(tmp_path):
    blind_packet.build(fake_run(tmp_path, ["diagonalizable"]), ARMS)
    sheet = yaml.safe_load((tmp_path / "blind" / "grades.yaml").read_text())
    entry = sheet["diagonalizable"]
    bench = yaml.safe_load(blind_packet.BENCHMARK.read_text())["prompts"]
    rubric = next(p["rubric"] for p in bench if p["id"] == "diagonalizable")
    assert entry["rubric_items"] == rubric
    assert all(v["rubric"] == [None] * len(rubric) and v["layout"] is None for v in entry["videos"].values())
    assert entry["ranking"] == []
