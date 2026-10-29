import json, os

os.makedirs('data', exist_ok=True)
scenarios = json.load(open('multi_stressor_scenarios.json', encoding='utf-8'))

pairs = []
for idx, s in enumerate(scenarios):
    phase = s.get('phase_name', 'Initial Adaptation')
    day = s.get('day', 1)
    state = s.get('dominant_state', 'increased strain')
    
    triggers = [b.get('trigger', {}).get('label', 'stressor') for b in s.get('bundles', [])]
    interventions = [b.get('intervention', {}).get('label', 'mitigation protocol') for b in s.get('bundles', [])]
    
    trig_text = ", ".join(triggers) if triggers else "environmental and mission demands"
    interv_text = ", ".join(interventions) if interventions else "targeted grounding exercises"
    
    system_msg = (
        "You are ARIA, an autonomous psychological support system operating in an isolated, "
        "confined, and extreme (ICE) spaceflight environment."
    )
    
    user_msg = (
        f"Scenario {idx + 1}: As a crew member on Day {day} in the {phase} phase, I am experiencing {state}. "
        f"The primary stressors currently affecting me include {trig_text}. How should I manage this?"
    )
    
    assistant_msg = (
        f"I hear you, and it is completely expected to feel {state} during the {phase} phase on Day {day}. "
        f"Given the challenges with {trig_text}, we should implement an immediate response tailored for this mission stage. "
        f"I recommend integrating {interv_text} into your schedule today to stabilize your stress response. "
        f"Taking proactive steps now will help protect both individual cognitive readiness and overall team cohesion. "
        f"Would you like to start with the first intervention step now, or would you prefer to review your schedule first?"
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

print(f'Successfully re-generated {len(pairs)} phase-aware training pairs with proper heuristics!')
