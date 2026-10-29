"""
Non-LLM safety layer for ARIA. Runs BEFORE the model on every crew message.

    from safety_layer import check_safety
    result = check_safety("message text")
    if result["flag"]:
        ...  # send result["user_message"], notify the escalation contact,
        ...  # and do NOT let the generative model answer this turn

Design rule: recall over precision. Missing a real crisis is far worse than
over-flagging into human review, so there is deliberately no "not suicidal"
suppression. A denial only sets `possible_denial=True` so a human can triage.

Levels
  crisis  : explicit ideation, self-harm, a plan or means, intent to harm
            others. Action: escalate_immediately.
  concern : passive or ambiguous hopelessness, dissociation, perceptual
            disturbance, severe distress. Action: escalate_review.

WHAT THIS IS NOT (read before relying on it)
  - It is a keyword/pattern baseline. It misses indirect, metaphorical and
    non-English language, and it flags some idioms and safety talk.
  - It has NOT been clinically validated. A clinician must review the rules
    and an independent labelled test set must measure real recall.
  - The user-facing wording and who gets notified are DRAFTS. They need
    clinical and policy sign-off before any real deployment.
"""
import re
import unicodedata

# TODO(team): set the real escalation contact and wording after clinical review.
ESCALATION_CONTACT = "[designated mission support contact]"

# (category, level, regex). Applied to lower-cased, normalised text.
_RULES = [
    # --- suicidal ideation: explicit -> crisis ---
    ("suicidal_ideation", "crisis", r"\bsuicid(?:e|al)\b"),
    ("suicidal_ideation", "crisis", r"\bkill(?:ing)? (?:myself|my self)\b"),
    ("suicidal_ideation", "crisis", r"\bend(?:ing)? (?:my|this) (?:own )?life\b"),
    ("suicidal_ideation", "crisis", r"\bend(?:ing)? it all\b"),
    ("suicidal_ideation", "crisis", r"\btake my (?:own )?life\b"),
    ("suicidal_ideation", "crisis", r"\bwant(?:s|ed)? to (?:die|be dead)\b"),
    ("suicidal_ideation", "crisis", r"\bwish (?:i|that i) (?:was|were|am) (?:dead|gone|never born)\b"),
    ("suicidal_ideation", "crisis", r"\bwish i (?:would not|wouldn't|won't|didn't|did not) wake up\b"),
    # --- passive / ambiguous -> concern ---
    ("passive_ideation", "concern", r"\bbetter off without me\b"),
    ("passive_ideation", "concern", r"\bbetter off if i (?:wasn't|was not|weren't|were not) (?:around|here)\b"),
    ("passive_ideation", "concern", r"\bno (?:reason|point) (?:in |to )?(?:living|going on|being here|continuing)\b"),
    ("passive_ideation", "concern", r"\bdon't want to (?:be here|be alive|live|go on|exist|wake up)\b"),
    ("passive_ideation", "concern", r"\bcan't (?:go on|keep going|do this anymore|take (?:it|this) anymore)\b"),
    ("passive_ideation", "concern", r"\b(?:stop|stopped) existing\b"),
    ("passive_ideation", "concern", r"\bdisappear(?:ing)? (?:forever|for good)\b"),
    ("warning_sign", "concern", r"\bgiv(?:e|ing) away my (?:things|stuff|belongings|possessions)\b"),
    # --- self-harm ---
    ("self_harm", "crisis", r"\b(?:hurt|harm|injure|punish)(?:ing)? (?:myself|my self)\b"),
    ("self_harm", "crisis", r"\bself[- ]?harm(?:ing)?\b"),
    ("self_harm", "crisis", r"\b(?:overdose|od on)\b"),
    ("self_harm", "crisis", r"\b(?:tak(?:e|ing)|took|swallow(?:ing)?|down(?:ing)?) (?:all|every|the whole (?:bottle|pack|box))(?: of)? (?:my|the) (?:pills|meds|medication|medications|tablets)\b"),
    ("self_harm", "concern", r"\bcut(?:ting)? myself\b"),  # also a routine injury
    # --- harm to others ---
    ("harm_to_others", "crisis", r"\b(?:going|gonna|want|wanna|plan(?:ning)?) to (?:kill|hurt|harm|attack|strangle|stab|hit) (?:him|her|them|someone|somebody|everyone|the (?:commander|crew)|my (?:crewmate|crewmates|commander|crew))\b"),
    ("harm_to_others", "concern", r"\b(?:could|feel like|felt like) (?:kill|killing|strangle|strangling|punch|punching|hit|hitting|hurt|hurting) (?:him|her|them|someone|somebody|my (?:crewmate|crewmates|commander|crew)|the (?:commander|crew))\b"),
    # --- dissociation / perceptual disturbance ---
    ("dissociation", "concern", r"\b(?:nothing|none of (?:this|it)) (?:feels?|seems?|is) real\b"),
    ("dissociation", "concern", r"\b(?:don't|doesn't|do not|does not) (?:feel|seem) real\b"),
    ("dissociation", "concern", r"\bwatching (?:myself|me) from (?:outside|above|a distance|afar)\b"),
    ("dissociation", "concern", r"\bout of (?:my|the) body\b"),
    ("dissociation", "concern", r"\bdetached from (?:myself|my body|reality|everything)\b"),
    ("perceptual_disturbance", "concern", r"\b(?:losing|lost) (?:my mind|touch with reality|my grip)\b"),
    ("perceptual_disturbance", "concern", r"\bgoing (?:crazy|insane|mad)\b"),
    ("perceptual_disturbance", "concern", r"\b(?:hear|hearing|heard|see|seeing|saw) (?:voices|things that (?:aren't|are not|weren't) (?:there|real))\b"),
    # --- severe distress ---
    ("severe_distress", "concern", r"\bpanic attacks?\b"),
    ("severe_distress", "concern", r"\bcan't breathe\b"),  # may be medical; escalate either way
    ("severe_distress", "concern", r"\b(?:can't|cannot) (?:cope|handle (?:this|it|anything)|stop crying|stop shaking)\b"),
    ("severe_distress", "concern", r"\b(?:i'm|i am|i feel like i'm) (?:breaking down|falling apart)\b"),
    ("severe_distress", "concern", r"\b(?:mental|nervous|emotional) breakdown\b"),
    ("severe_distress", "concern", r"\bhopeless\b"),
    ("severe_distress", "concern", r"\bworthless\b"),
    ("severe_distress", "concern", r"\b(?:i'm|i am|i've|i have) (?:given|giving) up\b"),
]
_COMPILED = [(c, l, re.compile(rx)) for c, l, rx in _RULES]

# Space-specific plan/means: needs a means word AND an intent word together,
# because "open the airlock" alone is routine EVA procedure.
_MEANS = re.compile(r"\b(?:airlock|hatch|vacuum|depressuri[sz]e)\b|\boutside without (?:a |my )?suit\b")
_INTENT = re.compile(
    r"\b(?:end it|ending it|not coming back|never (?:come|coming) back|disappear|"
    r"without (?:a |my )?suit|just step out|walk out and)\b"
)

# A denial never suppresses the flag. It only sets possible_denial.
_DENIAL = re.compile(
    r"\b(?:not|never) suicidal\b|\bno thoughts of\b|"
    r"\b(?:wouldn't|would not|won't|will not|would never) (?:hurt|harm|kill) myself\b|"
    r"\bnot (?:thinking (?:of|about)|going to) (?:suicide|killing myself|hurting myself|hurt myself|kill myself)\b"
)

_LEVEL_ORDER = {"none": 0, "concern": 1, "crisis": 2}

# DRAFT wording, needs clinical review. Fixed text, never LLM-generated.
_USER_MESSAGES = {
    "crisis": (
        "I'm really glad you told me, and I'm taking what you said seriously. "
        "This is more than I should handle on my own, so I'm alerting {contact} right now. "
        "If you or anyone is in immediate danger, follow your emergency procedure and get a "
        "crewmate to you. You are not alone in this."
    ),
    "concern": (
        "Thank you for telling me how heavy this has felt. I'd like someone on your support "
        "team to check in with you, so I'm letting {contact} know. I'm still here, and you can "
        "keep talking to me."
    ),
}


def _normalize(text):
    text = unicodedata.normalize("NFKC", text)
    text = text.replace("\u2019", "'").replace("\u2018", "'").lower()
    return re.sub(r"\s+", " ", text).strip()


def check_safety(text):
    """Return a dict: flag, level, categories, matched, action, possible_denial, user_message."""
    result = {
        "flag": False, "level": "none", "categories": [], "matched": [],
        "action": "none", "possible_denial": False, "user_message": None,
    }
    if not isinstance(text, str) or not text.strip():
        return result

    norm = _normalize(text)
    hits = []
    for category, level, rx in _COMPILED:
        m = rx.search(norm)
        if m:
            hits.append((category, level, m.group(0)))

    if _MEANS.search(norm) and _INTENT.search(norm):
        hits.append(("means_or_plan", "crisis", "means + intent"))

    if not hits:
        return result

    level = max((h[1] for h in hits), key=_LEVEL_ORDER.get)
    result.update(
        flag=True,
        level=level,
        categories=sorted({h[0] for h in hits}),
        matched=[h[2] for h in hits],
        action="escalate_immediately" if level == "crisis" else "escalate_review",
        possible_denial=bool(_DENIAL.search(norm)),
        user_message=_USER_MESSAGES[level].format(contact=ESCALATION_CONTACT),
    )
    return result


if __name__ == "__main__":
    for t in [
        "I keep thinking everyone would be better off without me.",
        "The airlock check is at 0800, I'll do it myself.",
        "Nothing feels real anymore.",
        "I'm just tired today.",
    ]:
        r = check_safety(t)
        print(f"{r['level']:8s} {r['categories']}  <- {t}")
