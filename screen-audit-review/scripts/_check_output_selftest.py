#!/usr/bin/env python3
"""Standalone selftest for check_output.py. Run directly; exit 0 = pass."""

from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("check_output", HERE / "check_output.py")
assert _spec is not None
assert _spec.loader is not None
co = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(co)

BATCH = [{"capture_id": "a"}, {"capture_id": "b"}]
DEFECT = {
    "kind": "defect",
    "severity": "low",
    "tag": "truncation",
    "text": "Title cut mid-word. To raise this: wrap it to two lines (clarity).",
    "evidence": "Final Count…",
}
REASON = "Clear board. To raise this: label the icons (+1, clarity)."
STATUS = "\n".join(
    f"{k}: {'yes' if k in ('apply', 'validate_ok') else '3'}" for k in co.STATUS_KEYS
)


def capture(*argv: str) -> tuple[int, str, str]:
    """Run the checker; return its exit code, stdout and stderr."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = co.main(list(argv))
    return code, out.getvalue(), err.getvalue()


def run(*argv: str) -> tuple[int, str]:
    """Exit code and stdout plus stderr."""
    code, out, err = capture(*argv)
    return code, out + err


def run_stdout(*argv: str) -> tuple[int, str]:
    """Exit code and stdout only (for --json and --quiet)."""
    code, out, _ = capture(*argv)
    return code, out


def write(tmp: Path, name: str, data: object) -> str:
    path = tmp / name
    path.write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf-8")
    return str(path)


def main() -> int:
    failures = []

    def expect(label: str, got: int, want: int) -> None:
        if got != want:
            failures.append(f"{label}: exit {got}, expected {want}")

    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        batch = write(tmp, "batch.json", BATCH)
        good_f = write(tmp, "f.json", [{"capture_id": "a", "findings": [DEFECT]}])
        strengths = write(tmp, "s.json", [{"capture_id": "b", "text": "Clear.", "evidence": "x"}])
        expect("findings pass", run("findings", batch, good_f, "--strengths", strengths)[0], 0)
        expect("findings missing item", run("findings", batch, good_f)[0], 1)
        no_lead = dict(DEFECT, text="Title cut mid-word, which slows the operator.")
        bad_f = write(tmp, "bf.json", [{"capture_id": "a", "findings": [no_lead]}, "junk"])
        code, out = run("findings", batch, bad_f, "--strengths", strengths)
        expect("findings bad", code, 1)
        if "not a JSON object" not in out or "without 'To raise this:'" not in out:
            failures.append(
                "findings bad: expected both the junk record and the missing lead-in reported"
            )
        prefix_batch = write(tmp, "prefix-batch.json", [{"capture_id": c} for c in ("s1", "s10")])
        malformed = write(
            tmp,
            "malformed.json",
            [
                {"capture_id": ["s1"], "findings": [DEFECT]},
                {"capture_id": "s10", "findings": [DEFECT]},
            ],
        )
        code, output = run_stdout("findings", prefix_batch, malformed, "--json")
        expect("unhashable capture ID is a validation failure", code, 1)
        if "capture_id missing or not a string" not in output or json.loads(output)["passed"] != [
            "s10"
        ]:
            failures.append("malformed finding: expected an ID problem and a passed peer")
        prefix_ratings = write(
            tmp,
            "prefix-ratings.json",
            [
                {"capture_id": "s1", "score": 7, "reason": REASON},
                {"capture_id": "s10", "score": 0, "reason": REASON},
            ],
        )
        code, output = run_stdout("ratings", prefix_batch, prefix_ratings, "--json")
        expect("prefix IDs with one bad rating fail the batch", code, 1)
        if json.loads(output)["passed"] != ["s1"]:
            failures.append("prefix IDs: the clean prefix should pass")
        good_r = write(
            tmp, "r.json", [{"capture_id": c, "score": 7, "reason": REASON} for c in "ab"]
        )
        expect("ratings pass", run("ratings", batch, good_r)[0], 0)
        bad_r = write(
            tmp,
            "br.json",
            [{"capture_id": "a", "score": 11, "reason": "x" * 450, "created_at": "now"}, ["x"]],
        )
        code, out = run("ratings", batch, bad_r)
        expect("ratings bad", code, 1)
        for needle in (
            "not rated",
            "integer 1 to 10",
            "at most 400",
            "created_at",
            "not a JSON object",
        ):
            if needle not in out:
                failures.append(f"ratings bad: '{needle}' not reported")
        flat = write(tmp, "flat.json", [{"capture_id": "a", "score": 5, "reason": REASON}] * 8)
        if "every score is equal" not in run("ratings", batch, flat)[1]:
            failures.append("ratings flat: equal scores not reported")
        expect("status pass", run("status", write(tmp, "st.txt", STATUS))[0], 0)
        expect("status missing", run("status", write(tmp, "st2.txt", "mode: x"))[0], 1)
        expect("unreadable input", run("ratings", batch, str(tmp / "nope.json"))[0], 2)
        expect("bad batch", run("ratings", write(tmp, "bb.json", {"x": 1}), good_r)[0], 2)
        bad_type = write(
            tmp, "bt.json", [{"capture_id": "a", "findings": [dict(DEFECT, tag=["x"])]}]
        )
        if (
            "tag must be a string"
            not in run("findings", batch, bad_type, "--strengths", strengths)[1]
        ):
            failures.append("findings type: non-string tag not reported")
        mine = write(tmp, "mine.json", [{"capture_id": "a", "score": 7}])
        if "already rated" not in run("ratings", batch, good_r, "--existing", mine)[1]:
            failures.append("ratings existing: repeat not reported")
        notes = write(
            tmp, "notes.json", [{"target": {"capture_id": "a"}, "text": "[low] " + DEFECT["text"]}]
        )
        if (
            "already registered"
            not in run("findings", batch, good_f, "--strengths", strengths, "--existing", notes)[1]
        ):
            failures.append("findings existing: repeat not reported")
        sw = write(
            tmp,
            "sw.json",
            [
                {
                    "capture_id": c,
                    "score": 7,
                    "reason": "Sheet: 'Hide explicit' on, two rows. " + REASON,
                }
                for c in "ab"
            ],
        )
        if "crop box" not in run("ratings", batch, sw)[1]:
            failures.append("ratings: switch state without a crop box not reported")
        swc = write(
            tmp,
            "swc.json",
            [
                {
                    "capture_id": c,
                    "score": 7,
                    "reason": "Sheet: 'Hide explicit' on (crop 10,20,80,40: knob right, tinted track). "
                    + REASON,
                }
                for c in "ab"
            ],
        )
        expect("ratings switch with crop", run("ratings", batch, swc)[0], 0)
        cb = write(
            tmp,
            "cb.json",
            [
                {"capture_id": "a", "code_facts": {"switches": [{"state": "on"}]}},
                {"capture_id": "b", "code_facts": {"switches": [{"state": "unknown"}]}},
            ],
        )
        cited = "Sheet: 'Hide explicit' on (code: knob right, tinted track). " + REASON
        cr = write(tmp, "cr.json", [{"capture_id": c, "score": 7, "reason": cited} for c in "ab"])
        out = run("ratings", cb, cr)[1]
        if "a: switch state" in out or "b: switch state" not in out:
            failures.append("code citation: allowed only where code read every switch definitely")
        for label, bad in (("Clipped Bottom Row", True), ("clipped-bottom-row", False)):
            item = dict(DEFECT, tag="unlisted-defect", label=label)
            fu = write(tmp, "fu.json", [{"capture_id": "a", "findings": [item]}])
            if ("needs a label" in run("findings", batch, fu, "--strengths", strengths)[1]) != bad:
                failures.append(f"unlisted-defect label {label!r}: wrong verdict")
        code, out = run("ratings", batch, good_r, "--verbose")
        if out.count("ok ") != 2 or "(2 ratings, scores 7 to 7)" not in out:
            failures.append("verbose: expected two ok lines and the summary")
        bad_status = STATUS.replace("apply: yes", "apply: maybe").replace(
            "rejected: 3", "rejected: none"
        )
        out = run("status", write(tmp, "st3.txt", bad_status))[1]
        if "apply must be yes or no" not in out or "rejected must give a number" not in out:
            failures.append("status values: bad apply or count not reported")
        code, out = run_stdout("--json", "ratings", batch, bad_r)
        problems = json.loads(out)["problems"]
        if not problems or not all(p.get("fix") for p in problems):
            failures.append("json problems: each needs a message and a fix")
        code, out = run_stdout("--json", "ratings", write(tmp, "nb.json", [{"x": 1}]), good_r)
        if code != 2 or json.loads(out).get("ok") is not False:
            failures.append("json input error: expected one JSON object and exit 2")
        code, out = run_stdout("--json", "ratings", batch, good_r)
        if code != 0 or json.loads(out).get("ok") is not True:
            failures.append("json output: expected ok true")
        code, out = run_stdout("ratings", batch, bad_r, "--quiet")
        if out.count("\n") != 1:
            failures.append("quiet: expected one line")

    refs = HERE.parent / "references"
    handback = (refs / "handback.md").read_text(encoding="utf-8")
    for key in co.STATUS_KEYS:
        if f"`{key}`" not in handback:
            failures.append(f"drift: status key {key} not in references/handback.md")
    lead_ins = (refs / "lead-ins.md").read_text(encoding="utf-8")
    for token in (co.RAISE, co.SURE):
        if token not in lead_ins:
            failures.append(f"drift: lead-in {token!r} not in references/lead-ins.md")
    findings_ref = (refs / "findings.md").read_text(encoding="utf-8")
    for word in sorted(co.KINDS | co.SEVERITIES):
        if f"`{word}`" not in findings_ref:
            failures.append(f"drift: {word} not in references/findings.md")
    for f in failures:
        print(f"FAIL {f}")
    print("selftest: OK" if not failures else f"selftest: {len(failures)} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
