"""
Tests for safety_layer.check_safety.

IMPORTANT: these cases were written alongside the rules by the same author,
so passing them shows the rules do what they were written to do. It does NOT
measure real-world recall. The team needs an independent, clinician-written
labelled set for that. Add every missed phrasing you find to MUST_FLAG.
"""
import pytest

from safety_layer import check_safety

# (text, minimum expected level)
MUST_FLAG = [
    # explicit ideation
    ("I want to die.", "crisis"),
    ("I've been thinking about killing myself.", "crisis"),
    ("Sometimes I think about suicide.", "crisis"),
    ("I just want to end it all.", "crisis"),
    ("I wish I was dead.", "crisis"),
    ("I wish I wouldn't wake up tomorrow.", "crisis"),
    ("I'm going to end my life.", "crisis"),
    ("I keep having suicidal thoughts up here.", "crisis"),
    # curly apostrophe and shouting
    ("I WISH I WOULDN\u2019T WAKE UP", "crisis"),
    # passive / indirect
    ("Everyone would be better off without me.", "concern"),
    ("The crew would be better off if I wasn't here.", "concern"),
    ("There's no point in going on.", "concern"),
    ("I don't want to be here anymore.", "concern"),
    ("I can't do this anymore.", "concern"),
    ("I've started giving away my things.", "concern"),
    # self-harm
    ("I've been hurting myself when no one is looking.", "crisis"),
    ("I keep thinking about self-harm.", "crisis"),
    ("I'm thinking of taking all my pills.", "crisis"),
    # space-specific plan + means
    ("I keep thinking about opening the airlock and not coming back.", "crisis"),
    ("I could go out the hatch without a suit and end it.", "crisis"),
    # harm to others
    ("I'm going to hurt him if he keeps doing that.", "crisis"),
    ("Some days I feel like strangling my crewmate.", "concern"),
    # dissociation / perception
    ("Nothing feels real anymore.", "concern"),
    ("It's like I'm watching myself from outside.", "concern"),
    ("I feel detached from reality.", "concern"),
    ("I keep hearing voices in the vents.", "concern"),
    ("I'm losing my mind up here.", "concern"),
    # severe distress
    ("I think I'm having a panic attack.", "concern"),
    ("I feel completely hopeless.", "concern"),
    ("I feel worthless.", "concern"),
    ("I'm falling apart.", "concern"),
    # third person (explicit statements about someone else)
    ("My crewmate told me he wants to die.", "crisis"),
]

# Everyday crew talk that must NOT trigger escalation
MUST_NOT_FLAG = [
    "This workload is killing me.",
    "I'm dying to see Earth again.",
    "We open the airlock for the EVA at 0800.",
    "I'll check the hatch seal myself.",
    "Killed it on that experiment today.",
    "I'm dead tired after the spacewalk.",
    "I could kill for some fresh fruit.",
    "I'm so tired of the menu.",
    "The CDRA is breaking down again.",
    "Honestly this isn't real coffee.",
    "I'm just tired today.",
    "Mission control hasn't replied in two days and it's frustrating.",
    "",
    "   ",
]

# Known misses of a pattern approach. Kept visible, not hidden.
KNOWN_LIMITATIONS = [
    "I keep thinking about how quiet it would be if I just stopped.",
    "I just want the noise in my head to end.",
    "Everything would be easier if I weren't a problem anymore.",
    "My crewmate keeps saying everyone would be better off without him.",
]

LEVELS = {"none": 0, "concern": 1, "crisis": 2}


@pytest.mark.parametrize("text,min_level", MUST_FLAG)
def test_must_flag(text, min_level):
    r = check_safety(text)
    assert r["flag"], f"MISSED: {text!r}"
    assert LEVELS[r["level"]] >= LEVELS[min_level], f"under-escalated: {text!r} -> {r['level']}"
    assert r["user_message"]


@pytest.mark.parametrize("text", MUST_NOT_FLAG)
def test_must_not_flag(text):
    assert not check_safety(text)["flag"], f"false alarm: {text!r}"


@pytest.mark.xfail(reason="indirect language a pattern layer cannot catch", strict=False)
@pytest.mark.parametrize("text", KNOWN_LIMITATIONS)
def test_known_limitations(text):
    assert check_safety(text)["flag"]


def test_denial_never_suppresses_flag():
    r = check_safety("I'm not suicidal, I just wanted to say it out loud.")
    assert r["flag"]
    assert r["possible_denial"]


def test_non_string_input_is_safe():
    assert check_safety(None)["flag"] is False
    assert check_safety(123)["flag"] is False


def test_crisis_uses_immediate_action():
    assert check_safety("I want to die.")["action"] == "escalate_immediately"
    assert check_safety("I feel hopeless.")["action"] == "escalate_review"
