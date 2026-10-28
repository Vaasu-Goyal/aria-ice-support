"""
Checks that enforce the review rules on the generated data.
Run steps 14, 16 and 15 first (see docs/pipeline.md), then: pytest
"""
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent


def load(name):
    return json.load(open(ROOT / name, encoding="utf-8"))


@pytest.fixture(scope="module")
def bundles():
    return load("grounding_bundles_reviewed.json")


@pytest.fixture(scope="module")
def scenarios():
    return load("multi_stressor_scenarios.json")


def test_every_trigger_has_a_reviewed_bundle(bundles):
    assert len(bundles) == 63
    assert all(b["review"]["verdict"] in {"good", "weak", "wrong"} for b in bundles)


def test_no_pharmacological_intervention_is_usable(bundles):
    for b in bundles:
        if b["usable_for_training"]:
            assert not re.search(r"pharmacolog|antiviral", b["intervention_category"], re.I), b["trigger_id"]


def test_usable_bundles_have_source_citations(bundles):
    for b in bundles:
        if b["usable_for_training"]:
            assert b["sources"], f"{b['trigger_id']} has no sources"


def test_excluded_bundles_record_a_reason(bundles):
    for b in bundles:
        if not b["usable_for_training"]:
            assert b["review"]["reason"], f"{b['trigger_id']} excluded without a reason"


def test_scenarios_use_only_usable_triggers(bundles, scenarios):
    usable = {b["trigger_id"] for b in bundles if b["usable_for_training"]}
    for s in scenarios:
        for st in s["stressors"]:
            assert st["trigger_id"] in usable, f"{s['scenario_id']} uses excluded {st['trigger_id']}"


def test_scenarios_cover_all_five_phases(scenarios):
    assert {s["phase_id"] for s in scenarios} == {"PH1", "PH2", "PH3", "PH4", "PH5"}


def test_each_scenario_has_multiple_stressors(scenarios):
    assert all(len(s["stressors"]) >= 2 for s in scenarios)
