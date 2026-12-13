"""Confirm ffmpeg can extract every sample frame that the compliance manifest lists for the vision group,
then keep 3 small test frames in code/gold/frames/. Needs ffmpeg on PATH.
Run from the repository root:  python code/tools_dev/frame_check.py
"""
import json
import shutil
import subprocess
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "code" / "gold" / "compliance_manifest.json"
KEEP = ROOT / "code" / "gold" / "frames"
TEST_FRAMES = [("case_71", "ad_200", 0), ("case_237", "ad_21", 1), ("case_612", "ad_196", 2)]  # (case, ad, sample index)


def extract(video, ms, out):
    """One frame at ms, scaled to 480 px wide; True if ffmpeg wrote a non-empty JPEG."""
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{ms / 1000:.3f}", "-i", str(ROOT / "dataset" / video),
           "-frames:v", "1", "-vf", "scale=480:-2", "-q:v", "4", str(out)]
    return subprocess.run(cmd, capture_output=True).returncode == 0 and out.exists() and out.stat().st_size > 0


def main():
    cases = [c for c in json.loads(MANIFEST.read_text(encoding="utf-8"))["cases"] if c["group"] == "vision"]
    tmp, ok, failed, saved = Path(tempfile.mkdtemp(prefix="stichtag_frames_")), Counter(), [], []
    for case in cases:
        for f in (f for f in case["frames"] if f["kind"] == "video"):
            for i, ms in enumerate(f["sample_ms"]):
                out = tmp / f"{case['case_id']}_{f['ad_id']}_{i}.jpg"
                if extract(f["media"], ms, out):
                    ok[f["media"]] += 1
                else:
                    failed.append((case["case_id"], f["media"], ms))
                if (case["case_id"], f["ad_id"], i) in TEST_FRAMES and out.exists():
                    KEEP.mkdir(exist_ok=True)
                    name = f"{case['case_id']}_{f['ad_id']}_{Path(f['media']).stem[:32]}_{ms}ms.jpg"
                    shutil.copy(out, KEEP / name)
                    saved.append(name)
    shutil.rmtree(tmp)
    print(f"videos: {len(ok)} with frames extracted; frames ok: {sum(ok.values())}; failed: {len(failed)}")
    for item in failed:
        print("  FAILED", item)
    print("test frames saved:", saved)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
