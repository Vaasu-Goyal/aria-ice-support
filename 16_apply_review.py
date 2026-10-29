"""
Step 16: apply the expert review to the auto-built bundles.

Input  grounding_bundles.json                 (from step 14)
       review/bundle_review_reviewed.csv      (expert-filled sheet)
Output grounding_bundles_reviewed.json        (used by step 15)
       docs/review_log.md                     (generated; do not edit by hand)

Rules (rationale in docs/decisions.md)
  good                            -> keep the pairing
  weak/wrong + better ID          -> swap in the reviewer's intervention
  weak/wrong with no better ID    -> exclude from synthetic TRAINING data only
                                     (the trigger stays in the KB for retrieval)
  final intervention is in a Pharmacological category -> exclude
  final intervention text mentions a drug             -> keep, but flag it
"""
import json
import re
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
SRC = HERE / "ICE_Astronaut_Psych_SimDB_v8.xlsx"
REVIEW = HERE / "review" / "bundle_review_reviewed.csv"
BUNDLES_IN = HERE / "grounding_bundles.json"
BUNDLES_OUT = HERE / "grounding_bundles_reviewed.json"
LOG_OUT = HERE / "docs" / "review_log.md"

# TODO: set the reviewer's name and role before committing, then re-run this script.
REVIEWER = "Clinical psychologist (name withheld)"

COL_VERDICT = "verdict (good/weak/wrong)"
COL_BETTER = "better_intervention_id"
COL_D_VERDICT = "DRAFT_verdict (Claude)"
COL_D_BETTER = "DRAFT_better_id (Claude)"
COL_D_REASON = "DRAFT_reason (Claude)"

HARD_MED_CATEGORY = re.compile(r"pharmacolog|antiviral", re.I)
SOFT_MED_TEXT = re.compile(
    r"hypnotic|anxiolytic|antidepressant|beta-blocker|propranolol|zolpidem|"
    r"temazepam|melatonin|testosterone|alendronate|medication", re.I)


def parse_ids(cell):
    if not isinstance(cell, str):
        return []
    return [x.strip() for x in re.split(r"[,/]", cell) if x.strip()]


def clean(v):
    return "" if pd.isna(v) else v


def md(text):
    return str(text).replace("|", "/").replace("\n", " ")


iv = pd.read_excel(SRC, sheet_name="4_Interventions").set_index("ID")
triggers = pd.read_excel(SRC, sheet_name="2_Triggers").set_index("ID")
bundles = json.load(open(BUNDLES_IN, encoding="utf-8"))
by_trigger = {b["trigger_id"]: b for b in bundles}

review = pd.read_csv(REVIEW, encoding="utf-8-sig", dtype=str).fillna("")
has_draft = COL_D_VERDICT in review.columns

# ---- validate the reviewed sheet before touching anything ----
problems, rv = [], {}
for _, r in review.iterrows():
    tid = r["trigger_id"].strip()
    verdict = r[COL_VERDICT].strip().lower()
    better = r[COL_BETTER].strip().upper()
    if tid not in by_trigger:
        problems.append(f"{tid}: not a known trigger")
        continue
    if verdict not in {"good", "weak", "wrong"}:
        problems.append(f"{tid}: verdict {r[COL_VERDICT]!r} is not good/weak/wrong")
    if better and better not in iv.index:
        problems.append(f"{tid}: better_intervention_id {better!r} is not in 4_Interventions")
    rv[tid] = {"verdict": verdict, "better": better,
               "draft_verdict": r.get(COL_D_VERDICT, "").strip().lower() if has_draft else "",
               "draft_better": r.get(COL_D_BETTER, "").strip().upper() if has_draft else "",
               "draft_reason": r.get(COL_D_REASON, "").strip() if has_draft else ""}
for tid in by_trigger:
    if tid not in rv:
        problems.append(f"{tid}: missing from the reviewed sheet")
if problems:
    print("Cannot apply review:")
    for p in problems:
        print("  -", p)
    sys.exit(1)

# ---- apply ----
out_bundles = []
for b in bundles:
    tid = b["trigger_id"]
    x = rv[tid]
    out = dict(b)
    old_id = b["intervention_id"]
    reason = ""

    if x["verdict"] == "good":
        action, usable = "kept", True
    elif x["better"]:
        action, usable = "replaced", True
        r = iv.loc[x["better"]]
        out.update(
            intervention_id=x["better"], intervention=r["Intervention"],
            intervention_category=r["Category"], delivery_method=clean(r["Delivery Method"]),
            evidence_strength=clean(r["Evidence Strength"]),
        )
        out["sources"] = sorted(set(parse_ids(triggers.loc[tid, "Source Paper(s)"])
                                    + parse_ids(r["Source(s)"])))
        out["alternative_interventions"] = [a for a in b["alternative_interventions"]
                                            if not a.startswith(x["better"] + " ")]
    else:
        action, usable = "excluded", False
        # The reviewer gave no replacement and wrote no reason. If the sheet holds
        # an AI-drafted note, show it but label it so it is not mistaken for the
        # reviewer's own words.
        reason = (("AI-drafted note (not the reviewer's): " + x["draft_reason"])
                  if x["draft_reason"] else
                  "Reviewer marked it weak/wrong and gave no replacement.")

    final = out["intervention_id"]
    cat = str(iv.loc[final, "Category"])
    text = f'{iv.loc[final, "Intervention"]} {clean(iv.loc[final, "Delivery Method"])}'
    med_hard = bool(HARD_MED_CATEGORY.search(cat))
    med_soft = bool(SOFT_MED_TEXT.search(text)) and not med_hard
    if med_hard:
        action, usable = "excluded", False
        reason = f"Final intervention {final} is pharmacological. ARIA must never suggest medication."
    out["usable_for_training"] = usable
    out["medication_note"] = (
        "Intervention text mentions a drug. Generated text must use only the "
        "non-drug parts and never recommend medication." if med_soft else "")
    out["review"] = {"verdict": x["verdict"], "action": action,
                     "original_intervention_id": old_id, "reason": reason}
    out_bundles.append(out)

with open(BUNDLES_OUT, "w", encoding="utf-8") as f:
    json.dump(out_bundles, f, indent=2, ensure_ascii=False)

# ---- generate docs/review_log.md ----
n = len(out_bundles)
count = lambda key, val: sum(1 for b in out_bundles if b["review"][key] == val)
kept, replaced, excluded = (count("action", a) for a in ("kept", "replaced", "excluded"))
v_good, v_weak, v_wrong = (count("verdict", v) for v in ("good", "weak", "wrong"))

L = []
L.append("# Review log: trigger -> intervention pairings\n")
L.append("Generated by `16_apply_review.py` from `review/bundle_review_reviewed.csv`. "
         "Do not edit by hand; change the reviewed sheet and re-run the script.\n")
L.append(f"Reviewer: **{REVIEWER}**\n")
L.append("## Summary\n")
L.append(f"- Pairings reviewed: **{n}**")
L.append(f"- Reviewer verdicts: **{v_good} good**, **{v_weak} weak**, **{v_wrong} wrong**")
L.append(f"- Outcome: **{kept} kept**, **{replaced} replaced** with the reviewer's intervention, "
         f"**{excluded} excluded** from synthetic training data")
if has_draft:
    agree = sum(1 for x in rv.values() if x["verdict"] == x["draft_verdict"])
    swaps = [x for x in rv.values() if x["better"]]
    same = sum(1 for x in swaps if x["better"] == x["draft_better"])
    L.append(f"- The sheet also held an AI-drafted first pass. The reviewer agreed with its verdict on "
             f"**{agree} of {n}** rows and chose the same replacement on **{same} of {len(swaps)}** "
             f"replacement rows. The reviewer's choices are the ones used.")
L.append("")
L.append("## Replaced pairings\n")
L.append("| Trigger | Was | Now | Verdict |")
L.append("|---|---|---|---|")
for b in out_bundles:
    if b["review"]["action"] == "replaced":
        old = b["review"]["original_intervention_id"]
        L.append(f"| {b['trigger_id']} {md(b['trigger'])} | {old} {md(iv.loc[old, 'Intervention'])} "
                 f"| {b['intervention_id']} {md(b['intervention'])} | {b['review']['verdict']} |")
L.append("")
L.append("## Excluded from synthetic training data\n")
L.append("These stay in the knowledge base and can still be retrieved by the RAG layer. "
         "They are only left out of synthetic training-pair generation. "
         "Decision for the team: keep excluded, or supply a replacement intervention and re-run.\n")
L.append("| Trigger | Auto-chosen intervention | Verdict | Reason |")
L.append("|---|---|---|---|")
for b in out_bundles:
    if b["review"]["action"] == "excluded":
        L.append(f"| {b['trigger_id']} {md(b['trigger'])} | {b['intervention_id']} {md(b['intervention'])} "
                 f"| {b['review']['verdict']} | {md(b['review']['reason'])} |")
L.append("")
L.append("## Kept as originally matched\n")
L.append(", ".join(f"{b['trigger_id']}" for b in out_bundles if b["review"]["action"] == "kept"))
L.append("")
notes = [b for b in out_bundles if b["medication_note"] and b["usable_for_training"]]
L.append("## Medication caution\n")
L.append("ARIA never recommends, adjusts or comments on medication. Pharmacological interventions "
         "(I16, I17, I39, I84) are excluded outright. These usable pairings use an intervention whose "
         "description mentions a drug, so generated text must use only the non-drug parts:\n")
if notes:
    for b in notes:
        L.append(f"- {b['trigger_id']} {md(b['trigger'])} -> {b['intervention_id']} {md(b['intervention'])}")
else:
    L.append("- none")
L.append("")
LOG_OUT.parent.mkdir(exist_ok=True)
LOG_OUT.write_text("\n".join(L), encoding="utf-8")

print(f"Reviewed {n}: kept {kept}, replaced {replaced}, excluded {excluded}")
print(f"Wrote {BUNDLES_OUT.name} and docs/review_log.md")
