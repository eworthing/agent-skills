#!/usr/bin/env python3
"""Standalone selftest for frame_list.py. Run directly; exit 0 = pass.

Builds Ledger fixtures directly, so nothing here runs the ledger CLI: `build_list()` is pure.
"""

from __future__ import annotations

import importlib.util
import json
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("frame_list", HERE / "frame_list.py")
assert _spec is not None
assert _spec.loader is not None
fl = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fl)

RUBRIC = fl.DEFAULT_RUBRIC


def cap(capture_id: str, app: str = "App", image: str | None = None) -> dict:
    row = {"capture_id": capture_id, "app": app}
    if image:
        row["original_sha256"] = image
    return row


def rating(capture_id: str, score: int | None = 7, rubric: str | None = None) -> dict:
    row = {"capture_id": capture_id, "score": score}
    if rubric:
        row["v2"] = {"rubric_version": rubric}
    return row


def ledger(captures, ratings=(), done=(), notes=(), audit=(), home_app="Home") -> fl.Ledger:
    return fl.Ledger(
        captures=list(captures),
        ratings=list(ratings),
        done_ratings=list(done),
        notes=list(notes),
        audit=list(audit),
        home_app=home_app,
    )


def build(data: fl.Ledger, **kwargs) -> dict:
    kwargs.setdefault("author", "author-a")
    kwargs.setdefault("rubric", RUBRIC)
    kwargs.setdefault("generated_at", "2026-11-20T00:00:00+00:00")
    return fl.build_list(data, **kwargs)


def note(capture_id: str, *tags: str) -> dict:
    return {
        "kind": "defect",
        "tags": list(tags),
        "target": {"type": "capture", "capture_id": capture_id},
    }


def audit(capture_id: str, *codes: str) -> dict:
    return {
        "capture_id": capture_id,
        "reasons": [{"code": code, "detail": "selftest"} for code in codes],
    }


def main() -> int:
    failures = []

    def expect(label: str, got, want) -> None:
        if got != want:
            failures.append(f"{label}: got {got!r}, expected {want!r}")

    # --- done: a v1 rating is never done; a usable v2 under --rubric is ---------------------------
    data = ledger(
        [cap("v1"), cap("v2"), cap("old"), cap("none")],
        ratings=[rating("v1"), rating("v2"), rating("old")],
        done=[
            {"capture_id": "v1", "score": 7, "extra": {"run": RUBRIC}},  # v1, no v2
            rating("v2", rubric=RUBRIC),
            rating("old", rubric="rubric-3.2.0"),
        ],
    )
    result = build(data)
    expect("done: v2 only", result["captures"], ["none", "old", "v1"])
    expect("done: counted", result["excluded"]["done"], 1)
    result = build(data, rubric="rubric-3.2.0")
    expect("done: another rubric", result["captures"], ["none", "v1", "v2"])
    expect("done: another rubric counted", result["excluded"]["done"], 1)

    # --- withdrawal: score null is not a rating ---------------------------------------------------
    data = ledger(
        [cap("withdrawn"), cap("scored"), cap("fresh")],
        ratings=[rating("withdrawn", score=None), rating("scored")],
    )
    withdrawn = build(data)
    expect("withdrawal: unrated", withdrawn["counts"]["unrated"], 2)
    expect("withdrawal: rated", withdrawn["counts"]["rated"], 1)
    expect("withdrawal: order", withdrawn["captures"], ["fresh", "withdrawn", "scored"])

    # --- exclusions: each kind its own capture, an overlap counted once ---------------------------
    data = ledger(
        [cap(k) for k in ("keep", "noted", "audited", "listed", "overlap", "plain-note")],
        notes=[
            note("noted", "wrong-case"),
            note("overlap", "retake", "design-defect"),
            note("plain-note", "design-defect"),
        ],
        audit=[audit("audited", "unfocused-window"), audit("overlap", "unfocused-window")],
    )
    result = build(data, exclude_ids={"listed", "overlap"})
    expect("exclusions: remaining", result["captures"], ["keep", "plain-note"])
    expect(
        "exclusions: counts",
        result["excluded"],
        {"note": 2, "audit": 1, "ids": 1, "duplicate": 0, "done": 0},
    )
    overlaps = build(data, exclude_ids={"listed", "overlap"})["excluded"]
    expect("exclusions: sum once", sum(overlaps.values()), 4)
    result = build(data, exclude_ids={"listed", "overlap"}, note_tags=(), audit_reasons=())
    expect(
        "exclusions: off by flag", result["captures"], ["audited", "keep", "noted", "plain-note"]
    )
    expect("exclusions: off counted", result["excluded"]["ids"], 2)

    # --- order: unrated bucket, home app, then eligible frames ------------------------------------
    data = ledger(
        [
            cap("home-u2", "Home"),
            cap("home-u1", "Home"),
            cap("big-u1", "Big"),
            cap("big-u2", "Big"),
            cap("big-u3", "Big"),
            cap("small-u1", "Small"),
            cap("big-r1", "Big"),
            cap("home-r1", "Home"),
            cap("small-r1", "Small"),
        ],
        ratings=[rating("big-r1"), rating("home-r1"), rating("small-r1")],
    )
    expect(
        "order: unrated-first",
        build(data)["captures"],
        [
            "home-u1",
            "home-u2",
            "big-u1",
            "big-u2",
            "big-u3",
            "small-u1",
            "home-r1",
            "big-r1",
            "small-r1",
        ],
    )
    expect(
        "order: app",
        build(data, order="app")["captures"],
        [
            "home-r1",
            "home-u1",
            "home-u2",
            "big-r1",
            "big-u1",
            "big-u2",
            "big-u3",
            "small-r1",
            "small-u1",
        ],
    )
    expect(
        "order: none",
        build(data, order="none")["captures"],
        sorted(c["capture_id"] for c in data.captures),
    )

    # --- chunk: zero-based and stable, with --limit applied after it ------------------------------
    data = ledger([cap(f"c{number:02d}", "Solo") for number in range(10)])
    full = build(data)
    expect("chunk: full", full["captures"], [f"c{number:02d}" for number in range(10)])
    expect(
        "chunk: none requested", full["chunk"], {"size": None, "index": 0, "of": 1, "limit": None}
    )
    second = build(data, chunk_size=3, chunk_index=1)
    expect("chunk: second", second["captures"], ["c03", "c04", "c05"])
    expect("chunk: shape", second["chunk"], {"size": 3, "index": 1, "of": 4, "limit": None})
    expect(
        "chunk: stable", build(data, chunk_size=3, chunk_index=1)["captures"], second["captures"]
    )
    expect(
        "chunk: counts are the pool",
        second["counts"],
        {
            "total": 10,
            "unrated": 10,
            "rated": 0,
            "chunk": 3,
        },
    )
    limited = build(data, chunk_size=3, chunk_index=1, limit=2)
    expect("limit: after chunk", limited["captures"], ["c03", "c04"])
    expect("limit: counted", limited["counts"]["chunk"], 2)
    expect("chunk: past the end", build(data, chunk_size=3, chunk_index=9)["captures"], [])

    # --- dedupe: one ID per image hash, deterministic by capture ID ------------------------------
    data = ledger(
        [
            cap("z2", "A", image="hash-a"),
            cap("z1", "A", image="hash-a"),
            cap("z3", "A", image="hash-a"),
            cap("y1", "A", image="hash-b"),
            cap("solo-1", "A"),
            cap("solo-2", "A"),
        ]
    )
    deduped = build(data, dedupe_identical=True)
    expect("dedupe: keeps the first ID", deduped["captures"], ["solo-1", "solo-2", "y1", "z1"])
    expect("dedupe: counted", deduped["excluded"]["duplicate"], 2)
    expect("dedupe: off", len(build(data)["captures"]), 6)
    kept = ledger(
        [
            cap("z1", "A", image="hash-a"),
            cap("z2", "A", image="hash-a"),
            cap("z3", "A", image="hash-a"),
            cap("y1", "A", image="hash-b"),
        ],
        done=[rating("z1", rubric=RUBRIC)],
    )
    survivor = build(kept, dedupe_identical=True)
    expect("dedupe: keeper already done", survivor["captures"], ["y1", "z2"])
    expect("dedupe: done still counted", survivor["excluded"]["done"], 1)
    expect("dedupe: duplicate still counted", survivor["excluded"]["duplicate"], 1)

    # --- output: the --set shape, the summary and the input errors --------------------------------
    data = ledger([cap("b", "Big"), cap("a", "Home")], home_app="Home")
    result = build(data)
    with tempfile.TemporaryDirectory() as folder:
        out = Path(folder) / "frames-all.json"
        fl.write_json(str(out), result)
        written = json.loads(out.read_text(encoding="utf-8"))
        expect("output: --set shape", isinstance(written.get("captures"), list), True)
        expect(
            "output: every ID a string",
            all(isinstance(i, str) for i in written["captures"]),
            True,
        )
        expect("output: generated_at", written["generated_at"], "2026-11-20T00:00:00+00:00")
        summary = fl.summary_object(result, fl.index_captures(data.captures))
        expect(
            "summary: apps",
            summary["apps"],
            [{"app": "Big", "frames": 1}, {"app": "Home", "frames": 1}],
        )
        expect("summary: first ids", summary["first_capture_ids"], ["a", "b"])
        text = fl.summary_text(result, fl.index_captures(data.captures))
        if "First 5 capture IDs" not in text or "| Big | 1 |" not in text:
            failures.append("summary: text missing its app table or capture IDs")
        ids_file = Path(folder) / "exclude.txt"
        ids_file.write_text("# a comment\na\n\nb\n", encoding="utf-8")
        expect("exclude-ids: lines", fl.read_ids(str(ids_file)), {"a", "b"})
        second = Path(folder) / "exclude-2.json"
        second.write_text('{"captures": ["c"]}', encoding="utf-8")
        expect(
            "exclude-ids: files united",
            fl.read_id_files([str(ids_file), str(second)]),
            {"a", "b", "c"},
        )
        parsed = fl.build_parser().parse_args(
            [
                "--tool",
                "t",
                "--project",
                "p",
                "--author",
                "x",
                "--out",
                "o",
                "--exclude-ids",
                str(ids_file),
                "--exclude-ids",
                str(second),
            ]
        )
        expect(
            "exclude-ids: repeated flag keeps both",
            parsed.exclude_ids,
            [str(ids_file), str(second)],
        )
        try:
            fl.read_json(Path(folder) / "missing.json", "captures.json")
            failures.append("read_json: a missing file did not raise FrameListError")
        except fl.FrameListError:
            pass
        try:
            fl.index_captures([{"app": "no-id"}])
            failures.append("index_captures: a row without capture_id did not raise")
        except fl.FrameListError:
            pass
        try:
            build(data, order="random")
            failures.append("build_list: an unknown --order did not raise")
        except fl.FrameListError:
            pass

    # --- empty: nothing left still writes an empty list and exits 0 ------------------------------
    done_all = ledger(
        [cap("a"), cap("b")], done=[rating("a", rubric=RUBRIC), rating("b", rubric=RUBRIC)]
    )
    expect("empty: no captures", build(done_all)["captures"], [])
    expect("empty: counted", build(done_all)["excluded"]["done"], 2)

    for message in failures:
        print(f"FAIL {message}")
    print("selftest: OK" if not failures else f"selftest: {len(failures)} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
