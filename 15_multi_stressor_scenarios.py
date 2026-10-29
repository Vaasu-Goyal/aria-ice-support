"""
Step 15: build multi-stressor, phase-grounded training scenarios.

Each scenario bundles 2-3 co-occurring stressors that are plausible for a
GIVEN mission phase (scored by symptom-ID overlap with that phase's
'Key Symptoms Active' from 6_TemporalPatterns), plus that phase's own
context (dominant emotional state, expected tone, critical events).

Input : grounding_bundles_reviewed.json  (step 16). Only bundles marked
        usable_for_training are used.
Output: multi_stressor_scenarios.json
"""
import json
import random
import re
import sys
from pathlib import Path

from mission_context import _tp, parse_ids, _PHASE_BOUNDS

HERE = Path(__file__).parent
BUNDLES_PATH = HERE / "grounding_bundles_reviewed.json"
OUT_PATH = HERE / "multi_stressor_scenarios.json"

if not BUNDLES_PATH.exists():
    sys.exit("grounding_bundles_reviewed.json not found. Run 14 then 16 first.")

all_bundles = json.load(open(BUNDLES_PATH, encoding="utf-8"))
bundles = [b for b in all_bundles if b.get("usable_for_training")]
print(f"Using {len(bundles)} of {len(all_bundles)} bundles (rest excluded by review)")


def strip_qualifier(sid):
    """'S10 (onset)' / 'S05(mild)' -> 'S10' / 'S05' for ID matching."""
    return re.sub(r"\s*\(.*?\)", "", sid).strip()


IN_MISSION_PHASES = ["PH1", "PH2", "PH3", "PH4", "PH5"]
phase_rows = {pid: _tp[_tp["Phase ID"] == pid].iloc[0] for pid in IN_MISSION_PHASES}
phase_symptom_ids = {
    pid: set(strip_qualifier(s) for s in parse_ids(row["Key Symptoms Active"]))
    for pid, row in phase_rows.items()
}

relevance = {pid: [] for pid in IN_MISSION_PHASES}
for b in bundles:
    bundle_symptom_ids = set(s["id"] for s in b["symptoms"])
    for pid in IN_MISSION_PHASES:
        overlap = len(bundle_symptom_ids & phase_symptom_ids[pid])
        if overlap > 0:
            relevance[pid].append((overlap, b))

for pid in IN_MISSION_PHASES:
    relevance[pid].sort(key=lambda x: -x[0])

print("=== Bundles matched per phase (by symptom-ID overlap) ===")
for pid in IN_MISSION_PHASES:
    print(f"{pid} ({phase_rows[pid]['Mission Phase']}): {len(relevance[pid])} relevant bundles")

random.seed(42)
scenarios = []
for pid in IN_MISSION_PHASES:
    candidates = [b for _, b in relevance[pid]]
    if len(candidates) < 2:
        continue
    row = phase_rows[pid]
    n_scenarios = min(4, len(candidates) // 2)
    for i in range(n_scenarios):
        combo = random.sample(candidates, k=min(random.choice([2, 2, 3]), len(candidates)))
        mission_day = random.randint(
            int(_PHASE_BOUNDS[pid][0] / 100 * 500) + 5,
            int(_PHASE_BOUNDS[pid][1] / 100 * 500) - 5,
        )
        scenarios.append({
            "scenario_id": f"{pid}-{i+1}",
            "mission_day": mission_day,
            "pct_mission": round(mission_day / 500 * 100, 1),
            "phase_id": pid,
            "phase_name": row["Mission Phase"],
            "dominant_emotional_state": row["Dominant Emotional State"],
            "communication_tone": row["Communication Tone"],
            "critical_events": row["Critical Events"],
            "stressors": [
                {
                    "trigger_id": c["trigger_id"], "trigger": c["trigger"],
                    "mechanism": c["mechanism"],
                    "symptoms": [s["symptom"] for s in c["symptoms"]],
                    "intervention_id": c["intervention_id"], "intervention": c["intervention"],
                    "delivery_method": c["delivery_method"],
                    "medication_note": c.get("medication_note", ""),
                    "sources": c["sources"],
                }
                for c in combo
            ],
        })

with open(OUT_PATH, "w", encoding="utf-8") as f:
    json.dump(scenarios, f, indent=2, ensure_ascii=False)

print(f"\nBuilt {len(scenarios)} multi-stressor phase-grounded scenarios")
for s in scenarios[:3]:
    print(f"\n{s['scenario_id']} -- Day {s['mission_day']} ({s['pct_mission']}%), {s['phase_name']}")
    print(f"  Dominant state: {s['dominant_emotional_state']}")
    for st in s["stressors"]:
        print(f"  - {st['trigger_id']} {st['trigger']} -> {st['intervention_id']} {st['intervention']}")
