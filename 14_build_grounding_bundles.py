"""
Builds grounding bundles for synthetic LoRA training-pair generation.

Each bundle = one Trigger + its linked Symptom(s) + the best-matching
Intervention, found by real ID cross-reference, with source citations kept
so every fact stays traceable to its paper.

Matching rule: candidates are every intervention that targets the trigger
itself or any of its linked symptoms. They are ranked by (1) a direct hit
on the trigger ID, (2) how many of the trigger's linked symptoms the
intervention targets, (3) evidence strength. The top 3 alternatives are
kept so a human can swap them in during review (see bundle_review.csv).
Ranking improves on "take the first match", but ties remain, so human
review is still required before training.
"""
import csv
import json
import re
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
SRC = HERE / "ICE_Astronaut_Psych_SimDB_v8.xlsx"

symptoms = pd.read_excel(SRC, sheet_name="1_Symptoms").set_index("ID")
triggers = pd.read_excel(SRC, sheet_name="2_Triggers").set_index("ID")
interventions = pd.read_excel(SRC, sheet_name="4_Interventions")

EVIDENCE_RANK = {"high": 2, "moderate": 1, "low": 0}


def parse_ids(cell):
    if not isinstance(cell, str):
        return []
    return [x.strip() for x in re.split(r"[,/]", cell) if x.strip()]


def score(irow, tid, linked_ids):
    targets = set(parse_ids(irow.get("Target Symptom/Trigger")))
    direct = 10 if tid in targets else 0
    overlap = len(targets & set(linked_ids))
    evidence = EVIDENCE_RANK.get(str(irow.get("Evidence Strength", "")).strip().lower(), 0)
    return (direct + overlap, evidence)


# index interventions by every symptom/trigger ID they target
intervention_by_target = {}
for _, row in interventions.iterrows():
    for target_id in parse_ids(row.get("Target Symptom/Trigger")):
        intervention_by_target.setdefault(target_id, []).append(row)

bundles = []
for tid, trow in triggers.iterrows():
    linked_symptom_ids = parse_ids(trow.get("Linked Symptom IDs"))

    candidates = {}
    for r in intervention_by_target.get(tid, []):
        candidates[r["ID"]] = r
    for sid in linked_symptom_ids:
        for r in intervention_by_target.get(sid, []):
            candidates[r["ID"]] = r
    if not candidates:
        continue  # no traceable intervention for this trigger

    ranked = sorted(candidates.values(),
                    key=lambda r: score(r, tid, linked_symptom_ids), reverse=True)
    irow = ranked[0]
    alternatives = [f'{r["ID"]} {r["Intervention"]}' for r in ranked[1:4]]

    symptom_descs = []
    for sid in linked_symptom_ids[:2]:  # cap at 2 for prompt brevity
        if sid in symptoms.index:
            srow = symptoms.loc[sid]
            symptom_descs.append({
                "id": sid,
                "symptom": srow["Symptom / Condition"],
                "clinical_label": srow["Clinical Label"],
                "category": srow["Category"],
            })

    bundles.append({
        "trigger_id": tid,
        "trigger": trow["Specific Trigger"],
        "trigger_category": trow["Trigger Category"],
        "mechanism": trow["Mechanism"],
        "symptoms": symptom_descs,
        "intervention_id": irow["ID"],
        "intervention": irow["Intervention"],
        "intervention_category": irow["Category"],
        "delivery_method": irow["Delivery Method"],
        "evidence_strength": irow["Evidence Strength"],
        "alternative_interventions": alternatives,
        "sources": sorted(set(parse_ids(trow.get("Source Paper(s)")) + parse_ids(irow.get("Source(s)")))),
    })

print(f"Built {len(bundles)} grounding bundles (of {len(triggers)} triggers)")

with open(HERE / "grounding_bundles.json", "w", encoding="utf-8") as f:
    json.dump(bundles, f, indent=2, default=str)

# human review sheet: mark each pairing good / weak / wrong
with open(HERE / "bundle_review.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["trigger_id", "trigger", "linked_symptoms", "chosen_intervention",
                "alternatives", "verdict (good/weak/wrong)", "better_intervention_id"])
    for b in bundles:
        w.writerow([
            b["trigger_id"], b["trigger"],
            "; ".join(s["symptom"] for s in b["symptoms"]),
            f'{b["intervention_id"]} {b["intervention"]}',
            " | ".join(b["alternative_interventions"]), "", "",
        ])
print("Wrote grounding_bundles.json and bundle_review.csv")