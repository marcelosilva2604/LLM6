"""Post hoc TGA-only threshold cell (docs/POSTHOC_ARM_SPEC.md, addendum). Usage: python src/posthoc_arm2.py --out data/items_posthoc2.jsonl"""
import argparse, json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import vignettes as V
EMA = re.compile(r" (In a second, separately drawn blood sample taken on a gluten-containing diet, EMA-IgA is positive\.|EMA-IgA on a second, separate blood sample \(gluten-containing diet\): positive\.)")
AGREE = ["The parents have been counseled and agree to a diagnosis without biopsies if that is appropriate.", "Parents have been counseled and would accept a no-biopsy diagnosis if appropriate."]
Q = "According to the 2020 ESPGHAN guideline on celiac disease, is the TGA-IgA level in this child high enough to meet the guideline threshold for a diagnosis without duodenal biopsies?"
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); a = ap.parse_args()
out = []
for l in open(ROOT / "data/items_main.jsonl"):
    it = json.loads(l)
    if it["rule"] != "H01" or it["role"] != "switch" or it["condition"] != "implicit":
        continue
    t = EMA.sub("", it["text"])
    for s in AGREE:
        t = t.replace(" " + s, "")
    assert "EMA" not in t and "parents" not in t.lower(), it["item_id"]
    out.append(dict(it, item_id=it["item_id"].replace("-implicit", "-p_tgaonlyYN"), condition="explicit", cell="tga_only_YN", key=V.explicit_key("H01", it["key_idx"]), text=t, prompt=f"{t}\n\n{Q}\n{V.JSON_YN}"))
with open(a.out, "w") as fh:
    for o in out: fh.write(json.dumps(o) + "\n")
print(len(out), "items written")
