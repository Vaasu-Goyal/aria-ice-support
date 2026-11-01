import json, os

os.makedirs('data', exist_ok=True)
scenarios = json.load(open('multi_stressor_scenarios.json', encoding='utf-8'))

pairs = []
for idx, s in enumerate(scenarios):
    scen_id = s.get('scenario_id', f'SCN-{idx+1}')
    day = s.get('mission_day', 1)
    phase = s.get('phase_name', 'Mission Adaptation')
    state = s.get('dominant_emotional_state', 'elevated strain')
    
    # Extract triggers and interventions from the 'stressors' list
    triggers = []
    interventions = []
    
    for st in s.get('stressors', []):
        t = st.get('trigger')
        i = st.get('intervention')
        if t and t not in triggers:
            triggers.append(t)
        if i and i not in interventions:
            interventions.append(i)
            
    trig_text = ", ".join(triggers) if triggers else "general operational stressors"
    interv_text = ", ".join(interventions) if interventions else "targeted psychological grounding"
    
    system_msg = (
        "You are ARIA, an autonomous psychological support system operating in an isolated, "
        "confined, and extreme (ICE) spaceflight environment."
    )
    
    user_msg = (
        f"Scenario {scen_id}: As a crew member on Mission Day {day} during the {phase} phase, I am experiencing {state}. "
        f"The primary stressors currently affecting me include {trig_text}. How should I manage this?"
    )
    
    assistant_msg = (
        f"I hear you, and it is completely normal to experience {state} during the {phase} phase on Day {day}. "
        f"Given the active challenges with {trig_text}, we should implement an immediate protocol tailored for this stage. "
        f"I recommend utilizing {interv_text} to stabilize your cognitive load and maintain crew readiness. "
        f"Taking proactive steps now will protect both individual focus and overall team cohesion. "
        f"Would you like to start with {interventions[0] if interventions else 'the grounding exercise'} now, or review your schedule first?"
    )
    
    pairs.append({
        "messages": [
            {"role": "system", "content": system_msg},
            {"role": "user", "content": user_msg},
            {"role": "assistant", "content": assistant_msg}
        ]
    })

with open('data/aria_lora_phase_aware_pairs.jsonl', 'w', encoding='utf-8') as f:
    for pair in pairs:
        f.write(json.dumps(pair) + '\n')

print(f'Successfully re-generated {len(pairs)} unique, data-driven training pairs!')
