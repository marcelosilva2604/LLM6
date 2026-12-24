"""Hashes and modification times of scripts written after the main freeze (analysis, figures, supplement, secondary arm, audits)."""
import hashlib, json, datetime
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
F = ["src/analyze.py", "src/make_figures.py", "src/build_supplement.py", "src/reason_arm.py", "src/run_reason_all.sh", "src/strict_audit.py", "src/probe_think.py", "src/analyze_reason.py", "src/results_numbers.py", "data/items_reason.jsonl", "src/posthoc_arm.py", "src/posthoc_arm2.py", "data/items_posthoc2.jsonl", "src/strict_audit_api.py", "src/analyze_posthoc.py", "src/run_api.py", "docs/API_ARM_SPEC.md", "src/run_local_cap.py", "docs/MUSE_ARM_SPEC.md", "data/items_muse_subset.jsonl", "docs/tripod_llm_map.json", "data/items_posthoc.jsonl", "docs/POSTHOC_ARM_SPEC.md", "manuscript/format_docx.py", "manuscript/build_manuscript.sh"]
out = {f: dict(sha256=hashlib.sha256((ROOT / f).read_bytes()).hexdigest(), modified=datetime.datetime.fromtimestamp((ROOT / f).stat().st_mtime).astimezone().isoformat(timespec="seconds")) for f in F}
(ROOT / "docs/FREEZE_ADDENDUM.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1)[:600])
