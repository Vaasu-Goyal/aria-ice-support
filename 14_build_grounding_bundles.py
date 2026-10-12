"""
Builds grounding bundles for synthetic LoRA training-pair generation.

Each bundle = one Trigger + its linked Symptom(s) + a matched Intervention
(by real ID cross-reference, not guessed), with source citations preserved.
This is the traceability requirement from the team's architecture doc:
"symptom/trigger/intervention lookups stay traceable to source papers, not
baked into weights" -- the RAG layer's job, and also what makes these
synthetic training pairs defensible (every fact in them has a citation).
"""
import re
import pandas as pd

SRC = "ICE_Astronaut_Psych_SimDB_v8.xlsx"

symptoms = pd.read_excel(SRC, sheet_name="1_Symptoms").set_index("ID")
triggers = pd.read_excel(SRC, sheet_name="2_Triggers").set_index("ID")
interventions = pd.read_excel(SRC, sheet_name="4_Interventions")


def parse_ids(cell):
    if not isinstance(cell, str):
        return []
    return [x.strip() for x in re.split(r"[,/]", cell) if x.strip()]


# index interventions by every symptom/trigger ID they target, for fast lookup
intervention_by_target = {}
for _, row in interventions.iterrows():
    for target_id in parse_ids(row.get("Target Symptom/Trigger")):
        intervention_by_target.setdefault(target_id, []).append(row)

bundles = []
for tid, trow in triggers.iterrows():
    linked_symptom_ids = parse_ids(trow.get("Linked Symptom IDs"))
    # find interventions targeting this trigger directly, or any of its linked symptoms
    candidate_interventions = list(intervention_by_target.get(tid, []))
    for sid in linked_symptom_ids:
        candidate_interventions.extend(intervention_by_target.get(sid, []))
    if not candidate_interventions:
        continue  # skip triggers with no traceable intervention match

    irow = candidate_interventions[0]  # take the first/strongest match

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
        "sources": sorted(set(parse_ids(trow.get("Source Paper(s)")) + parse_ids(irow.get("Source(s)")))),
    })

print(f"Built {len(bundles)} grounding bundles (of {len(triggers)} triggers)")

import json
with open("/home/claude/ice_project/grounding_bundles.json", "w") as f:
    json.dump(bundles, f, indent=2, default=str)

for b in bundles[:3]:
    print(f"\n{b['trigger_id']} {b['trigger']} -> {b['intervention_id']} {b['intervention']}")
    print(f"  symptoms: {[s['symptom'] for s in b['symptoms']]}")
    print(f"  sources: {b['sources']}")
