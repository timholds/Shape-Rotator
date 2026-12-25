"""Tests for evals/compare_strip.py, on small synthetic videos (no manim)."""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))
import compare_strip  # noqa: E402

FPS, W, H = 15, 160, 96


def square_at(x: int, y: int) -> np.ndarray:
    frame = np.zeros((H, W, 3), np.uint8)
    frame[y:y + 20, x:x + 20] = 255
    return frame


def write_video(path: Path, frames: list[np.ndarray]) -> Path:
    import av

    with av.open(str(path), "w") as container:
        stream = container.add_stream("mpeg4", rate=FPS)
        stream.width, stream.height, stream.pix_fmt = W, H, "yuv420p"
        stream.options = {"qscale": "2"}
        for frame in frames:
            for packet in stream.encode(av.VideoFrame.from_ndarray(frame, format="rgb24")):
                container.mux(packet)
        for packet in stream.encode():
            container.mux(packet)
    return path


def test_differs_ignores_noise_and_catches_a_move():
    a = square_at(10, 10)
    noisy = np.clip(a.astype(int) + np.random.default_rng(0).integers(-15, 16, a.shape), 0, 255)
    assert not compare_strip.differs(a, noisy)
    assert compare_strip.differs(a, square_at(14, 10))


def test_keeps_only_the_rows_where_a_version_differs(tmp_path):
    still = [square_at(10, 10)] * (3 * FPS)
    moved = still[:FPS] + [square_at(100, 50)] * FPS + still[2 * FPS:]
    ref = write_video(tmp_path / "ref.mp4", still)
    x = write_video(tmp_path / "x.mp4", moved)
    y = write_video(tmp_path / "y.mp4", still)

    result = compare_strip.compare(ref, {"X": x, "Y": y}, tmp_path / "out", fps=1, width=80)

    assert result["segments"] == {"X": [[1.0, 1.0]], "Y": []}
    assert result["pages"] == ["page_01.png"]
    assert (tmp_path / "out" / "segments.json").exists()


def test_a_version_that_runs_longer_differs_from_the_end_of_the_reference(tmp_path):
    still = [square_at(10, 10)] * (2 * FPS)
    ref = write_video(tmp_path / "ref.mp4", still)
    longer = write_video(tmp_path / "longer.mp4", still + still)

    result = compare_strip.compare(ref, {"X": longer}, tmp_path / "out", fps=1, width=80)

    assert result["segments"]["X"] == [[2.0, 3.0]]
