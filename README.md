# ARIA: mission-phase-aware psychological support assistant

Decision-support assistant for crews in Isolated, Confined and Extreme (ICE) environments.
It aims to assess multiple concurrent stressors and tailor its replies to how far into the
mission the crew member is. It supports human specialists; it does not diagnose.

## Architecture

1. Safety layer (non-LLM): crisis-signal detection that runs before the model. *Not built yet.*
2. RAG over the structured knowledge base (MiniLM + FAISS). *Not built yet.*
3. Llama-3.1-8B-Instruct with a QLoRA fine-tune for tone and persona. *Not built yet.*

## Files in this repo

| File | Purpose |
|---|---|
| `ICE_Astronaut_Psych_SimDB_v8.xlsx` | Literature-derived knowledge base (symptoms, triggers, interventions, temporal patterns) |
| `14_build_grounding_bundles.py` | Links each trigger to its symptoms, a matched intervention and source papers |
| `mission_context.py` | Returns phase context (dominant state, tone, critical events) for a mission day |
| `15_multi_stressor_scenarios.py` | Combines 2-3 phase-plausible stressors into training scenarios |
| `grounding_bundles.json`, `multi_stressor_scenarios.json` | Generated outputs of the two scripts above |
| `lora_pair_generator_v2.jsx` | Claude artifact that turns scenarios into synthetic training pairs (JSONL) |

## Run order

```
pip install -r requirements.txt
python 14_build_grounding_bundles.py
python 15_multi_stressor_scenarios.py
```

Run from the repo root so the relative paths resolve. Then open `lora_pair_generator_v2.jsx`
in Claude to generate and download the training JSONL.

## Status

Data-building scripts written but not yet run end to end on the team's machines.
Synthetic training pairs must be spot-checked by a human before any fine-tuning.
