"""Grade the submission artifacts with the original SkillLearnBench tests."""
import argparse
import json
import sys
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path, help="Prepared SkillLearnBench workspace")
    args = parser.parse_args()
    sys.path.insert(0, str((args.workspace / "qwen").resolve()))
    from run_canvas_campaign import official

    archive = Path(__file__).resolve().parent
    manifest = json.loads((archive / "manifest.json").read_text(encoding="utf-8"))
    run_id = uuid.uuid4().hex[:8]
    folder = (args.workspace / "output/qwen_rsi_flow" / f"final-recheck-{run_id}").resolve()
    folder.mkdir(parents=True)
    print(folder, flush=True)

    def check(entry):
        task = entry["task"]
        family, instance = task.rsplit("-", 1)
        result_dir = folder / task
        result_dir.mkdir()
        result = dict(entry)
        try:
            result.update(official(
                (family, int(instance)), archive / "cases" / task, result_dir, run_id,
            ))
        except Exception as error:
            result.update(passed=False, error=str(error))
        (result_dir / "review.json").write_text(
            json.dumps(result, indent=2) + "\n", encoding="utf-8",
        )
        print(result, flush=True)
        return result

    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(check, manifest))
    (folder / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    return 0 if all(result["passed"] for result in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
