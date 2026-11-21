#!/usr/bin/env python3
"""Build the explicit capture-ID list a rating session feeds to the harness.

Read-only. Stdlib only. Exit 0 = written, 1 = a ledger read failed, 2 = usage.

  frame_list.py --tool PATH --project DIR [--asset-root DIR]
                --author ID [--rubric rubric-3.3.1]
                [--exclude-ids FILE ...] (repeatable; the files are united)
                [--note-tags wrong-case,retake,mislabeled] [--no-note-exclusion]
                [--audit-reasons unfocused-window] [--no-audit-exclusion]
                [--dedupe-identical]
                [--order unrated-first|app|none]
                [--chunk N --chunk-index I] [--limit N]
                --out FILE [--summary FILE] [--json]

`rating_harness.py run --set unrated` names every capture no rater has scored, which includes
frames the author already rated under an older rubric; a session re-rating under a newer one then
re-lists its own work. This script builds the list such a session actually needs and writes it as
`{"captures": [...]}`, the file `--set` reads.

Policy stays in the ledger. Ratings, notes and audits come from the ledger CLI: `list-ratings`
(current ratings only; a withdrawal, `score: null`, is not a rating), `list-ratings --has-v2
--author` (the ledger's own definition of a usable v2), `list-notes --kind defect --open` and
`check --all --json` (its single `needs-audit` item). `captures.json` is the documented list of
capture IDs, since `list-ratings` does not name unrated captures.

Exclusions: done first (the author's current usable v2 under `--rubric`), then an open defect note
tagged wrong-case/retake/mislabeled, then an audit reason, then `--exclude-ids`, then a duplicate
image hash (the smallest capture ID survives). Each removed capture is counted once, under the
first kind that removes it, so `excluded` sums with the written and remaining counts to the ledger
total.

Ordering: `unrated-first` sorts by whether anyone has rated the frame, then app (home app first,
then by frames still eligible), then capture ID. `app` drops the rated/unrated bucket; `none`
sorts by capture ID only.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

DEFAULT_RUBRIC = "rubric-3.3.1"
DEFAULT_NOTE_TAGS = ("wrong-case", "retake", "mislabeled")
DEFAULT_AUDIT_REASONS = ("unfocused-window",)
ORDERS = ("unrated-first", "app", "none")
EXCLUSION_KINDS = ("note", "audit", "ids", "duplicate", "done")
TOOL_TIMEOUT_SECONDS = 600


class FrameListError(Exception):
    """A ledger file or ledger command could not be read (exit 1)."""


@dataclass
class Ledger:
    """What the ledger CLI says, before any selection: rows as each command returns them."""

    captures: list[dict]
    ratings: list[dict]
    done_ratings: list[dict]
    notes: list[dict]
    audit: list[dict]
    home_app: str | None = None


# --- reading the ledger ---------------------------------------------------------------------------


def run_tool(tool: str, project: str, asset_root: str | None, *args: str):
    """Run one ledger subcommand and return its parsed JSON stdout.

    Global flags go before the subcommand, as the ledger's own usage line has them.
    """
    command = [sys.executable, str(tool), "--project", str(project)]
    if asset_root:
        command += ["--asset-root", str(asset_root)]
    command += list(args)
    try:
        finished = subprocess.run(
            command, capture_output=True, text=True, timeout=TOOL_TIMEOUT_SECONDS
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise FrameListError(f"could not run {tool}: {exc}") from exc
    if finished.returncode != 0:
        detail = (finished.stderr or finished.stdout or "").strip().splitlines()
        tail = detail[-1] if detail else "no output"
        raise FrameListError(f"{' '.join(args)} failed (exit {finished.returncode}): {tail}")
    try:
        return json.loads(finished.stdout)
    except ValueError as exc:
        raise FrameListError(f"{' '.join(args)} printed no JSON: {exc}") from exc


def read_json(path: Path, label: str):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise FrameListError(f"unreadable {label} {path}: {exc}") from exc
    except ValueError as exc:
        raise FrameListError(f"not JSON: {label} {path}: {exc}") from exc


def rows(data: object, label: str) -> list[dict]:
    """Every row of a JSON array, or a clean error naming the first row that is not an object."""
    if isinstance(data, dict) and isinstance(data.get("items"), list):
        data = data["items"]
    if not isinstance(data, list):
        raise FrameListError(f"{label}: expected a JSON array")
    for number, row in enumerate(data, 1):
        if not isinstance(row, dict):
            raise FrameListError(f"{label} record {number} is not a JSON object")
    return data


def index_captures(capture_rows: list[dict]) -> dict[str, dict]:
    """captures.json keyed by capture ID; a row without one is a schema drift, not a frame."""
    found: dict[str, dict] = {}
    for number, row in enumerate(capture_rows, 1):
        capture_id = row.get("capture_id")
        if not isinstance(capture_id, str) or not capture_id:
            raise FrameListError(
                f"captures.json record {number}: capture_id missing or not a string"
            )
        found.setdefault(capture_id, row)
    return found


def load_ledger(tool: str, project: str, author: str, asset_root: str | None = None) -> Ledger:
    """Read the captures, current ratings, usable-v2 ratings, open defect notes and audit."""
    project_dir = Path(project)
    captures = index_captures(
        rows(read_json(project_dir / "captures.json", "captures.json"), "captures.json")
    )

    home_app = None
    project_file = project_dir / "project.json"
    if project_file.exists():
        meta = read_json(project_file, "project.json")
        if isinstance(meta, dict) and meta.get("home_app"):
            home_app = str(meta["home_app"])

    ratings = rows(run_tool(tool, project, asset_root, "list-ratings", "--json"), "list-ratings")
    done = rows(
        run_tool(
            tool, project, asset_root, "list-ratings", "--json", "--has-v2", "--author", author
        ),
        "list-ratings --has-v2",
    )
    notes = rows(
        run_tool(tool, project, asset_root, "list-notes", "--json", "--kind", "defect", "--open"),
        "list-notes",
    )
    checks = rows(run_tool(tool, project, asset_root, "check", "--all", "--json"), "check")
    audit = [
        item
        for check in checks
        if check.get("kind") == "needs-audit"
        for item in (check.get("audit") or [])
        if isinstance(item, dict)
    ]
    return Ledger(
        captures=list(captures.values()),
        ratings=ratings,
        done_ratings=done,
        notes=notes,
        audit=audit,
        home_app=home_app,
    )


def read_ids(path: str) -> set[str]:
    """Capture IDs from a JSON list, `{"captures": [...]}` or one per line (as the harness does)."""
    try:
        text = Path(path).read_text(encoding="utf-8")
    except OSError as exc:
        raise FrameListError(f"unreadable --exclude-ids {path}: {exc}") from exc
    try:
        data = json.loads(text)
    except ValueError:
        return {
            line.strip()
            for line in text.splitlines()
            if line.strip() and not line.lstrip().startswith("#")
        }
    if isinstance(data, dict):
        data = data.get("captures", [])
    if not isinstance(data, list) or not all(isinstance(item, str) for item in data):
        raise FrameListError(f"--exclude-ids {path}: expected a list of capture IDs")
    return set(data)


def read_id_files(paths: list[str]) -> set[str]:
    """The union of every `--exclude-ids` file, so a second file adds to the first rather than replacing it."""
    ids: set[str] = set()
    for path in paths:
        ids |= read_ids(path)
    return ids


# --- selection ------------------------------------------------------------------------------------


def done_ids(ledger: Ledger, rubric: str) -> set[str]:
    """The author's current rating with a usable v2 under this rubric. A v1 rating is never done."""
    found = set()
    for record in ledger.done_ratings:
        v2 = record.get("v2")
        if (
            record.get("score") is not None
            and isinstance(v2, dict)
            and v2.get("rubric_version") == rubric
            and isinstance(record.get("capture_id"), str)
        ):
            found.add(record["capture_id"])
    return found


def note_ids(notes: list[dict], tags: tuple[str, ...]) -> set[str]:
    """Captures with an open defect note carrying one of `tags` (the CLI already chose `--open`)."""
    wanted = set(tags)
    found = set()
    for note in notes:
        target = note.get("target")
        capture_id = target.get("capture_id") if isinstance(target, dict) else None
        if isinstance(capture_id, str) and wanted & set(note.get("tags") or []):
            found.add(capture_id)
    return found


def audit_ids(audit: list[dict], reasons: tuple[str, ...]) -> set[str]:
    """Captures the `needs-audit` item names for one of `reasons`."""
    wanted = set(reasons)
    found = set()
    for item in audit:
        capture_id = item.get("capture_id")
        codes = {
            reason.get("code") for reason in (item.get("reasons") or []) if isinstance(reason, dict)
        }
        if isinstance(capture_id, str) and wanted & codes:
            found.add(capture_id)
    return found


def dedupe(pool: list[str], captures: dict[str, dict]) -> tuple[list[str], set[str]]:
    """Keep the first capture ID, by ID, per image hash; every later one is a duplicate."""
    groups: dict[str, list[str]] = {}
    for capture_id in pool:
        image = captures[capture_id].get("original_sha256")
        if isinstance(image, str) and image:
            groups.setdefault(image, []).append(capture_id)
    dropped = {capture_id for group in groups.values() for capture_id in sorted(group)[1:]}
    return [capture_id for capture_id in pool if capture_id not in dropped], dropped


def app_ranks(pool: list[str], captures: dict[str, dict], home_app: str | None):
    """App rank (home first, then most eligible frames first, ties by name) and its frame counts."""
    counts = Counter(str(captures[capture_id].get("app") or "") for capture_id in pool)
    ranked = sorted(
        counts,
        key=lambda app: (app != home_app, -counts[app], app.casefold(), app),
    )
    return {app: number for number, app in enumerate(ranked)}, counts


def sort_key(
    capture_id: str,
    captures: dict[str, dict],
    ranks: dict[str, int],
    counts: Counter,
    rated_by_anyone: set[str],
    order: str,
):
    app = str(captures[capture_id].get("app") or "")
    positional = (ranks.get(app, len(ranks)), -counts.get(app, 0), capture_id)
    if order == "none":
        return (capture_id,)
    if order == "app":
        return positional
    return (0 if capture_id not in rated_by_anyone else 1, *positional)


def build_list(
    ledger: Ledger,
    *,
    author: str,
    rubric: str = DEFAULT_RUBRIC,
    exclude_ids: set[str] | frozenset[str] = frozenset(),
    note_tags: tuple[str, ...] = DEFAULT_NOTE_TAGS,
    audit_reasons: tuple[str, ...] = DEFAULT_AUDIT_REASONS,
    dedupe_identical: bool = False,
    order: str = "unrated-first",
    chunk_size: int | None = None,
    chunk_index: int = 0,
    limit: int | None = None,
    generated_at: str | None = None,
) -> dict:
    """The `--set` payload. Pure: every input comes from `ledger` and the keyword arguments."""
    if order not in ORDERS:
        raise FrameListError(f"--order must be one of {', '.join(ORDERS)}")
    captures = index_captures(ledger.captures)
    done = done_ids(ledger, rubric)
    noted = note_ids(ledger.notes, tuple(note_tags))
    audited = audit_ids(ledger.audit, tuple(audit_reasons))
    explicit = set(exclude_ids)
    rated_by_anyone = {
        record["capture_id"]
        for record in ledger.ratings
        if record.get("score") is not None and isinstance(record.get("capture_id"), str)
    }

    excluded = dict.fromkeys(EXCLUSION_KINDS, 0)
    pool = []
    for capture_id in sorted(captures):
        if capture_id in done:
            excluded["done"] += 1
        elif capture_id in noted:
            excluded["note"] += 1
        elif capture_id in audited:
            excluded["audit"] += 1
        elif capture_id in explicit:
            excluded["ids"] += 1
        else:
            pool.append(capture_id)

    if dedupe_identical:
        pool, dropped = dedupe(pool, captures)
        excluded["duplicate"] = len(dropped)

    ranks, counts = app_ranks(pool, captures, ledger.home_app)
    pool.sort(
        key=lambda capture_id: sort_key(capture_id, captures, ranks, counts, rated_by_anyone, order)
    )

    eligible = {
        "unrated": sum(1 for c in pool if c not in rated_by_anyone),
        "rated": sum(1 for c in pool if c in rated_by_anyone),
    }
    chunk_of = 1
    if chunk_size:
        chunk_of = max(1, -(-len(pool) // chunk_size))
        start = chunk_index * chunk_size
        pool = pool[start : start + chunk_size]
    if limit is not None:
        pool = pool[:limit]

    return {
        "captures": pool,
        "generated_at": generated_at or datetime.now().astimezone().isoformat(timespec="seconds"),
        "author": author,
        "rubric": rubric,
        "order": order,
        "chunk": {
            "size": chunk_size,
            "index": chunk_index,
            "of": chunk_of,
            "limit": limit,
        },
        "excluded": excluded,
        "counts": {
            "total": len(captures),
            "unrated": eligible["unrated"],
            "rated": eligible["rated"],
            "chunk": len(pool),
        },
    }


# --- writing --------------------------------------------------------------------------------------


def write_text(path: str, text: str, label: str) -> None:
    destination = Path(path)
    try:
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(text, encoding="utf-8")
    except OSError as exc:
        raise FrameListError(f"cannot write {label} {path}: {exc}") from exc


def write_json(path: str, payload: dict) -> None:
    write_text(path, json.dumps(payload, indent=1) + "\n", "the frame list")


def list_apps(payload: dict, captures: dict[str, dict]) -> list[dict]:
    """Frames per app in the written list, most first, ties by name."""
    counts = Counter(
        str(captures[capture_id].get("app") or "") for capture_id in payload["captures"]
    )
    return [
        {"app": app, "frames": frames}
        for app, frames in sorted(
            counts.items(), key=lambda item: (-item[1], item[0].casefold(), item[0])
        )
    ]


def summary_object(payload: dict, captures: dict[str, dict]) -> dict:
    """The `--json` summary: counts, per-app frames and the head of the list."""
    return {
        "counts": payload["counts"],
        "excluded": payload["excluded"],
        "apps": list_apps(payload, captures)[:10],
        "first_capture_ids": payload["captures"][:5],
        "author": payload["author"],
        "rubric": payload["rubric"],
        "order": payload["order"],
        "chunk": payload["chunk"],
        "generated_at": payload["generated_at"],
    }


def summary_text(payload: dict, captures: dict[str, dict]) -> str:
    """A short Markdown summary: the counts, the ten largest apps, the first five IDs."""
    counts = payload["counts"]
    excluded = payload["excluded"]
    chunk = payload["chunk"]
    written = counts["chunk"]
    lines = [
        f"# Frame list: {payload['author']}, {payload['rubric']}",
        "",
        f"- counts: {counts['total']} captures in the ledger; {counts['unrated']} unrated and "
        f"{counts['rated']} rated in the eligible pool; {written} written",
        f"- excluded: done {excluded['done']}, note {excluded['note']}, "
        f"audit {excluded['audit']}, ids {excluded['ids']}, duplicate {excluded['duplicate']}",
    ]
    if chunk["size"]:
        lines.append(
            f"- chunk {chunk['index'] + 1} of {chunk['of']} ({chunk['size']} per chunk)"
            + (f", limit {chunk['limit']}" if chunk["limit"] else "")
        )
    lines += [
        f"- order: {payload['order']}",
        f"- generated: {payload['generated_at']}",
        "",
        "## Apps in this list (top 10)",
        "",
        "| App | Frames |",
        "| --- | --- |",
    ]
    apps = list_apps(payload, captures)[:10]
    lines += [f"| {app['app'] or '(no app)'} | {app['frames']} |" for app in apps] or [
        "| (none) | 0 |"
    ]
    lines += ["", "## First 5 capture IDs", ""]
    lines += [f"- {capture_id}" for capture_id in payload["captures"][:5]] or ["- (none)"]
    return "\n".join(lines) + "\n"


def positive_int(value: str) -> int:
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError(f"must be 1 or more, got {value}")
    return number


def non_negative_int(value: str) -> int:
    number = int(value)
    if number < 0:
        raise argparse.ArgumentTypeError(f"must be 0 or more, got {value}")
    return number


def comma_list(value: str) -> tuple[str, ...]:
    return tuple(part.strip() for part in value.split(",") if part.strip())


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--tool", required=True, help="the ledger CLI, compare.py")
    parser.add_argument("--project", required=True, help="the ledger folder")
    parser.add_argument("--asset-root", help="permitted local evidence root")
    parser.add_argument("--author", required=True, help="the rater whose existing work is skipped")
    parser.add_argument("--rubric", default=DEFAULT_RUBRIC, help=f"default {DEFAULT_RUBRIC}")
    parser.add_argument(
        "--exclude-ids",
        action="append",
        metavar="FILE",
        help="a file of capture IDs to leave out; repeat it and every file's IDs are left out",
    )
    parser.add_argument(
        "--note-tags",
        type=comma_list,
        default=DEFAULT_NOTE_TAGS,
        help="open defect note tags to leave out (default " + ",".join(DEFAULT_NOTE_TAGS) + ")",
    )
    parser.add_argument("--no-note-exclusion", action="store_true", help="rate noted frames anyway")
    parser.add_argument(
        "--audit-reasons",
        type=comma_list,
        default=DEFAULT_AUDIT_REASONS,
        help="needs-audit reason codes to leave out (default "
        + ",".join(DEFAULT_AUDIT_REASONS)
        + ")",
    )
    parser.add_argument(
        "--no-audit-exclusion", action="store_true", help="keep audit-flagged frames"
    )
    parser.add_argument(
        "--dedupe-identical",
        action="store_true",
        help="keep one capture ID per original_sha256",
    )
    parser.add_argument("--order", choices=ORDERS, default="unrated-first")
    parser.add_argument("--chunk", type=positive_int, metavar="N", help="frames per chunk")
    parser.add_argument(
        "--chunk-index", type=non_negative_int, metavar="I", help="zero-based chunk"
    )
    parser.add_argument("--limit", type=positive_int, metavar="N", help="frames after chunking")
    parser.add_argument("--out", required=True, help='the --set file, {"captures": [...]}')
    parser.add_argument("--summary", help="a short Markdown summary to write")
    parser.add_argument("--json", action="store_true", help="print the summary as JSON")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if (args.chunk is None) != (args.chunk_index is None):
        print("frame_list: --chunk and --chunk-index go together", file=sys.stderr)
        return 2
    try:
        ledger = load_ledger(args.tool, args.project, args.author, args.asset_root)
        payload = build_list(
            ledger,
            author=args.author,
            rubric=args.rubric,
            exclude_ids=read_id_files(args.exclude_ids or []),
            note_tags=() if args.no_note_exclusion else args.note_tags,
            audit_reasons=() if args.no_audit_exclusion else args.audit_reasons,
            dedupe_identical=args.dedupe_identical,
            order=args.order,
            chunk_size=args.chunk,
            chunk_index=args.chunk_index or 0,
            limit=args.limit,
        )
        write_json(args.out, payload)
        captures = index_captures(ledger.captures)
        if args.summary:
            write_text(args.summary, summary_text(payload, captures), "the summary")
    except FrameListError as exc:
        print(f"frame_list: {exc}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(summary_object(payload, captures), indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
