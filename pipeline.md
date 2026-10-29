# Data pipeline

Run order: **14 -> 16 -> 15 -> 17**, from the repo root, with the virtual environment active.
Step 16 sits before 15 because 15 reads the *reviewed* bundles.

```
ICE_Astronaut_Psych_SimDB_v8.xlsx
        |
   [14] build bundles ----> grounding_bundles.json (unreviewed)
        |                   review/bundle_review_template.csv (blank sheet for the reviewer)
        |
   (human review fills review/bundle_review_reviewed.csv)
        |
   [16] apply review ----> grounding_bundles_reviewed.json
        |                   docs/review_log.md
        |
   [15] build scenarios --> multi_stressor_scenarios.json
        |
   [17] build artifact ---> artifacts/lora_pair_generator.jsx
        |
   (generate in Claude, download .jsonl)
        |
   [18] validate pairs ---> review/pairs_review.csv
        |                   (human approves) -> data/train_pairs_approved.jsonl
```

## Steps

### 14_build_grounding_bundles.py
Reads the symptoms, triggers and interventions sheets. For each of the 63 triggers it finds the
best-matching intervention by following the sheet's own ID links, and keeps the source-paper
citations. Candidates are ranked by: direct hit on the trigger ID, then how many of the trigger's
linked symptoms the intervention targets, then evidence strength. The next three candidates are
kept as alternatives.
This is a heuristic with ties. It is why step 16 exists.
Writes `review/bundle_review_template.csv`, which is **blank by design**. A person fills it in.

### Human review (not a script)
The reviewer opens the sheet and, for each of the 63 rows, fills two columns:
- `verdict (good/weak/wrong)`
- `better_intervention_id` (only when weak or wrong and a better one is known)

Save the filled sheet as `review/bundle_review_reviewed.csv`. Step 14 never touches that file.

### 16_apply_review.py
Validates the sheet (every trigger present, verdicts valid, replacement IDs exist) and stops with a
list of problems if not. Then applies the rules in `docs/decisions.md` (D4, D5). Writes
`grounding_bundles_reviewed.json` and regenerates `docs/review_log.md`.
Set `REVIEWER` at the top of the script to the reviewer's name and role.

### 15_multi_stressor_scenarios.py
Uses only bundles marked `usable_for_training`. Scores each against each mission phase by overlap
between the bundle's symptom IDs and the phase's "Key Symptoms Active" (from `6_TemporalPatterns`).
Builds up to four scenarios per phase, each combining 2-3 co-occurring stressors with that phase's
dominant state, expected tone and critical events. Random choices use a fixed seed, so output is
reproducible.

### 17_build_artifact.py
Embeds the scenarios into `artifacts/lora_pair_generator_template.jsx` and writes
`artifacts/lora_pair_generator.jsx`. Edit the template, not the generated file.

### mission_context.py
Not run directly. `phase_for_day(day)` returns the literature-derived context for a mission day
(assumes a 500-day mission, phases PH1-PH5). Used by step 15 and intended for the live assistant.

## Generating and testing training pairs

1. Open `artifacts/lora_pair_generator.jsx` as an artifact in Claude and click generate.
   It calls the Claude API from the browser, so no key is needed. It takes a few minutes.
2. Click download. Save the `.jsonl` into `data/`. Each line holds the conversation (`messages`)
   and where it came from (`meta`: scenario, phase, trigger IDs, intervention IDs, sources).
3. Run the validator:
   ```powershell
   python .\18_validate_pairs.py data\aria_lora_phase_aware_pairs.jsonl
   ```
   It prints a report and writes `review/pairs_review.csv`.
4. Read the report. **Errors** mean a pair is structurally unusable. **Warnings** mean read that pair first.
5. Read every pair, including the ones with no flags. In `review/pairs_review.csv` type `y` or `n` in the
   `approve (y/n)` column, and save the file as `review/pairs_review_reviewed.csv`.
6. Export the approved pairs (messages only, with `meta` removed) for training:
   ```powershell
   python .\18_validate_pairs.py data\aria_lora_phase_aware_pairs.jsonl --export-approved review\pairs_review_reviewed.csv
   ```
   This writes `data/train_pairs_approved.jsonl`.

### What the validator checks automatically
| Check | Type |
|---|---|
| Valid JSON, exactly three messages in the order system, user, assistant, none empty, system prompt is ARIA's | Error |
| Mentions medication or supplements | Warning |
| Diagnostic language ("sounds like you have depression") | Warning |
| Overclaiming certainty ("definitely", "guaranteed") | Warning |
| Knowledge-base IDs leaked into the text (T13, I57) | Warning |
| Clinical jargon in the crew member's message | Warning |
| ARIA's reply is not about 4-6 sentences, or does not end with an open question | Warning |
| No mission-phase cue in ARIA's reply (a rough keyword heuristic) | Warning |
| Crew message trips the safety layer (crisis content does not belong in persona training data) | Warning |
| Duplicate crew messages | Warning |

### What it cannot check (a human must)
- Is the advice sensible, and does the tone sound like a crew member and a supportive companion?
- Does ARIA address **more than one** of the stressors?
- Does the suggestion match the countermeasure cited in `meta`?
- Does the reply fit the mission phase, beyond a keyword?

Checklist when reading a pair:
- crew voice sounds natural, not clinical
- ARIA never diagnoses and never overstates certainty
- more than one stressor is addressed
- no medication is mentioned or recommended
- the suggestion matches the cited intervention
- the reply fits where the crew member is in the mission

The pairs are single exchanges, not multi-turn conversations.

## After a change
| If you change | Re-run |
|---|---|
| the spreadsheet | 14, 16, 15, 17 (and re-check the review for new or changed rows) |
| the reviewed sheet | 16, 15, 17 |
| the artifact template | 17 (then re-generate pairs) |
| `safety_layer.py` | `pytest` |

Always finish with `pytest`.
