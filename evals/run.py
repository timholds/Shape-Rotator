"""Run the generation loop over a set of prompts and check each result with evals/verify.py.

    python evals/run.py                          # every entry of benchmark.yaml
    python evals/run.py cholesky_psd             # selected ids
    python evals/run.py --split dev              # a split of prompts.yaml (see promptset.py)
    python evals/run.py --split dev --judge      # also grade the rubric with a vision model

Writes evals/runs/<timestamp>/<id>/ (each turn's scene.py and video, and verify/) plus summary.jsonl,
then prints one line per prompt and the share of prompts that failed each check.
"""
import argparse
import json
import sys
import time
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from agent import MODEL, USAGE, make_video, problems, to_jsonable  # noqa: E402

import promptset  # noqa: E402
from verify import verify  # noqa: E402


def verifier_check(item: dict):
    """The verifier's free checks as feedback for the generation loop."""
    def check(code: str, out: Path) -> str:
        found = [f"{name}: {c['detail'][:1500]}" for name, c in verify(code, item, out)["checks"].items()
                 if c["status"] == "fail" and name != "answers"]  # naming the expected answer would give it away
        return "The automatic checks found:\n" + "\n".join(found) if found else ""
    return check


def main(ids: list[str], split: str | None, judge: bool) -> None:
    bench = promptset.load(split) if split else yaml.safe_load((ROOT / "evals/benchmark.yaml").read_text())["prompts"]
    results = []
    out = ROOT / "evals/runs" / time.strftime("%Y%m%d-%H%M%S")
    for item in bench:
        if item.get("skip") or (ids and item["id"] not in ids):
            continue
        prompt = item.get("prompt") or (ROOT / item["prompt_file"]).read_text()
        start, error, best, msgs, check = time.time(), None, None, [], None
        USAGE.clear()
        try:
            best, msgs = make_video(prompt, out / item["id"], check=verifier_check({**item, "prompt": prompt}))
        except Exception as e:  # one failing prompt shouldn't stop the run
            error = repr(e)
        seconds, usage = round(time.time() - start, 1), list(USAGE)  # before the judge adds its own
        if best:
            try:
                check = verify(best.code, {**item, "prompt": prompt}, out / item["id"] / "verify", judge)
            except Exception as e:
                error = f"verify: {e!r}"
        result = {
            "id": item["id"], "model": MODEL, "rendered": best is not None,
            "turns": sum(m["role"] == "assistant" for m in msgs),
            "render_errors": sum(isinstance(m["content"], str) and m["content"].startswith("Render failed")
                                 for m in msgs),
            "video": str(best.video.relative_to(ROOT)) if best else None,
            "final_checks": problems(best) if best else None,
            "seconds": seconds, "error": error, "split": item.get("split"), "visual": item.get("visual"),
            "verify": check,
            "tokens": {"input": sum(u["input"] for u in usage), "output": sum(u["output"] for u in usage),
                       "per_turn": usage},
        }
        results.append(result)
        (out / item["id"]).mkdir(parents=True, exist_ok=True)
        (out / item["id"] / "conversation.json").write_text(json.dumps(to_jsonable(msgs), indent=1))
        with open(out / "summary.jsonl", "a") as f:
            f.write(json.dumps(result) + "\n")
        print(f"{result['id']:28} rendered={result['rendered']!s:5} turns={result['turns']} "
              f"errors={result['render_errors']} {result['seconds']}s "
              f"verify={check['verdict'] if check else 'fail'} {error or ''}")
    if results:
        print(f"\n{len(results)} prompts, {sum(r['rendered'] for r in results)} rendered. Failed each check:")
        for name in ("layout", "content", "answers", "claims", "judge"):
            seen = [r["verify"]["checks"][name]["status"] for r in results if r["verify"]]
            print(f"  {name:8} {seen.count('fail')} failed, {seen.count('unknown')} unknown, of {len(seen)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("ids", nargs="*")
    parser.add_argument("--split", choices=promptset.SPLITS)
    parser.add_argument("--judge", action="store_true")
    args = parser.parse_args()
    main(args.ids, args.split, args.judge)
