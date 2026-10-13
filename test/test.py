import json

def test_bundles_and_scenarios():
    assert len(json.load(open("grounding_bundles.json"))) == 63
    assert len(json.load(open("multi_stressor_scenarios.json"))) == 20