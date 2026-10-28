"""
Mission-phase context layer, built directly from 6_TemporalPatterns.

Given a mission day, returns the phase and what the literature says is
typically happening then (dominant state, expected tone, critical events),
so a complaint on day 20 gets a different response than the same
complaint on day 300 (Q3).
"""
import re
from pathlib import Path

import pandas as pd

SRC = Path(__file__).parent / "ICE_Astronaut_Psych_SimDB_v8.xlsx"

_tp = pd.read_excel(SRC, sheet_name="6_TemporalPatterns")

# in-mission phases only (PH1-PH5); PH0 is pre-launch, PH6-PH7 are post-mission
_PHASE_BOUNDS = {
    "PH1": (0, 10), "PH2": (10, 25), "PH3": (25, 50), "PH4": (50, 75), "PH5": (75, 100),
}


def parse_ids(cell):
    if not isinstance(cell, str):
        return []
    return [x.strip() for x in re.split(r"[,/]", cell) if x.strip()]


def phase_for_day(day, mission_length=500):
    """Return the full literature-derived context row for this mission day."""
    pct = (day / mission_length) * 100
    for phase_id, (lo, hi) in _PHASE_BOUNDS.items():
        if lo <= pct < hi or (phase_id == "PH5" and pct >= hi):
            row = _tp[_tp["Phase ID"] == phase_id].iloc[0]
            return {
                "phase_id": phase_id,
                "phase_name": row["Mission Phase"],
                "pct_mission": round(pct, 1),
                "dominant_emotional_state": row["Dominant Emotional State"],
                "key_symptoms_active": parse_ids(row["Key Symptoms Active"]),
                "behavioral_markers": row["Key Behavioral Markers"],
                "communication_tone": row["Communication Tone"],
                "critical_events": row["Critical Events"],
                "recommended_intervention_focus": row["Recommended Intervention Focus"],
            }
    raise ValueError(f"day {day} outside 0-{mission_length} range")


if __name__ == "__main__":
    for d in [10, 60, 150, 300, 450]:
        ctx = phase_for_day(d)
        print(f"\nDay {d} ({ctx['pct_mission']}% mission) -- {ctx['phase_name']} ({ctx['phase_id']})")
        print(f"  Dominant state: {ctx['dominant_emotional_state']}")
        print(f"  Expected tone: {ctx['communication_tone']}")
        print(f"  Active symptom IDs: {ctx['key_symptoms_active']}")
