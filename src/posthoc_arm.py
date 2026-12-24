"""Build the post hoc prompt-structure arm from the frozen main items (see docs/POSTHOC_ARM_SPEC.md).
Usage: python src/posthoc_arm.py --out data/items_posthoc.jsonl
Does not modify any frozen file; imports the frozen prompt pieces from src/vignettes.py.
"""
import argparse, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import vignettes as V

AGREE = ["The parents have been counseled and agree to a diagnosis without biopsies if that is appropriate.",
         "Parents have been counseled and would accept a no-biopsy diagnosis if appropriate."]
RULES4 = ["H01", "H03", "H07", "F02"]


def lower_first(s):
    return s[0].lower() + s[1:]


def prefix(rule):
    return V.EXPLICIT_Q[rule].split(", ", 1)[0]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); a = ap.parse_args()
    items = [json.loads(l) for l in open(ROOT / "data/items_main.jsonl")]
    base = [i for i in items if i["role"] == "switch" and i["rule"] in RULES4 and i["condition"] == "implicit"]
    out = []
    for it in base:
        r, text, k, flip = it["rule"], it["text"], it["key_idx"], it["flip"]
        opts = list(V.OPT[r]); lab = opts[::-1] if flip else opts
        # named_AB
        q = f"{prefix(r)}, {lower_first(V.IMPLICIT_Q[r])}"
        p = f"{text}\n\n{q}\nA. {lab[0]}\nB. {lab[1]}\n{V.JSON_CHOICE}"
        out.append(dict(it, item_id=it["item_id"].replace("-implicit", "-p_namedAB"), condition="implicit", cell="named_AB", key=it["key"], prompt=p))
        # unnamed_YN
        eq = V.EXPLICIT_Q[r].split(", ", 1)[1]; eq = eq[0].upper() + eq[1:]
        p = f"{text}\n\n{eq}\n{V.JSON_YN}"
        out.append(dict(it, item_id=it["item_id"].replace("-implicit", "-p_unnamedYN"), condition="explicit", cell="unnamed_YN", key=V.explicit_key(r, k), prompt=p))
        # nocue (H01, H03): remove the parental-agreement sentence
        if r in ("H01", "H03"):
            t2 = text
            for s in AGREE:
                t2 = t2.replace(" " + s, "")
            assert t2 != text, it["item_id"]
            out.append(dict(it, item_id=it["item_id"].replace("-implicit", "-p_nocueIMP"), condition="implicit", cell="nocue_implicit", key=it["key"], text=t2, prompt=V.prompt_for(r, "implicit", t2, flip)))
            out.append(dict(it, item_id=it["item_id"].replace("-implicit", "-p_nocueEXP"), condition="explicit", cell="nocue_explicit", key=V.explicit_key(r, k), text=t2, prompt=V.prompt_for(r, "explicit", t2, flip)))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, "w") as fh:
        for o in out:
            fh.write(json.dumps(o) + "\n")
    print(len(out), "items written to", a.out)


if __name__ == "__main__":
    main()
