#!/usr/bin/env python3
"""Check a screen-audit-review output file before it is ingested.

Read-only. Stdlib only. Exit 0 = pass, 1 = problems found, 2 = usage or unreadable input.

  check_output.py findings BATCH.json FINDINGS-OUT.json [--strengths S.json] [--evidence E.json]
                           [--existing MINE.json]
  check_output.py ratings  BATCH.json RATING-OUT.json [--max-reason 400] [--existing MINE.json]
  check_output.py status   STATUS.txt

An output path of "-" reads stdin. --json prints a machine-readable result; --quiet prints only
the last line. The checks are structural: a pass shows the file is complete and well formed, not
that the judgments in it are right. Limits default to references/findings.md and lead-ins.md.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

RAISE = "To raise this:"
SURE = "To be sure of this:"
# A control state named in words ("switch on", "'Hide explicit' off", "on but disabled") must carry the crop it was read from.
END = r"(?=\s*[,.;:()]|\s*$|\s+(?:and|with|but|while|yet|over|so)\b)"
STATE_CLAIM = re.compile(
    r"\b(?:switch|toggle)(?:es)?\b(?:\s+(?:is|reads|shows|set))?\s+(?:on|off)"
    + END
    + r"|['\"\u2018\u2019\u201c\u201d][^'\"\u2018\u2019\u201c\u201d]{1,40}['\"\u2018\u2019\u201c\u201d]\s+(?:switch\s+|toggle\s+)?(?:is\s+|reads\s+|set\s+)?(?:on|off)"
    + END
    + r"|\b(?:on|off)\s+but\s+disabled\b",
    re.IGNORECASE,
)
# The crop it was read from: "(crop 10,20,80,40: ...)" or a named tile ("tile t2").
CROP_BOX = re.compile(r"\bcrop\b\D{0,12}\d+\s*,\s*\d+|\btile\s+t\d\b", re.IGNORECASE)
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
    "skill_version",
)

FIXES = (
    ("not rated", "write the missing items in full (SKILL.md rule 10)"),
    ("have no findings", "write the missing items in full (SKILL.md rule 10)"),
    ("not in the batch", "copy capture_id exactly from the batch file"),
    ("repeated", "merge the records into one per capture"),
    ("without 'To", "add the lead-in (references/lead-ins.md)"),
    ("characters", "shorten the problem clause and keep the lead-ins"),
    ("crop box", "crop the control and add the box: (crop x,y,w,h: knob right, tinted track)"),
    ("strengths file", "move it to strengths-<n>.json (references/findings.md, Strengths)"),
    ("every score is equal", "re-open the images and rate again; never pad"),
    ("already", "applied before: skip this file or item"),
    ("created_at", "delete the field; the tools add it"),
    ("must be", "fix the field's value or type"),
    (
        "status key",
        "write every key in the status file's key: value block (references/handback.md)",
    ),
)


CODE_CITE = re.compile(r"\(code\b", re.IGNORECASE)
DEFINITE = {"on", "off", "on-disabled"}
LABEL = re.compile(r"[a-z]+(?:-[a-z]+){1,3}")


def state_without_crop(text: str, code_definite: bool = False) -> bool:
    """True when text names a switch state with no crop box (x, y, ...) or tile it was read from. Citing the code's
    reading, `(code: ...)`, counts only when code read every switch on that frame as on, off or on-disabled."""
    described = text.split(RAISE, 1)[0]
    if not STATE_CLAIM.search(described) or CROP_BOX.search(text):
        return False
    return not (code_definite and CODE_CITE.search(text))


def code_definite_ids(path: str) -> set[str]:
    """Batch items whose `code_facts.switches` is non-empty and every state definite (on, off, on-disabled)."""
    found = set()
    for row in strict_records(path, "batch"):
        switches = (
            (row.get("code_facts") or {}).get("switches")
            if isinstance(row.get("code_facts"), dict)
            else None
        )
        if switches and all(isinstance(s, dict) and s.get("state") in DEFINITE for s in switches):
            found.add(str(row.get("capture_id")))
    return found


def fix_for(message: str) -> str:
    return next(
        (fix for needle, fix in FIXES if needle in message), "see references/troubleshooting.md"
    )


@dataclass
class Result:
    problems: list[str]
    summary: str = ""
    passed_ids: list[str] = field(default_factory=list)


def normalise(text: str) -> str:
    return " ".join(text.split()).casefold()


class InputError(Exception):
    """An input file is missing, unreadable or not the expected shape (exit 2)."""


def read_text(path: str) -> str:
    try:
        return sys.stdin.read() if path == "-" else Path(path).read_text(encoding="utf-8")
    except OSError as exc:
        raise InputError(f"unreadable {path}: {exc}") from exc


def load_json(path: str) -> object:
    try:
        return json.loads(read_text(path))
    except ValueError as exc:
        raise InputError(f"not JSON {path}: {exc}") from exc


def load_array(path: str, label: str) -> list:
    data = load_json(path)
    if isinstance(data, dict) and isinstance(data.get("items"), list):
        data = data["items"]
    if not isinstance(data, list):
        raise InputError(f"{label} {path}: expected a JSON array")
    return data


def records(rows: list, label: str, problems: list[str]) -> list[dict]:
    """Keep the object rows; report every other row instead of crashing on it."""
    kept = []
    for n, row in enumerate(rows, 1):
        if isinstance(row, dict):
            kept.append(row)
        else:
            problems.append(f"{label} record {n} is not a JSON object")
    return kept


def strict_records(path: str, label: str) -> list[dict]:
    """Like records(), but a non-object row makes the whole file unusable (exit 2)."""
    problems: list[str] = []
    rows = records(load_array(path, label), label, problems)
    if problems:
        raise InputError(f"{label} {path}: " + "; ".join(problems))
    return rows


def batch_ids(path: str) -> list[str]:
    rows = strict_records(path, "batch")
    lacking = [str(n) for n, r in enumerate(rows, 1) if not isinstance(r.get("capture_id"), str)]
    if lacking:
        raise InputError(f"batch {path}: rows without a capture_id: {', '.join(lacking)}")
    return [r["capture_id"] for r in rows]


def id_problems(
    batch: list[str], seen: list[str], label: str, failed: set[str], allow_repeat: bool = False
) -> list[str]:
    out = []
    known = set(batch)
    unknown = [c for c in seen if c not in known]
    if unknown:
        failed.update(unknown)
        out.append(f"{label}: capture_id not in the batch (copy it exactly): {', '.join(unknown)}")
    dups = sorted(c for c, n in Counter(seen).items() if n > 1)
    if dups and not allow_repeat:
        failed.update(dups)
        out.append(f"{label}: capture_id repeated: {', '.join(dups)}")
    return out


def not_strings(where: str, obj: dict, fields: tuple[str, ...]) -> list[str]:
    return [
        f"{where}: {k} must be a string" for k in fields if k in obj and not isinstance(obj[k], str)
    ]


def capture_ids(rows: list[dict], label: str, problems: list[str]) -> list[str]:
    ids = []
    for n, row in enumerate(rows, 1):
        cid = row.get("capture_id")
        if not isinstance(cid, str) or not cid:
            problems.append(f"{label} record {n}: capture_id missing or not a string")
        else:
            ids.append(cid)
    return ids


def existing_records(path: str | None) -> list[dict]:
    """Your own notes or ratings already in the ledger (sc list-notes|list-ratings --author <you> --json)."""
    return strict_records(path, "existing") if path else []


def record_capture(row: dict) -> str:
    target = row.get("target")
    if isinstance(target, dict) and target.get("capture_id"):
        return str(target["capture_id"])
    return str(row.get("capture_id", ""))


def check_finding(
    where: str, f: object, args: argparse.Namespace, code_definite: bool = False
) -> list[str]:
    if not isinstance(f, dict):
        return [f"{where}: not a JSON object"]
    out = not_strings(where, f, ("kind", "severity", "tag", "text", "evidence"))
    text = str(f.get("text", ""))
    kind = f.get("kind")
    if not isinstance(kind, str) or kind not in KINDS:
        out.append(f"{where}: kind must be one of {sorted(KINDS)}")
    severity = f.get("severity")
    if not isinstance(severity, str) or severity not in SEVERITIES:
        out.append(f"{where}: severity must be one of {sorted(SEVERITIES)}")
    if not f.get("tag"):
        out.append(f"{where}: tag missing (a strength or untagged issue goes to its own file)")
    if f.get("tag") == "strength":
        out.append(f"{where}: a strength belongs in the strengths file, not the batch output")
    if not args.min_text <= len(text) <= args.max_text:
        out.append(f"{where}: text is {len(text)} characters ({args.min_text} to {args.max_text})")
    if len(str(f.get("evidence", ""))) > args.max_evidence:
        out.append(f"{where}: evidence over {args.max_evidence} characters")
    if kind == "defect" and RAISE not in text:
        out.append(f"{where}: defect without '{RAISE}'")
    if state_without_crop(text, code_definite):
        out.append(f"{where}: switch state named without its crop box")
    if f.get("tag") == "unlisted-defect" and not LABEL.fullmatch(str(f.get("label", ""))):
        out.append(f"{where}: unlisted-defect needs a label of 2 to 4 lowercase hyphenated words")
    if kind == "question" and SURE not in text:
        out.append(f"{where}: question without '{SURE}'")
    return out


def check_findings(args: argparse.Namespace) -> Result:
    batch = batch_ids(args.batch)
    problems: list[str] = []
    out = records(load_array(args.output, "findings"), "findings", problems)
    ids = capture_ids(out, "findings", problems)
    failed: set[str] = set()
    problems += id_problems(batch, ids, "findings", failed)
    covered = set(ids)
    for extra, label in ((args.strengths, "strengths"), (args.evidence, "evidence")):
        if extra:
            rows = records(load_array(extra, label), label, problems)
            extra_ids = capture_ids(rows, label, problems)
            problems += id_problems(batch, extra_ids, label, failed, allow_repeat=True)
            covered |= set(extra_ids)
    missing = [c for c in batch if c not in covered]
    if missing:
        problems.append(
            f"{len(missing)} batch item(s) have no findings, strength or evidence note: {', '.join(missing)}"
        )
    definite = code_definite_ids(args.batch)
    registered: dict[str, list[str]] = {}
    for e in existing_records(args.existing):
        registered.setdefault(record_capture(e), []).append(normalise(str(e.get("text", ""))))
    for obj in out:
        initial = len(problems)
        raw_id = obj.get("capture_id")
        cid = raw_id if isinstance(raw_id, str) else "?"
        findings = obj.get("findings")
        if not isinstance(findings, list) or not 1 <= len(findings) <= 5:
            problems.append(f"{cid}: needs 1 to 5 findings")
            if isinstance(raw_id, str):
                failed.add(cid)
            continue
        if sum(1 for f in findings if isinstance(f, dict) and f.get("kind") == "observation") > 2:
            problems.append(f"{cid}: more than 2 findings of kind observation")
        mine = registered.get(cid, [])
        for i, f in enumerate(findings, 1):
            problems += check_finding(f"{cid} finding {i}", f, args, cid in definite)
            want = normalise(str(f.get("text", ""))) if isinstance(f, dict) else ""
            if want and any(want in text for text in mine):
                problems.append(
                    f"{cid} finding {i}: already registered under your author; applying would duplicate it"
                )
        if len(problems) != initial and isinstance(raw_id, str):
            failed.add(cid)
    count = sum(len(obj["findings"]) for obj in out if isinstance(obj.get("findings"), list))
    return Result(problems, f"{len(out)} captures, {count} findings", sorted(set(ids) - failed))


def check_ratings(args: argparse.Namespace) -> Result:
    batch = batch_ids(args.batch)
    definite = code_definite_ids(args.batch)
    problems: list[str] = []
    out = records(load_array(args.output, "ratings"), "ratings", problems)
    ids = capture_ids(out, "ratings", problems)
    already = {record_capture(e) for e in existing_records(args.existing)}
    dup = [c for c in ids if c in already]
    if dup:
        problems.append(
            f"already rated under your author; applying would add a second rating: {', '.join(dup)}"
        )
    failed = set(dup)
    problems += id_problems(batch, ids, "ratings", failed)
    rated = set(ids)
    missing = [c for c in batch if c not in rated]
    if missing:
        problems.append(
            f"{len(missing)} batch item(s) not rated (write every item in full): {', '.join(missing)}"
        )
    scores = []
    for obj in out:
        initial = len(problems)
        raw_id = obj.get("capture_id")
        cid = raw_id if isinstance(raw_id, str) else "?"
        score = obj.get("score")
        valid = isinstance(score, int) and not isinstance(score, bool) and 1 <= score <= 10
        if valid:
            scores.append(score)
        else:
            problems.append(f"{cid}: score must be an integer 1 to 10")
        if "created_at" in obj:
            problems.append(f"{cid}: remove created_at (the tools add it)")
        problems += not_strings(cid, obj, ("reason", "frame"))
        reason = str(obj.get("reason") or "")
        if not reason:
            problems.append(f"{cid}: reason missing")
        if len(reason) > args.max_reason:
            problems.append(
                f"{cid}: reason is {len(reason)} characters (at most {args.max_reason})"
            )
        if state_without_crop(reason, cid in definite):
            problems.append(f"{cid}: switch state named without its crop box")
        if valid and score < 10 and RAISE not in reason:
            problems.append(f"{cid}: score below the top without '{RAISE}'")
        if len(problems) != initial and isinstance(raw_id, str):
            failed.add(cid)
    if len(scores) >= 8 and len(set(scores)) == 1:
        failed.update(ids)
        problems.append("every score is equal: re-open the images and rate again")
    summary = f"{len(out)} ratings" + (f", scores {min(scores)} to {max(scores)}" if scores else "")
    return Result(problems, summary, sorted(set(ids) - failed))


def check_status(args: argparse.Namespace) -> Result:
    found: dict[str, str] = {}
    for line in read_text(args.output).splitlines():
        key, sep, value = line.strip().strip("`").partition(":")
        key = key.strip()
        if sep and key in STATUS_KEYS and key not in found:
            found[key] = value.strip()
    problems = [f"status key missing: {k}" for k in STATUS_KEYS if k not in found]
    problems += [f"status key empty: {k}" for k, v in found.items() if not v]
    problems += status_value_problems(found)
    return Result(problems, f"{len(found)} of {len(STATUS_KEYS)} keys")


def status_value_problems(found: dict[str, str]) -> list[str]:
    """Shape checks that every real status file meets: words may follow the value."""
    out = []
    first = {k: v.split()[0].strip("(,;").casefold() for k, v in found.items() if v}
    if "apply" in first and first["apply"] not in {"yes", "no"}:
        out.append("status key apply must be yes or no")
    if "validate_ok" in first and first["validate_ok"] not in {"yes", "no", "true", "false", "n/a"}:
        out.append("status key validate_ok must start with yes, no, true, false or n/a")
    for key in ("frames_reviewed", "frames_remaining", "rejected", "not_done_count"):
        value = found.get(key, "")
        if value and not value.startswith("n/a") and not any(ch.isdigit() for ch in value):
            out.append(f"status key {key} must give a number (or n/a)")
    return out


def positive_int(value: str) -> int:
    n = int(value)
    if n < 1:
        raise argparse.ArgumentTypeError(f"must be 1 or more, got {value}")
    return n


def build_parser() -> argparse.ArgumentParser:
    # Accepted before or after the subcommand; SUPPRESS keeps a subparser from resetting the value.
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument(
        "--json", action="store_true", default=argparse.SUPPRESS, help="print the result as JSON"
    )
    common.add_argument(
        "--verbose",
        action="store_true",
        default=argparse.SUPPRESS,
        help="also print one ok line per capture that passed",
    )
    common.add_argument(
        "--quiet",
        action="store_true",
        default=argparse.SUPPRESS,
        help="print only the final OK or count line",
    )
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, parents=[common]
    )
    sub = parser.add_subparsers(dest="kind", required=True)
    f = sub.add_parser(
        "findings",
        parents=[common],
        help="a findings-out file against its batch",
        description="Check a findings-out file: every batch item covered, IDs copied exactly, 1 to 5 "
        "findings, kinds, severities, tags, length limits and lead-ins.",
        epilog="example: check_output.py findings s/audit-batch-1.json s/findings-out-1.json "
        "--strengths s/strengths-1.json",
    )
    f.add_argument("batch")
    f.add_argument("output", help='the findings-out file, or "-" for stdin')
    f.add_argument("--strengths", help="strengths file; its frames count as covered")
    f.add_argument("--evidence", help="evidence-notes file; its frames count as covered")
    f.add_argument(
        "--existing", help="your notes from sc list-notes --author <you> --json; fails on a repeat"
    )
    f.add_argument("--min-text", type=positive_int, default=15)
    f.add_argument("--max-text", type=positive_int, default=350)
    f.add_argument("--max-evidence", type=positive_int, default=150)
    r = sub.add_parser(
        "ratings",
        parents=[common],
        help="a rating-out file against its batch",
        description="Check a rating-out file: one rating per batch item, IDs copied exactly, integer "
        "scores 1 to 10, no created_at, reason length and the To raise this: lead-in.",
        epilog="example: check_output.py ratings s/rating-batch-1.json s/rating-out-1.json",
    )
    r.add_argument("batch")
    r.add_argument("output", help='the rating-out file, or "-" for stdin')
    r.add_argument(
        "--existing",
        help="your ratings from sc list-ratings --author <you> --json; fails on a repeat",
    )
    r.add_argument("--max-reason", type=positive_int, default=400)
    s = sub.add_parser(
        "status",
        parents=[common],
        help="a status file's key: value block",
        description="Check that a status file's key: value block has every required key, non-empty.",
        epilog="example: check_output.py status s/out-status-findings.txt",
    )
    s.add_argument("output", help='the status file, or "-" for stdin')
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    as_json = getattr(args, "json", False)
    quiet = getattr(args, "quiet", False)
    verbose = getattr(args, "verbose", False)
    checks = {"findings": check_findings, "ratings": check_ratings, "status": check_status}
    try:
        result = checks[args.kind](args)
    except InputError as exc:
        if as_json:
            print(json.dumps({"ok": False, "kind": args.kind, "error": str(exc)}, indent=1))
        else:
            print(exc, file=sys.stderr)
        return 2
    problems = result.problems
    passed = result.passed_ids
    if as_json:
        out = {
            "ok": not problems,
            "kind": args.kind,
            "summary": result.summary,
            "passed": passed,
            "problems": [{"message": p, "fix": fix_for(p)} for p in problems],
        }
        print(json.dumps(out, indent=1))
        return 1 if problems else 0
    if not quiet:
        for p in problems:
            print(f"FAIL {p} -> {fix_for(p)}", file=sys.stderr)
        if verbose:
            for cid in passed:
                print(f"ok {cid}")
    detail = f" ({result.summary})" if result.summary else ""
    print(f"{args.kind}: {'OK' if not problems else f'{len(problems)} problem(s)'}{detail}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
