from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

from .auth import build_actors
from .config import CREDENTIALS_PATH, detect_resources_path, load_json
from .models import ScenarioContext
from .resources import flatten_resources
from .results import ResultWriter
from .scenarios import get_scenarios


def build_context(dry_run: bool = True, timeout: float = 20.0) -> ScenarioContext:
    credentials = load_json(CREDENTIALS_PATH)
    resources_path = detect_resources_path()
    resources_raw = load_json(resources_path)
    actors = build_actors(credentials)
    return ScenarioContext(
        base_url=credentials.get("base_url", resources_raw.get("base_url") if isinstance(resources_raw, dict) else None) or "",
        default_headers=credentials.get("default_headers", {}),
        actors=actors,
        resources=flatten_resources(resources_raw if isinstance(resources_raw, dict) else {}),
        dry_run=dry_run,
        timeout=timeout,
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Fishbowl API scenario runner")
    parser.add_argument("--scenario", action="append", dest="scenarios", help="Scenario ID to run; may be repeated")
    parser.add_argument("--live", action="store_true", help="Perform real HTTP requests instead of dry-run mode")
    parser.add_argument("--timeout", type=float, default=20.0, help="HTTP timeout in seconds")
    parser.add_argument("--out-dir", default="runs", help="Directory for JSONL output")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    ctx = build_context(dry_run=not args.live, timeout=args.timeout)
    selected = get_scenarios(args.scenarios)
    results = [scenario.run(ctx) for scenario in selected]

    out_dir = Path(args.out_dir)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    writer = ResultWriter(out_dir)
    output_path = writer.write_jsonl(f"fishbowl-run-{stamp}.jsonl", results)

    print(f"mode={'live' if args.live else 'dry-run'}")
    print(f"scenarios={len(results)}")
    print(f"output={output_path}")
    flagged = [r.scenario_id for r in results if r.bug_signal]
    review = [r.scenario_id for r in results if r.needs_review]
    if flagged:
        print("bug_signal=" + ",".join(flagged))
    if review:
        print("needs_review=" + ",".join(review))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
