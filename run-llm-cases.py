"""Submit autonomous plans through the RSI Flow Platform and record official outcomes."""
import argparse
import json
import time
from pathlib import Path
from urllib.request import Request, urlopen


def run_case(origin, platform, target, seed_run=None):
    outcome = {"target": target}
    try:
        payload = {"mode": "llm-plan", "target": target}
        if seed_run is not None:
            payload["seed_run"] = seed_run
            outcome["source_run"] = seed_run
        request = Request(
            origin + "/test/week4/launch", data=json.dumps(payload).encode("utf8"),
            headers={"Origin": origin, "Content-Type": "application/json"},
        )
        with urlopen(request, timeout=30) as response:
            outcome.update(json.load(response)["data"]["value"])
        folder = platform / outcome["platformRunId"]
        deadline = time.monotonic() + 1800
        while not (folder / "completion.json").is_file():
            if time.monotonic() >= deadline:
                raise TimeoutError("Platform did not produce a completion marker")
            time.sleep(3)
        result = folder / "results.json"
        planning_error = folder / "planning-error.json"
        if result.is_file():
            outcome.update(json.loads(result.read_text(encoding="utf8"))[0])
        elif planning_error.is_file():
            outcome.update(json.loads(planning_error.read_text(encoding="utf8")))
        else:
            outcome["error"] = "Platform ended before producing a verdict"
    except (OSError, ValueError, KeyError) as exc:
        outcome["error"] = str(exc)
    return outcome


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path, help="Prepared SkillLearnBench checkout")
    parser.add_argument("--origin", default="http://127.0.0.1:3013")
    parser.add_argument("--target", action="append", help="Repeat to run specific cases")
    parser.add_argument("--seed-run", help="Previous autonomous stock run to refine")
    args = parser.parse_args()
    if args.seed_run and (not args.target or len(args.target) != 1):
        parser.error("--seed-run requires exactly one --target")

    cases = json.loads((Path(__file__).parent / "qwen/cases.json").read_text(encoding="utf8"))
    targets = args.target or [f"{case['family']}-{case['instance']}" for case in cases]
    campaign = args.workspace / "output/qwen_rsi_flow"
    campaign.mkdir(parents=True, exist_ok=True)
    report = campaign / ("week5-ten-" + time.strftime("%Y%m%d-%H%M%S") + ".jsonl")
    print(report, flush=True)
    all_passed = True
    with report.open("x", encoding="utf8") as stream:
        for target in targets:
            outcome = run_case(args.origin.rstrip("/"), campaign / "platform", target, args.seed_run)
            all_passed &= outcome.get("treatment_passed") is True
            line = json.dumps(outcome, ensure_ascii=False)
            stream.write(line + "\n")
            stream.flush()
            print(line, flush=True)
    return 0 if all_passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
