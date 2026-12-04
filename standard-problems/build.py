#!/usr/bin/env python3
"""Build standard problems into the OJ batch-upload layout.

    ./run.sh build --all
    ./run.sh build lp_bsa01_count_range [...]

For each problem: run the reference on samples/ for the examples, render
statement.html with the red-gate-v1 template to <id>.pdf (and prove the math
rendered and the Thai survived into the PDF's text), run gen.py for the 10 inputs, compile
solution.cpp with the judge's flags and RUN it to produce every expected
output (outputs are never written by hand), then write dist/<id>/ and
rewrite dist/standard-problems.zip from everything in dist/.

Import layout (backend/services/batchUploadService.ts):

    <id>/config.json          problem_type "standard"
    <id>/<id>.pdf
    <id>/testcases/input/inputNN.txt
    <id>/testcases/output/outputNN.txt
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
import zipfile
from pathlib import Path

import sp
from sp import HarnessError, Meta, hh

REFERENCE_TIMEOUT_MS_MIN = 20_000
REFERENCE_TIME_WARN_FRACTION = 0.5
# The judge refuses a batch upload past these (backend ARCHIVE_LIMITS): 500 MiB uncompressed, 5000 entries.
ARCHIVE_MAX_BYTES = 500 * 1024 * 1024
ARCHIVE_MAX_ENTRIES = 5000


def generate_inputs(meta: Meta) -> None:
    input_dir, _ = sp.case_paths(meta)
    hh.reset_dir(input_dir)
    completed = subprocess.run([sys.executable, "gen.py", str(input_dir.resolve())], cwd=meta.source_dir,
                               capture_output=True, text=True, check=False)
    if completed.returncode != 0:
        raise HarnessError(f"{meta.id}: gen.py failed (exit {completed.returncode}): "
                           f"{(completed.stderr or completed.stdout).strip()[:800]}")
    expected = {hh.case_input_name(i) for i in range(1, sp.TESTCASE_COUNT + 1)}
    found = {p.name for p in input_dir.iterdir()}
    if found != expected:
        raise HarnessError(f"{meta.id}: gen.py must write exactly input01.txt..input{sp.TESTCASE_COUNT:02d}.txt "
                           f"(missing {sorted(expected - found)}, extra {sorted(found - expected)})")


def build_outputs(meta: Meta) -> list[dict]:
    input_dir, output_dir = sp.case_paths(meta)
    workspace = meta.work_dir / "reference"
    sp.compile_cpp(meta, meta.source_dir / "solution.cpp", workspace)
    hh.reset_dir(output_dir)
    timeout_ms = max(meta.time_limit_ms * 10, REFERENCE_TIMEOUT_MS_MIN)
    measurements = []
    for index in range(1, sp.TESTCASE_COUNT + 1):
        input_path = input_dir / hh.case_input_name(index)
        output_path = output_dir / hh.case_output_name(index)
        result = hh.run_program(workspace, sp.BINARY_NAME, input_path, timeout_ms, output_path,
                                workspace / f"stderr{index:02d}.txt")
        if result.timed_out:
            raise HarnessError(f"{meta.id}: the reference timed out on case {index} after {timeout_ms} ms")
        if result.exit_code != 0:
            stderr = result.stderr_path.read_text(encoding="utf-8", errors="replace").strip()
            raise HarnessError(f"{meta.id}: the reference exited {result.exit_code} on case {index}: {stderr[:600]}")
        if output_path.stat().st_size == 0:
            raise HarnessError(f"{meta.id}: the reference produced no output on case {index}")
        measurements.append({
            "case": index, "wall_ms": round(result.wall_ms, 1), "max_rss_mb": round(result.max_rss_mb, 1),
            "input_bytes": input_path.stat().st_size, "output_bytes": output_path.stat().st_size,
        })
    return measurements


def write_config(meta: Meta) -> None:
    config = {
        "id": meta.id,
        "title": meta.title,
        "author": meta.author,
        "time_limit_ms": meta.time_limit_ms,
        "memory_limit_mb": meta.memory_limit_mb,
        "categories": meta.categories,
        "difficulty": meta.difficulty,
        "collection": meta.collection,
        "problem_type": "standard",
    }
    hh.write_text(meta.dist_dir / "config.json", json.dumps(config, ensure_ascii=False, indent=2) + "\n")


def build_problem(problem_dir) -> dict:
    meta = sp.load_meta(problem_dir)
    print(f"==> {meta.id}")
    started = time.monotonic()
    hh.reset_dir(meta.work_dir)
    hh.reset_dir(meta.dist_dir)

    # Examples: the inputs are authored in samples/, the outputs are the reference's.
    sample_workspace = meta.work_dir / "samples"
    sp.compile_cpp(meta, meta.source_dir / "solution.cpp", sample_workspace)
    samples: list[tuple[str, str]] = []
    for sample_in in sp.sample_inputs(meta):
        out = sample_workspace / f"{sample_in.stem}.out"
        result = hh.run_program(sample_workspace, sp.BINARY_NAME, sample_in, 10_000, out,
                                sample_workspace / f"{sample_in.stem}.err")
        if result.exit_code != 0 or out.stat().st_size == 0:
            raise HarnessError(f"{meta.id}: the reference fails on samples/{sample_in.name} (exit {result.exit_code})")
        samples.append((sample_in.read_text(encoding="utf-8"), out.read_text(encoding="utf-8")))
        hh.write_text(meta.work_dir / f"sample{sample_in.stem}.in", samples[-1][0])
        hh.write_text(meta.work_dir / f"sample{sample_in.stem}.out", samples[-1][1])

    html_path = meta.work_dir / "statement.html"
    hh.write_text(html_path, sp.statement_html(meta, sp.assemble_statement(meta, samples)))
    pdf_path = meta.dist_dir / f"{meta.id}.pdf"
    sp.render_pdf(meta, html_path, pdf_path)
    thai_probe = sp.assert_statement_survived(meta, pdf_path)
    print(f"    statement.pdf  {hh.human_bytes(pdf_path.stat().st_size)}  "
          f"(red-gate-v1; math rendered; Thai \"{thai_probe}\" found in the PDF text)")

    generate_inputs(meta)
    measurements = build_outputs(meta)
    write_config(meta)

    slowest = max(measurements, key=lambda entry: entry["wall_ms"])
    testcase_bytes = sum(entry["input_bytes"] + entry["output_bytes"] for entry in measurements)
    summary = {"id": meta.id, "built_in_s": round(time.monotonic() - started, 1), "cases": measurements}
    hh.write_text(meta.work_dir / "build.json", json.dumps(summary, indent=2) + "\n")
    print(f"    testcases      {sp.TESTCASE_COUNT} cases, {hh.human_bytes(testcase_bytes)}")
    print(f"    reference      slowest case {slowest['case']}: {slowest['wall_ms']:.0f} ms of {meta.time_limit_ms} ms, "
          f"peak {max(e['max_rss_mb'] for e in measurements):.0f} MB of {meta.memory_limit_mb} MB")
    if slowest["wall_ms"] > meta.time_limit_ms * REFERENCE_TIME_WARN_FRACTION:
        print("    WARNING: the reference uses more than half the time limit on this machine")
    if testcase_bytes > hh.TESTCASE_BYTES_BUDGET:
        print(f"    WARNING: {hh.human_bytes(testcase_bytes)} of testcases exceeds the per-problem budget")
    return summary


def write_zip(archive: Path, ids: list[str] | None) -> None:
    """Zip dist/<id>/ for each id (None = every built problem in dist/) into archive."""
    if ids is None:
        names = sorted(p.name for p in sp.DIST_DIR.iterdir()
                       if p.is_dir() and not p.name.startswith(".") and (p / "config.json").is_file())
    else:
        names = list(dict.fromkeys(ids))
        for name in names:
            if not (sp.DIST_DIR / name / "config.json").is_file():
                raise HarnessError(f"not built: {name}")
    if not names:
        raise HarnessError("nothing to zip: dist/ has no built problem")
    files = [path for name in names for path in sorted((sp.DIST_DIR / name).rglob("*")) if path.is_file()]
    total = sum(path.stat().st_size for path in files)
    if len(files) > ARCHIVE_MAX_ENTRIES:
        raise HarnessError(f"{len(files)} entries exceeds the judge's {ARCHIVE_MAX_ENTRIES}-entry archive limit")
    if total > ARCHIVE_MAX_BYTES:
        raise HarnessError(f"{hh.human_bytes(total)} uncompressed exceeds the judge's "
                           f"{hh.human_bytes(ARCHIVE_MAX_BYTES)} archive limit")
    archive.parent.mkdir(parents=True, exist_ok=True)
    archive.unlink(missing_ok=True)
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as zip_file:
        for path in files:
            zip_file.write(path, path.relative_to(sp.DIST_DIR).as_posix())
    print(f"==> {archive.relative_to(sp.ROOT).as_posix()}  {hh.human_bytes(archive.stat().st_size)}  "
          f"({len(names)} problem(s): {', '.join(names)})")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Build standard problems into the batch-upload layout.")
    parser.add_argument("problems", nargs="*")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--no-zip", action="store_true",
                        help="skip rewriting dist/standard-problems.zip (for several builds running at once)")
    parser.add_argument("--zip", metavar="PATH",
                        help="write only the named problems (all with --all) to PATH, relative to standard-problems/, "
                             "and leave dist/standard-problems.zip alone")
    args = parser.parse_args(argv)
    if args.zip and args.no_zip:
        parser.error("--zip and --no-zip contradict each other")
    try:
        hh.require_container()
        sp.DIST_DIR.mkdir(parents=True, exist_ok=True)
        sp.WORK_DIR.mkdir(parents=True, exist_ok=True)
        zip_path = None
        if args.zip:
            zip_path = (sp.ROOT / args.zip).resolve()
            if not zip_path.is_relative_to(sp.ROOT.resolve()):
                raise HarnessError(f"--zip {args.zip}: the path must be inside standard-problems/")
            if zip_path == (sp.DIST_DIR / sp.ZIP_NAME).resolve():
                raise HarnessError(f"--zip {args.zip}: that is the default archive; omit --zip to write it")
        # Path() drops a trailing slash (shell completion adds one), so lp_a/ and lp_a dedupe to one id.
        ids = list(dict.fromkeys(Path(problem).as_posix() for problem in args.problems))
        problem_dirs = sp.resolve_problem_dirs([] if args.all else ids)
        if zip_path is not None:
            for problem_dir in problem_dirs:
                if zip_path.is_relative_to((sp.DIST_DIR / problem_dir.name).resolve()):
                    raise HarnessError(f"--zip {args.zip}: the path is inside dist/{problem_dir.name}/, "
                                       "which the build rewrites; put the archive elsewhere")
        for problem_dir in problem_dirs:
            build_problem(problem_dir)
        if args.zip:
            write_zip(zip_path, [p.name for p in problem_dirs])
        elif not args.no_zip:
            write_zip(sp.DIST_DIR / sp.ZIP_NAME, None)
    except HarnessError as error:
        print(f"\nBUILD FAILED: {error}", file=sys.stderr)
        return 1
    print("\nbuild ok")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
