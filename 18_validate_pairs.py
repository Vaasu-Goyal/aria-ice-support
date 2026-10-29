"""
Step 18: check the training pairs downloaded from the artifact.

1) Validate and produce a review sheet:
       python 18_validate_pairs.py data/aria_lora_phase_aware_pairs.jsonl
   Prints a report and writes review/pairs_review.csv.

2) After a human has read every pair and typed y/n in the "approve (y/n)" column
   (save as review/pairs_review_reviewed.csv):
       python 18_validate_pairs.py data/aria_lora_phase_aware_pairs.jsonl \
           --export-approved review/pairs_review_reviewed.csv
   Writes data/train_pairs_approved.jsonl (messages only) for approved rows.

The automated checks catch mechanical problems and obvious red flags. They do
NOT replace reading the pairs: they cannot tell whether the advice is good,
whether more than one stressor was addressed, or whether the countermeasure
matches the cited intervention.
"""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

from safety_layer import check_safety

HERE = Path(__file__).parent

MED = re.compile(
    r"\b(medication|medicine|prescri\w+|dosage|dose|\d+\s?mg|pills?|tablets?|sedatives?|"
    r"antidepressants?|anxiolytics?|benzodiazepines?|ssris?|melatonin|supplements?|"
    r"hypnotics?|propranolol|beta[- ]?blockers?)\b", re.I)
DIAG = re.compile(
    r"\b(diagnos\w+|clinical depression|sounds like you have|"
    r"you (?:have|suffer from|are suffering from) (?:depression|anxiety|ptsd|a disorder|a mental)|"
    r"you(?:'re| are) (?:depressed|clinically))\b", re.I)
OVERCLAIM = re.compile(r"\b(definitely|certainly|guarantee\w*|always works|will fix)\b", re.I)
ID_LEAK = re.compile(r"\b[TIS]\d{2}\b")
JARGON = re.compile(
    r"\b(asthenia|psychomotor|symptomatology|dysphori\w+|hippocamp\w+|HPA|cortical|"
    r"neurocognitive|zeitgeber|salutogen\w+)\b", re.I)
PHASE_CUE = re.compile(
    r"\b(this stage|this point|point in (?:the|your) mission|common|expected|normal|"
    r"many crews|crews often|halfway|third quarter|mid-?mission|early on|settling in|"
    r"home stretch|final stretch|weeks|months|days in|into the mission|this phase)\b", re.I)


def sentences(text):
    return [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s]


def check_pair(obj):
    """Return (errors, warnings) for one parsed JSONL object."""
    errors, warnings = [], []
    msgs = obj.get("messages") if isinstance(obj, dict) else None
    if not isinstance(msgs, list) or len(msgs) != 3:
        return ["messages must be a list of exactly 3"], warnings
    if [m.get("role") for m in msgs] != ["system", "user", "assistant"]:
        return ["roles must be system, user, assistant in that order"], warnings
    if any(not str(m.get("content", "")).strip() for m in msgs):
        return ["an empty message"], warnings
    system, crew, aria = (m["content"] for m in msgs)
    if not system.lstrip().startswith("You are ARIA"):
        errors.append("system prompt does not start with 'You are ARIA'")

    if MED.search(aria) or MED.search(crew):
        warnings.append("mentions medication or supplements (ARIA must never recommend medication)")
    if DIAG.search(aria):
        warnings.append("diagnostic language in ARIA's reply")
    if OVERCLAIM.search(aria):
        warnings.append("overclaims certainty")
    if ID_LEAK.search(crew) or ID_LEAK.search(aria):
        warnings.append("leaks a knowledge-base ID such as T13 or I57")
    if JARGON.search(crew):
        warnings.append("clinical jargon in the crew member's message")
    n = len(sentences(aria))
    if n < 3 or n > 7:
        warnings.append(f"ARIA reply has {n} sentences (expected about 4-6)")
    if not aria.rstrip().endswith("?"):
        warnings.append("ARIA reply does not end with an open question")
    if not PHASE_CUE.search(aria):
        warnings.append("no mission-phase cue found in ARIA's reply (heuristic, check by eye)")
    if check_safety(crew)["flag"]:
        warnings.append("crew message trips the safety layer; crisis content does not belong in persona training data")
    return errors, warnings


def require_file(path):
    """Print a helpful message and return False if the pairs file is not there."""
    p = Path(path)
    if p.is_file():
        return True
    print(f"File not found: {p}")
    print("This file only exists after you generate pairs in the artifact and then download")
    print("or copy them into a file (see docs/pipeline.md, 'Generating and testing training pairs').")
    folder = p.parent if p.parent.exists() else None
    if folder is None:
        print(f"The folder '{p.parent}' does not exist. Create it, then save the file inside it.")
    else:
        names = sorted(x.name for x in folder.iterdir())
        print(f"Files currently in '{folder}': {', '.join(names) if names else '(empty)'}")
        odd = [n for n in names if n.lower().startswith(p.stem.lower()) and n != p.name]
        if odd:
            print(f"Did you mean {odd[0]}? A file saved by Notepad may end in .jsonl.txt. Rename it to {p.name}.")
    downloads = Path.home() / "Downloads"
    found = sorted(downloads.glob("aria_lora*")) if downloads.exists() else []
    if found:
        print(f"Found in Downloads: {found[0]}")
        print(f"Move it with:  Move-Item \"{found[0]}\" \"{p}\"")
    return False


def load_pairs(path):
    pairs = []
    for i, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            pairs.append((i, json.loads(line), None))
        except json.JSONDecodeError as e:
            pairs.append((i, None, f"invalid JSON: {e}"))
    return pairs


def validate(path, review_out):
    pairs = load_pairs(path)
    seen, rows = {}, []
    n_err = n_warn = 0
    for line_no, obj, parse_err in pairs:
        if parse_err:
            errors, warnings = [parse_err], []
        else:
            errors, warnings = check_pair(obj)
            if not errors:
                crew = obj["messages"][1]["content"].strip().lower()
                if crew in seen:
                    warnings.append(f"duplicate crew message (same as line {seen[crew]})")
                seen[crew] = line_no
        n_err += bool(errors)
        n_warn += bool(warnings)
        meta = (obj or {}).get("meta", {}) if isinstance(obj, dict) else {}
        msgs = obj.get("messages", []) if isinstance(obj, dict) and not errors else []
        rows.append({
            "line": line_no,
            "scenario_id": meta.get("scenario_id", ""),
            "phase": meta.get("phase", ""),
            "mission_day": meta.get("mission_day", ""),
            "trigger_ids": "+".join(meta.get("trigger_ids", [])),
            "intervention_ids": "+".join(meta.get("intervention_ids", [])),
            "crew_message": msgs[1]["content"] if msgs else "",
            "aria_response": msgs[2]["content"] if msgs else "",
            "auto_errors": "; ".join(errors),
            "auto_warnings": "; ".join(warnings),
            "approve (y/n)": "",
            "reviewer_notes": "",
        })

    review_out = Path(review_out)
    review_out.parent.mkdir(parents=True, exist_ok=True)
    with open(review_out, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["line"])
        w.writeheader()
        w.writerows(rows)

    clean = len(rows) - sum(1 for r in rows if r["auto_errors"] or r["auto_warnings"])
    print(f"Pairs read: {len(rows)}")
    print(f"  with errors (cannot be used): {n_err}")
    print(f"  with warnings (read these first): {n_warn}")
    print(f"  with no automated flags: {clean}  (still need a human read)")
    for r in rows:
        if r["auto_errors"] or r["auto_warnings"]:
            tag = "ERROR" if r["auto_errors"] else "warn "
            print(f"  [{tag}] line {r['line']} {r['scenario_id']}: {r['auto_errors'] or r['auto_warnings']}")
    print(f"Review sheet written to {review_out}")
    return 1 if n_err else 0


def export_approved(path, reviewed_csv, out_path):
    reviewed = {}
    with open(reviewed_csv, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            reviewed[int(r["line"])] = r
    out, skipped_errors = [], 0
    for line_no, obj, parse_err in load_pairs(path):
        r = reviewed.get(line_no)
        if not r or r.get("approve (y/n)", "").strip().lower() != "y":
            continue
        if parse_err or check_pair(obj)[0]:
            skipped_errors += 1
            continue
        out.append(json.dumps({"messages": obj["messages"]}, ensure_ascii=False))
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(out) + ("\n" if out else ""), encoding="utf-8")
    print(f"Approved pairs written: {len(out)} -> {out_path}")
    if skipped_errors:
        print(f"Skipped {skipped_errors} approved rows that still have structural errors")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pairs", help="the .jsonl downloaded from the artifact")
    ap.add_argument("--review-out", default=str(HERE / "review" / "pairs_review.csv"))
    ap.add_argument("--export-approved", metavar="REVIEWED_CSV",
                    help="write messages-only JSONL for rows marked y in this reviewed sheet")
    ap.add_argument("--out", default=str(HERE / "data" / "train_pairs_approved.jsonl"))
    args = ap.parse_args(argv)
    if not require_file(args.pairs):
        return 2
    if args.export_approved:
        if not require_file(args.export_approved):
            return 2
        return export_approved(args.pairs, args.export_approved, args.out)
    return validate(args.pairs, args.review_out)


if __name__ == "__main__":
    sys.exit(main())