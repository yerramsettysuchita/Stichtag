"""Final clean-ups on the finished run (DECISIONS D81). Run from the repository root after refine:
  python code/tools_dev/finalize.py --agent-rerun auto            re-run, agent on, the cases whose agent fell back on an
                                                                  infrastructure error (e.g. the spend-file PermissionError)
  python code/tools_dev/finalize.py --agent-rerun case_1,case_2   re-run exactly these cases (e.g. the vision group)
  python code/tools_dev/finalize.py --apply-refine                apply refine's processed rows (code/runs/refine_rows.jsonl)
  python code/tools_dev/finalize.py --writer-rerun                re-run only the writer on rows that used the template,
                                                                  reusing each case's recorded agent judgments
Each replaced row must pass the invariants and schema checks; every row is checked again and output.csv is rewritten
only if all 500 pass and the output contract holds (the previous file is kept in code/runs/). Prints counts and cost.
"""
import json
import shutil
import sys
from pathlib import Path

CODE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CODE))
import refine  # noqa: E402
import run_all  # noqa: E402
from stichtag.agent import llm, parallel  # noqa: E402
from stichtag.quality import writer  # noqa: E402
from stichtag.core import fsutil  # noqa: E402
from stichtag.core.output import check_file, write_rows  # noqa: E402

INFRA = ("PermissionError", "Access is denied", "unreachable", "HTTP 5")


def template_rows(ids):
    return [c for c in ids if (next((x for x in refine.read_lines(run_all.TRACES / f"{c}.jsonl") if x.get("type") == "writer"), {})
                               .get("writer_fallback"))]


def agent_rerun(case_id):
    row, trace = run_all.solve(case_id)
    return case_id, row, trace


def writer_rerun(item):
    case_id, row = item
    lines = refine.read_lines(run_all.TRACES / f"{case_id}.jsonl")
    try:
        new, w = writer.write(case_id, row, refine.as_trace(lines))
    finally:
        llm.set_deadline(None)
    return case_id, new, w, lines


def main(argv):
    ids = run_all.scored_ids()
    rows = {r["case_id"]: r for r in refine.auditor_rows(run_all.OUTPUT)}
    start_cost, n = llm.openrouter.spend()["total_usd"], parallel.workers(argv)
    before_templates = len(template_rows(ids))
    if "--apply-refine" in argv:  # refine's processed rows (it refused to write output.csv while one row still failed)
        done = [json.loads(x) for x in (CODE / "runs" / "refine_rows.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
        rows.update({d["case_id"]: d["row"] for d in done})
        print(f"applied {len(done)} refined rows from code/runs/refine_rows.jsonl")
    if "--agent-rerun" in argv:
        which = argv[argv.index("--agent-rerun") + 1]
        cases = [c for c in ids if any(k in str(refine.auditor.head(refine.read_lines(run_all.TRACES / f"{c}.jsonl"))
                                                .get("fallback_reason") or "") for k in INFRA)] if which == "auto" else which.split(",")
        print(f"agent rerun of {len(cases)} cases: {cases}")
        for case_id, row, trace in parallel.pmap(agent_rerun, cases, n):
            ok = not run_all.row_problems(row)
            print(f"  {case_id}: agent-led {not trace.get('fallback')}, row checks {'pass' if ok else 'FAIL'}")
            if ok:
                rows[case_id] = row
                run_all.save_trace(case_id, trace, run_all.TRACES)
    if "--writer-rerun" in argv:
        cases = template_rows(ids)
        print(f"writer rerun of {len(cases)} template rows")
        for case_id, new, w, lines in parallel.pmap(writer_rerun, [(c, rows[c]) for c in cases], n):
            if w["writer_fallback"] or run_all.row_problems(new):
                continue
            rows[case_id] = new
            kept = [x for x in lines if x.get("type") != "writer"]
            extra = [{"type": "writer", **{k: v for k, v in w.items() if k != "llm_calls"}, "rerun": "finalize D81"}]
            extra += [{"type": "llm", **c} for c in w["llm_calls"]]
            (run_all.TRACES / f"{case_id}.jsonl").write_text("\n".join(json.dumps(x, default=str, ensure_ascii=False)
                                                                       for x in kept + extra) + "\n", encoding="utf-8")
    bad = {c: run_all.row_problems(rows[c])[:2] for c in ids if run_all.row_problems(rows[c])}
    if bad or set(rows) != set(ids):
        print(f"NOT written: {len(bad)} rows fail their checks: {json.dumps(bad)[:800]}")
        return 1
    tmp = run_all.OUTPUT.with_suffix(".csv.tmp")
    write_rows(tmp, [rows[c] for c in ids])
    problems = check_file(tmp, ids)
    if problems:
        print(f"NOT written: contract check failed: {problems[:5]}")
        return 1
    shutil.copyfile(run_all.OUTPUT, CODE / "runs" / "output_before_finalize.csv")
    fsutil.replace(tmp, run_all.OUTPUT)  # D92
    print(f"output.csv rewritten: 500 rows pass the invariants, schema and contract; template rows {before_templates} -> "
          f"{len(template_rows(ids))}; cost of this step ${llm.openrouter.spend()['total_usd'] - start_cost:.4f}; "
          f"{parallel.cost_line()}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
