"""Package the submission per SUBMISSION.md (DECISIONS D74). Default is a dry run into a temp folder; --final writes
code.zip and chat_transcript.zip at the repository root (moving any earlier ones aside first).

code.zip holds the contents of code/ at its root (README.md, main.py, requirements.txt, evaluation/, traces/, ...) and
docs/ beside them (D87). Extracted into a repository's code/ folder, with the kickoff dataset/ at the repository root,
`python code/main.py` reproduces output.csv; claims.py finds docs/CLAIMS.md at the root or inside code/. Excluded: caches
(__pycache__, .cache, .pytest_cache), dev run files (code/runs/), virtual environments, the dataset, generated
submissions (output.csv, *.zip), editor files and anything that looks like a secret. The staged files are scanned for
the OpenRouter key value and key-like strings; one hit stops the packaging.
chat_transcript.zip holds log.txt and agent-trace.zip at its root (agent-trace.zip is built from agent-trace/ by hand,
per agent_trace_instructions.md, after the sessions are closed).
Run from the repository root:  python code/tools_dev/package.py [--final]
"""
import os
import re
import shutil
import sys
import tempfile
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKIP_DIRS = {"__pycache__", ".cache", ".pytest_cache", "runs", ".venv", "venv", "node_modules", ".git", ".vscode", ".idea",
             "dataset", "submission-stage", "agent-trace"}
SKIP_FILES = re.compile(r"(\.pyc|\.tmp|\.zip|\.env|\.log|~)$|^output\.csv$|^\.DS_Store$", re.I)
SECRET = re.compile(r"sk-or-[A-Za-z0-9_-]{20,}|sk-ant-[A-Za-z0-9_-]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----")
REQUIRED = ["README.md", "main.py", "requirements.txt", "run_all.py", "evaluation/main.py",
            "evaluation/evaluation.md", "evaluation/usage_report.md", "docs/CLAIMS.md"]


def stage(dest):
    """Copy the contents of code/ to dest's root and docs/ to dest/docs, skipping excluded folders and files."""
    for top, prefix in ((ROOT / "code", Path()), (ROOT / "docs", Path("docs"))):
        for path in top.rglob("*"):
            rel = path.relative_to(top)
            if path.is_dir() or set(rel.parts) & SKIP_DIRS or SKIP_FILES.search(path.name):
                continue
            (dest / prefix / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, dest / prefix / rel)


def secrets(dest):
    """Files that contain the OpenRouter key value or a key-like string."""
    key, hits = os.environ.get("OPENROUTER_API_KEY"), []
    for path in dest.rglob("*"):
        if path.is_file():
            text = path.read_bytes().decode("utf-8", "ignore")
            if (key and key in text) or SECRET.search(text):
                hits.append(str(path.relative_to(dest)))
    return hits


def check(zip_path, work):
    """Extract code.zip to a clean folder and list what is missing or not allowed."""
    out = work / "extracted"
    with zipfile.ZipFile(zip_path) as z:
        names = z.namelist()
        z.extractall(out)
    problems = [f"missing {r}" for r in REQUIRED if not (out / r).exists()]
    problems += [f"not allowed: {n}" for n in names if n.endswith(".zip") or "__pycache__" in n
                 or n.startswith(("dataset/", "code/"))]
    traces = list((out / "traces").glob("*.jsonl")) if (out / "traces").exists() else []
    problems += [] if traces else ["no scored agent traces in traces/"]
    return names, len(traces), problems


def main(argv):
    final = "--final" in argv
    work = Path(tempfile.mkdtemp(prefix="stichtag-package-"))
    staged = work / "submission-stage"
    staged.mkdir()
    stage(staged)
    hits = secrets(staged)
    if hits:
        print(f"STOP: secret-like content in {hits}; nothing packaged")
        return 1
    target = ROOT if final else work
    for name in ("code.zip", "chat_transcript.zip"):
        if final and (ROOT / name).exists():
            (ROOT / name).rename(ROOT / f"{name}.{time.strftime('%Y%m%d-%H%M%S')}.bak")
    code_zip = shutil.make_archive(str(target / "code"), "zip", staged)
    names, n_traces, problems = check(Path(code_zip), work)
    print(f"code.zip: {len(names)} files, {n_traces} traces, {os.path.getsize(code_zip) / 1e6:.1f} MB -> {code_zip}")
    print("code.zip check: " + ("OK" if not problems else "; ".join(problems[:10])))
    trace_zip = ROOT / "agent-trace.zip"
    if trace_zip.exists():
        with zipfile.ZipFile(target / "chat_transcript.zip", "w", zipfile.ZIP_DEFLATED) as z:
            z.write(ROOT / "log.txt", "log.txt")
            z.write(trace_zip, "agent-trace.zip")
        with zipfile.ZipFile(target / "chat_transcript.zip") as z:
            print(f"chat_transcript.zip: {z.namelist()}")
    else:
        print("chat_transcript.zip: not built; agent-trace.zip does not exist yet (export the closed sessions first, "
              "per agent_trace_instructions.md)")
    print(("FINAL files written at the repository root" if final else f"DRY RUN only; nothing written outside {work}"))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
