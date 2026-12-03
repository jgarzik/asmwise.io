#!/usr/bin/env python3
"""Regenerate DIAGNOSTIC_DEMOS in src/data/content.ts from real asmwise output.

The demo sources live in scripts/demos/. This script runs the real assembler on each one,
checks that every "broken" file fails with the expected code and every "fixed" file passes,
and writes the captured diagnostics into content.ts. Run `npm run format` afterwards.

Usage: python3 scripts/gen_demos.py /path/to/asmwise
"""
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / "scripts" / "demos"
CONTENT = ROOT / "src" / "data" / "content.ts"
BIN = ""

DEMOS = [
    dict(
        id="callee-saved",
        code="E0403",
        title="Callee-Saved Restore",
        specRule="r[aw.stack.callee_saved]",
        broken="err_callee_saved.aw",
        fixed="safe_callee_saved.aw",
        summary=(
            "Tracks which register's entry value each register and stack slot holds, so "
            "restoring callee-saved registers in the wrong order is caught at every ret "
            "and tail jump."
        ),
        fixedLine=6,
        fixNote=(
            "Popping in the reverse order of the pushes restores each register from its own "
            "slot. Saves through another register or a known stack slot are accepted too."
        ),
    ),
    dict(
        id="clobber",
        code="E0501",
        title="Register Clobber",
        specRule="r[aw.live.clobber_invalidation]",
        broken="err_clobber.aw",
        fixed="safe_clobber.aw",
        summary=(
            "Detects reading a caller-saved register (rcx) whose value a call may have "
            "overwritten."
        ),
        fixedLine=4,
        fixNote=(
            "Binding len to callee-saved rbx keeps it across the call. frame(auto) saves "
            "only rbp, so rbx must be saved and restored explicitly (save / restore); the "
            "stack check verifies it."
        ),
    ),
    dict(
        id="flags",
        code="E0502",
        title="CPU Flag Clobber",
        specRule="r[aw.flags.handle_clobber]",
        broken="err_flags_clobbered.aw",
        fixed="safe_flags.aw",
        summary=(
            "Flags bound to a named handle are tracked per bit; a branch on the handle after "
            "an instruction overwrote the bits it needs is rejected."
        ),
        fixedLine=3,
        fixNote="lea a, [a + 1] leaves RFLAGS untouched, so flag handle f is still valid at je f, .eq.",
    ),
    dict(
        id="ownership",
        code="E0600",
        title="Ownership Leak",
        specRule="r[aw.own.linear_no_leak]",
        broken="err_ownership_leak.aw",
        fixed="safe_ownership.aw",
        summary=(
            "An owned<T> result must be consumed or returned on every path out of the "
            "function."
        ),
        fixedLine=7,
        fixNote="Passing rax to a consume<Res> parameter of a typed call discharges the obligation before returning.",
    ),
    dict(
        id="stack",
        code="E0401",
        title="Stack Imbalance",
        specRule="r[aw.stack.merge_depth]",
        broken="err_stack_merge.aw",
        fixed="safe_stack_merge.aw",
        summary="Paths that meet at a label must agree on the stack depth.",
        fixedLine=7,
        fixNote="Both paths reach .done with the same depth and restore rbx before ret.",
    ),
]


def ts_str(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def ts_tpl(s: str) -> str:
    return "`" + s.replace("\\", "\\\\").replace("`", "\\`").replace("${", "\\${") + "`"


def main() -> int:
    global BIN
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    BIN = str(pathlib.Path(sys.argv[1]).resolve())
    parts = []
    for d in DEMOS:
        broken_src = (SITE / d["broken"]).read_text().rstrip("\n")
        fixed_src = (SITE / d["fixed"]).read_text().rstrip("\n")
        bad = subprocess.run([BIN, "--check", d["broken"]], cwd=SITE, capture_output=True, text=True)
        good = subprocess.run([BIN, "--check", d["fixed"]], cwd=SITE, capture_output=True, text=True)
        if bad.returncode == 0 or f"[{d['code']}]" not in bad.stderr:
            print(f"broken demo {d['broken']} did not produce {d['code']}", file=sys.stderr)
            return 1
        if good.returncode != 0 or good.stderr.strip():
            print(f"fixed demo {d['fixed']} is not clean:\n{good.stderr}", file=sys.stderr)
            return 1
        out = bad.stderr.rstrip("\n")
        m = re.search(r"--> " + re.escape(d["broken"]) + r":(\d+):", out)
        broken_line = int(m.group(1)) if m else 1
        parts.append(
            "  {\n"
            f"    id: {ts_str(d['id'])},\n"
            f"    code: {ts_str(d['code'])},\n"
            f"    title: {ts_str(d['title'])},\n"
            f"    specRule: {ts_str(d['specRule'])},\n"
            f"    brokenFilename: {ts_str(d['broken'])},\n"
            f"    fixedFilename: {ts_str(d['fixed'])},\n"
            f"    summary: {ts_str(d['summary'])},\n"
            f"    brokenCode: {ts_tpl(broken_src)},\n"
            f"    brokenLine: {broken_line},\n"
            f"    diagnosticOutput: {ts_tpl(out)},\n"
            f"    fixedCode: {ts_tpl(fixed_src)},\n"
            f"    fixedLine: {d['fixedLine']},\n"
            f"    fixNote: {ts_str(d['fixNote'])},\n"
            "  },\n"
        )
    block = (
        "// Generated by scripts/gen_demos.py from scripts/demos/*.aw and real `asmwise --check`\n"
        "// output. Do not edit by hand; rerun the script when the demos or diagnostics change.\n"
        "export const DIAGNOSTIC_DEMOS: DiagnosticDemo[] = [\n" + "".join(parts) + "];\n"
    )
    text = CONTENT.read_text()

    # The "taste" example must pass the checker and match scripts/demos/item_new.aw.
    taste = (SITE / "item_new.aw").read_text().rstrip("\n")
    t = subprocess.run([BIN, "--check", "item_new.aw"], cwd=SITE, capture_output=True, text=True)
    if t.returncode != 0 or t.stderr.strip():
        print(f"item_new.aw is not clean:\n{t.stderr}", file=sys.stderr)
        return 1
    if "export const TASTE_CODE = " + ts_tpl(taste) + ";" not in text:
        print("TASTE_CODE in content.ts differs from scripts/demos/item_new.aw", file=sys.stderr)
        return 1

    marker = "// Generated by scripts/gen_demos.py"
    start = text.find(marker)
    if start < 0:
        start = text.index("export const DIAGNOSTIC_DEMOS")
    end = text.index("export const ASM2AW_LEGACY_NASM")
    CONTENT.write_text(text[:start] + block + "\n" + text[end:])
    print(f"wrote {len(DEMOS)} demos")
    return 0


if __name__ == "__main__":
    sys.exit(main())
