"""
Step 17: embed the scenarios into the artifact template.

Input : multi_stressor_scenarios.json (step 15)
        artifacts/lora_pair_generator_template.jsx
Output: artifacts/lora_pair_generator.jsx  (open it as an artifact in Claude to
        generate training pairs and download the .jsonl)

Only the fields the generator uses are embedded, to keep the file small.
"""
import json
from pathlib import Path

HERE = Path(__file__).parent
TEMPLATE = HERE / "artifacts" / "lora_pair_generator_template.jsx"
OUT = HERE / "artifacts" / "lora_pair_generator.jsx"

SCEN_KEYS = ("scenario_id", "mission_day", "pct_mission", "phase_id", "phase_name",
             "dominant_emotional_state", "communication_tone", "critical_events")
STRESSOR_KEYS = ("trigger_id", "trigger", "symptoms", "intervention_id", "intervention", "sources")

scenarios = json.load(open(HERE / "multi_stressor_scenarios.json", encoding="utf-8"))
slim = [{**{k: s[k] for k in SCEN_KEYS},
         "stressors": [{k: st[k] for k in STRESSOR_KEYS} for st in s["stressors"]]}
        for s in scenarios]

text = TEMPLATE.read_text(encoding="utf-8")
assert "__SCENARIOS_JSON__" in text, "placeholder missing from template"
OUT.write_text(text.replace("__SCENARIOS_JSON__", json.dumps(slim, ensure_ascii=False)), encoding="utf-8")
print(f"Wrote {OUT.name} with {len(slim)} scenarios")
