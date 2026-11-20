#!/usr/bin/env python3
"""Check a screen-audit-review output file before it is ingested.

Read-only. Stdlib only. Exit 0 = pass, 1 = problems found, 2 = usage or unreadable input.

  check_output.py findings BATCH.json FINDINGS-OUT.json [--strengths S.json] [--evidence E.json]
  check_output.py ratings  BATCH.json RATING-OUT.json [--max-reason 400]
  check_output.py status   STATUS.txt

Add --json for a machine-readable result. The checks are structural: a pass shows the file is
complete and well formed, not that the judgments in it are right.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

RAISE = "To raise this:"
SURE = "To be sure of this:"
KINDS = {"defect", "observation", "question"}
SEVERITIES = {"high", "medium", "low"}
STATUS_KEYS = (
    "mode",
    "scope",
    "apply",
    "model",
    "frames_reviewed",
    "frames_remaining",
    "added",
    "staged",
    "rejected",
    "strengths",
    "spot_checked",
    "validate_ok",
    "new_warning_kinds",
    "not_done_count",
)


def load_json(path: str) -> object:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise SystemExit(f"unreadable JSON {path}: {exc}") from exc


def batch_ids(path: str) -> list[str]:
    data = load_json(path)
    items = data.get("items", data) if isinstance(data, dict) else data
    if not isinstance(items, list):
        raise SystemExit(f"{path}: expected a JSON array of batch items")
    return [str(x["capture_id"]) for x in items if isinstance(x, dict) and "capture_id" in x]


def id_problems(batch: list[str], seen: list[str], label: str) -> list[str]:
    out = []
    unknown = [c for c in seen if c not in batch]
    dups = sorted({c for c in seen if seen.count(c) > 1})
    if unknown:
        out.append(f"{label}: capture_id not in the batch (copy it exactly): {', '.join(unknown)}")
    if dups:
        out.append(f"{label}: capture_id repeated: {', '.join(dups)}")
    return out


def check_findings(args: argparse.Namespace) -> list[str]:
    batch = batch_ids(args.batch)
    out = load_json(args.output)
    if not isinstance(out, list):
        return [f"{args.output}: expected a JSON array"]
    problems: list[str] = []
    ids = [str(o.get("capture_id", "")) for o in out if isinstance(o, dict)]
    problems += id_problems(batch, ids, "findings")
    covered = set(ids)
    for extra, label in ((args.strengths, "strengths"), (args.evidence, "evidence")):
        if extra:
            rows = load_json(extra)
            extra_ids = [str(r.get("capture_id", "")) for r in rows if isinstance(r, dict)]
            problems += [p for p in id_problems(batch, extra_ids, label) if "repeated" not in p]
            covered |= set(extra_ids)
    missing = [c for c in batch if c not in covered]
    if missing:
        problems.append(
            f"{len(missing)} batch item(s) have no findings, strength or evidence note: {', '.join(missing)}"
        )
    for obj in out:
        cid = obj.get("capture_id", "?")
        findings = obj.get("findings")
        if not isinstance(findings, list) or not 1 <= len(findings) <= 5:
            problems.append(f"{cid}: needs 1 to 5 findings")
            continue
        if sum(1 for f in findings if f.get("kind") == "observation") > 2:
            problems.append(f"{cid}: more than 2 findings of kind observation")
        for i, f in enumerate(findings, 1):
            where = f"{cid} finding {i}"
            text = str(f.get("text", ""))
            if f.get("kind") not in KINDS:
                problems.append(f"{where}: kind must be one of {sorted(KINDS)}")
            if f.get("severity") not in SEVERITIES:
                problems.append(f"{where}: severity must be one of {sorted(SEVERITIES)}")
            if not f.get("tag"):
                problems.append(
                    f"{where}: tag missing (a strength or untagged issue goes to its own file)"
                )
            if f.get("tag") == "strength":
                problems.append(
                    f"{where}: a strength belongs in the strengths file, not the batch output"
                )
            if not 15 <= len(text) <= 350:
                problems.append(f"{where}: text is {len(text)} characters (15 to 350)")
            if len(str(f.get("evidence", ""))) > 150:
                problems.append(f"{where}: evidence over 150 characters")
            if f.get("kind") == "defect" and RAISE not in text:
                problems.append(f"{where}: defect without '{RAISE}'")
            if f.get("kind") == "question" and SURE not in text:
                problems.append(f"{where}: question without '{SURE}'")
    return problems


def check_ratings(args: argparse.Namespace) -> list[str]:
    batch = batch_ids(args.batch)
    out = load_json(args.output)
    if not isinstance(out, list):
        return [f"{args.output}: expected a JSON array"]
    problems: list[str] = []
    ids = [str(o.get("capture_id", "")) for o in out if isinstance(o, dict)]
    problems += id_problems(batch, ids, "ratings")
    missing = [c for c in batch if c not in ids]
    if missing:
        problems.append(
            f"{len(missing)} batch item(s) not rated (write every item in full): {', '.join(missing)}"
        )
    scores = []
    for obj in out:
        cid = obj.get("capture_id", "?")
        score = obj.get("score")
        if not isinstance(score, int) or isinstance(score, bool) or not 1 <= score <= 10:
            problems.append(f"{cid}: score must be an integer 1 to 10")
        else:
            scores.append(score)
        if "created_at" in obj:
            problems.append(f"{cid}: remove created_at (the tools add it)")
        reason = str(obj.get("reason", ""))
        if not reason:
            problems.append(f"{cid}: reason missing")
        if len(reason) > args.max_reason:
            problems.append(
                f"{cid}: reason is {len(reason)} characters (at most {args.max_reason})"
            )
        if isinstance(score, int) and score < 10 and RAISE not in reason:
            problems.append(f"{cid}: score below the top without '{RAISE}'")
    if len(scores) >= 8 and len(set(scores)) == 1:
        problems.append("every score is equal: re-open the images and rate again")
    return problems


def check_status(args: argparse.Namespace) -> list[str]:
    try:
        lines = Path(args.output).read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        raise SystemExit(f"unreadable {args.output}: {exc}") from exc
    found = {}
    for line in lines:
        key, sep, value = line.strip().strip("`").partition(":")
        if sep and key.strip() in STATUS_KEYS and key.strip() not in found:
            found[key.strip()] = value.strip()
    problems = [f"status key missing: {k}" for k in STATUS_KEYS if k not in found]
    problems += [f"status key empty: {k}" for k, v in found.items() if not v]
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--json", action="store_true", help="print the result as JSON")
    sub = parser.add_subparsers(dest="kind", required=True)
    f = sub.add_parser("findings")
    f.add_argument("batch")
    f.add_argument("output")
    f.add_argument("--strengths")
    f.add_argument("--evidence")
    r = sub.add_parser("ratings")
    r.add_argument("batch")
    r.add_argument("output")
    r.add_argument("--max-reason", type=int, default=400)
    s = sub.add_parser("status")
    s.add_argument("output")
    args = parser.parse_args(argv)
    try:
        problems = {"findings": check_findings, "ratings": check_ratings, "status": check_status}[
            args.kind
        ](args)
    except SystemExit as exc:
        print(exc, file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps({"ok": not problems, "kind": args.kind, "problems": problems}, indent=1))
    else:
        for p in problems:
            print(f"FAIL {p}")
        print(f"{args.kind}: {'OK' if not problems else f'{len(problems)} problem(s)'}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
