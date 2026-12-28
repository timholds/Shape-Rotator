"""Run the generation loop over evals/benchmark.yaml.

    python evals/run.py                 # every entry
    python evals/run.py cholesky_psd    # selected ids

Writes evals/runs/<timestamp>/<id>/ (each turn's scene.py and video) plus summary.jsonl,
then prints one line per prompt. Rubric scoring is done by looking at the videos for now.
"""
import json
import sys
import time
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from agent import MODEL, USAGE, make_video, problems, to_jsonable  # noqa: E402


def main(ids: list[str]) -> None:
    bench = yaml.safe_load((ROOT / "evals/benchmark.yaml").read_text())["prompts"]
    out = ROOT / "evals/runs" / time.strftime("%Y%m%d-%H%M%S")
    for item in bench:
        if item.get("skip") or (ids and item["id"] not in ids):
            continue
        prompt = item.get("prompt") or (ROOT / item["prompt_file"]).read_text()
        start, error, best, msgs = time.time(), None, None, []
        USAGE.clear()
        try:
            best, msgs = make_video(prompt, out / item["id"])
        except Exception as e:  # one failing prompt shouldn't stop the run
            error = repr(e)
        result = {
            "id": item["id"], "model": MODEL, "rendered": best is not None,
            "turns": sum(m["role"] == "assistant" for m in msgs),
            "render_errors": sum(isinstance(m["content"], str) and m["content"].startswith("Render failed")
                                 for m in msgs),
            "video": str(best.video.relative_to(ROOT)) if best else None,
            "final_checks": problems(best) if best else None,
            "seconds": round(time.time() - start, 1), "error": error,
            "tokens": {"input": sum(u["input"] for u in USAGE), "output": sum(u["output"] for u in USAGE),
                       "per_turn": list(USAGE)},
        }
        (out / item["id"]).mkdir(parents=True, exist_ok=True)
        (out / item["id"] / "conversation.json").write_text(json.dumps(to_jsonable(msgs), indent=1))
        with open(out / "summary.jsonl", "a") as f:
            f.write(json.dumps(result) + "\n")
        print(f"{result['id']:28} rendered={result['rendered']!s:5} turns={result['turns']} "
              f"errors={result['render_errors']} {result['seconds']}s {error or ''}")


if __name__ == "__main__":
    main(sys.argv[1:])
