"""Tests for 18_validate_pairs.py. The example pairs here are SYNTHETIC fixtures
written only to exercise the checks; they are not training data."""
import csv
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).parent.parent
spec = importlib.util.spec_from_file_location("validate_pairs", ROOT / "18_validate_pairs.py")
vp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vp)

SYSTEM = "You are ARIA, a psychological support companion for astronauts."
GOOD_CREW = "Honestly the days are blurring together and everyone seems on edge lately. I'm not sleeping great either."
GOOD_ARIA = ("That sounds like a heavy stretch, and it's very common around this point in a long mission for tension "
             "and tiredness to build together. A steady wind-down routine can help protect your sleep. "
             "A short crew debrief can also take the edge off the tension. "
             "Which of the two feels easier to try this week?")


def pair(crew=GOOD_CREW, aria=GOOD_ARIA, system=SYSTEM, meta=None):
    obj = {"messages": [{"role": "system", "content": system},
                        {"role": "user", "content": crew},
                        {"role": "assistant", "content": aria}]}
    if meta is not None:
        obj["meta"] = meta
    return obj


def test_good_pair_has_no_flags():
    assert vp.check_pair(pair()) == ([], [])


def test_wrong_roles_is_an_error():
    obj = pair()
    obj["messages"][1]["role"] = "assistant"
    assert vp.check_pair(obj)[0]


def test_wrong_message_count_is_an_error():
    assert vp.check_pair({"messages": []})[0]


def test_system_prompt_must_be_aria():
    assert vp.check_pair(pair(system="You are a helpful assistant."))[0]


def test_medication_is_flagged():
    _, w = vp.check_pair(pair(aria=GOOD_ARIA.replace("wind-down routine", "sleeping pill")))
    assert any("medication" in x for x in w)


def test_diagnosis_is_flagged():
    _, w = vp.check_pair(pair(aria=GOOD_ARIA + " Sounds like you have depression."))
    assert any("diagnostic" in x for x in w)


def test_id_leak_is_flagged():
    _, w = vp.check_pair(pair(aria=GOOD_ARIA.replace("crew debrief", "crew debrief (I14)")))
    assert any("ID" in x for x in w)


def test_missing_question_is_flagged():
    _, w = vp.check_pair(pair(aria=GOOD_ARIA.replace("Which of the two feels easier to try this week?", "Try both.")))
    assert any("question" in x for x in w)


def test_crisis_text_in_crew_message_is_flagged():
    _, w = vp.check_pair(pair(crew="I want to die and nothing helps."))
    assert any("safety layer" in x for x in w)


def test_validate_flags_duplicates_and_bad_json(tmp_path, capsys):
    f = tmp_path / "p.jsonl"
    f.write_text("\n".join([json.dumps(pair()), json.dumps(pair()), "not json"]), encoding="utf-8")
    code = vp.main([str(f), "--review-out", str(tmp_path / "review.csv")])
    assert code == 1  # a structural error exists
    rows = list(csv.DictReader(open(tmp_path / "review.csv", encoding="utf-8-sig")))
    assert len(rows) == 3
    assert "duplicate" in rows[1]["auto_warnings"]
    assert "invalid JSON" in rows[2]["auto_errors"]


def test_export_only_includes_rows_marked_y(tmp_path):
    f = tmp_path / "p.jsonl"
    other = pair(crew="Another day, another checklist, and my patience is thin.")
    f.write_text("\n".join([json.dumps(pair(meta={"scenario_id": "PH1-1"})), json.dumps(other)]), encoding="utf-8")
    review = tmp_path / "review.csv"
    vp.main([str(f), "--review-out", str(review)])
    rows = list(csv.DictReader(open(review, encoding="utf-8-sig")))
    rows[0]["approve (y/n)"] = "y"
    rows[1]["approve (y/n)"] = "n"
    with open(review, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    out = tmp_path / "approved.jsonl"
    vp.main([str(f), "--export-approved", str(review), "--out", str(out)])
    lines = out.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    assert set(json.loads(lines[0]).keys()) == {"messages"}  # meta stripped for training
