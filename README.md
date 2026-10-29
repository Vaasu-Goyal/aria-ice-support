# ARIA: mission-phase-aware psychological support assistant

Decision-support assistant for crews in Isolated, Confined and Extreme (ICE) environments.
It aims to assess several concurrent stressors and tailor its replies to how far into the
mission the crew member is. It supports human specialists. **It does not diagnose and it
never recommends medication.**

Team direction: the model should evaluate all the stresses a person may be going through,
know where they are in the mission, and talk and advise accordingly.

## Architecture

```
crew message -> 1. Safety layer (non-LLM) -> 2. RAG over the KB -> 3. Llama-3.1-8B-Instruct + LoRA -> reply
                  crisis? stop and escalate    facts with sources     tone and persona (ARIA)
```

## Status

| Component | State |
|---|---|
| Knowledge base (`ICE_Astronaut_Psych_SimDB_v8.xlsx`) | Built from the literature review |
| Data pipeline (steps 14-17) | Built and tested. Pairings reviewed by an expert (see `docs/review_log.md`) |
| Safety layer (`safety_layer.py`) | Rule-based baseline built and tested. **Not clinically validated** (see `docs/safety_layer.md`) |
| Synthetic training pairs | Generator artifact and validator (`18_validate_pairs.py`) built and tested. **Pairs not yet generated or human-checked** |
| RAG (MiniLM + FAISS) | Not started |
| QLoRA fine-tune | Not started |
| Inference context assembler (mission day and stressors from a live message) | Not started |
| Evaluation harness | Not started |

## Quick start (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

python .\14_build_grounding_bundles.py
python .\16_apply_review.py
python .\15_multi_stressor_scenarios.py
python .\17_build_artifact.py
pytest
```

After generating pairs in the artifact and saving the `.jsonl` into `data\`:

```powershell
python .\18_validate_pairs.py data\aria_lora_phase_aware_pairs.jsonl
```

Run the steps in this order (14, 16, 15, 17). Run from the repo root.
Then open `artifacts/lora_pair_generator.jsx` as an artifact in Claude, generate the pairs,
and download the `.jsonl`. The full workflow, including how to review the pairs, is in `docs/pipeline.md`.

## Repo layout

| Path | Purpose |
|---|---|
| `ICE_Astronaut_Psych_SimDB_v8.xlsx` | Knowledge base: symptoms, triggers, interventions, cause-effect chains, temporal patterns |
| `mission_context.py` | Returns the phase context (dominant state, tone, critical events) for a mission day |
| `14_build_grounding_bundles.py` | Links each trigger to symptoms, a matched intervention and source papers |
| `16_apply_review.py` | Applies the expert review; writes the reviewed bundles and `docs/review_log.md` |
| `15_multi_stressor_scenarios.py` | Combines 2-3 phase-plausible stressors into scenarios |
| `17_build_artifact.py` | Embeds the scenarios into the pair-generator artifact |
| `18_validate_pairs.py` | Checks generated pairs and exports the human-approved ones for training |
| `safety_layer.py` | Crisis-language detection that runs before the model |
| `review/` | Review sheets: blank template (generated) and the expert-reviewed sheet (input) |
| `artifacts/` | Claude artifact template and generated generator |
| `docs/` | Documentation (below) |
| `tests/` | Safety-layer tests and data-rule tests |

## Documentation

- `docs/pipeline.md`: what each step reads and writes, and how to re-run after changes
- `docs/review_log.md`: every pairing decision from the expert review (generated; do not edit)
- `docs/decisions.md`: why things are the way they are, and the open questions
- `docs/safety_layer.md`: how the safety layer works and what it cannot do

## Ground rules

- Synthetic training pairs are LLM-generated. A human must read them before any fine-tuning.
- Keep third-party datasets in `data/raw/` (git-ignored). Check each licence before redistributing.
- Never commit API keys or model weights.
- Work on a branch per component and merge through pull requests.
