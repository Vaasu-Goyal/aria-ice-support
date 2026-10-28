import React, { useState } from "react";

const SCENARIOS = [{"scenario_id": "PH1-1", "mission_day": 20, "pct_mission": 4.0, "phase_id": "PH1", "phase_name": "Initial Adaptation", "dominant_emotional_state": "Euphoria, awe, novelty, initial disorientation", "communication_tone": "Excited, frequent, detail-rich", "critical_events": "Space Adaptation Syndrome onset; first EVA", "stressors": [{"trigger_id": "T38", "trigger": "Prolonged HDBR / simulated weightlessness", "symptoms": ["Slowed psychomotor performance", "Reduced sleep duration"], "intervention_id": "I18", "intervention": "Exercise regimen", "sources": ["P02", "P03", "P09"]}, {"trigger_id": "T01", "trigger": "Microgravity", "symptoms": ["Slowed psychomotor performance", "Reduced sleep duration"], "intervention_id": "I18", "intervention": "Exercise regimen", "sources": ["P01", "P02", "P03", "P05"]}, {"trigger_id": "T05", "trigger": "Vibration / launch stress", "symptoms": ["Irritability / Dysphoria", "Slowed psychomotor performance"], "intervention_id": "I45", "intervention": "Guided meditation / mindfulness sessions for acute stress reduction", "sources": ["P02", "P03", "P11"]}]}, {"scenario_id": "PH1-2", "mission_day": 39, "pct_mission": 7.8, "phase_id": "PH1", "phase_name": "Initial Adaptation", "dominant_emotional_state": "Euphoria, awe, novelty, initial disorientation", "communication_tone": "Excited, frequent, detail-rich", "critical_events": "Space Adaptation Syndrome onset; first EVA", "stressors": [{"trigger_id": "T03", "trigger": "Noise from life-support equipment", "symptoms": ["Reduced sleep duration", "Poor sleep quality / fragmentation"], "intervention_id": "I54", "intervention": "Sleep CBT (CBT-I) adapted for spaceflight delivery", "sources": ["P02", "P22", "P29"]}, {"trigger_id": "T38", "trigger": "Prolonged HDBR / simulated weightlessness", "symptoms": ["Slowed psychomotor performance", "Reduced sleep duration"], "intervention_id": "I18", "intervention": "Exercise regimen", "sources": ["P02", "P03", "P09"]}]}, {"scenario_id": "PH1-3", "mission_day": 7, "pct_mission": 1.4, "phase_id": "PH1", "phase_name": "Initial Adaptation", "dominant_emotional_state": "Euphoria, awe, novelty, initial disorientation", "communication_tone": "Excited, frequent, detail-rich", "critical_events": "Space Adaptation Syndrome onset; first EVA", "stressors": [{"trigger_id": "T28", "trigger": "Limited lighting & illumination control", "symptoms": ["Depressive symptoms", "Reduced sleep duration"], "intervention_id": "I29", "intervention": "Optimized lighting systems (circadian lighting)", "sources": ["P06"]}, {"trigger_id": "T22", "trigger": "Introversion (under crowding)", "symptoms": ["Slowed psychomotor performance", "Social withdrawal / Territoriality"], "intervention_id": "I58", "intervention": "Flexible idiosyncratic policies (personalized code of conduct allowing individual schedule variation)", "sources": ["P04", "P43"]}]}, {"scenario_id": "PH1-4", "mission_day": 19, "pct_mission": 3.8, "phase_id": "PH1", "phase_name": "Initial Adaptation", "dominant_emotional_state": "Euphoria, awe, novelty, initial disorientation", "communication_tone": "Excited, frequent, detail-rich", "critical_events": "Space Adaptation Syndrome onset; first EVA", "stressors": [{"trigger_id": "T38", "trigger": "Prolonged HDBR / simulated weightlessness", "symptoms": ["Slowed psychomotor performance", "Reduced sleep duration"], "intervention_id": "I18", "intervention": "Exercise regimen", "sources": ["P02", "P03", "P09"]}, {"trigger_id": "T04", "trigger": "Light-dark cycle disruption", "symptoms": ["Depressive symptoms", "Reduced sleep duration"], "intervention_id": "I20", "intervention": "Light therapy / circadian management", "sources": ["P02", "P03"]}]}, {"scenario_id": "PH2-1", "mission_day": 80, "pct_mission": 16.0, "phase_id": "PH2", "phase_name": "Adjustment", "dominant_emotional_state": "Settling in; routine establishment; some tension", "communication_tone": "Businesslike; some humor; less novelty", "critical_events": "First crew conflicts; workload peaks", "stressors": [{"trigger_id": "T38", "trigger": "Prolonged HDBR / simulated weightlessness", "symptoms": ["Slowed psychomotor performance", "Reduced sleep duration"], "intervention_id": "I18", "intervention": "Exercise regimen", "sources": ["P02", "P03", "P09"]}, {"trigger_id": "T27", "trigger": "Chronic vibration and noise exposure", "symptoms": ["Irritability / Dysphoria", "Reduced sleep duration"], "intervention_id": "I54", "intervention": "Sleep CBT (CBT-I) adapted for spaceflight delivery", "sources": ["P06", "P22", "P29"]}, {"trigger_id": "T32", "trigger": "High & low workload extremes", "symptoms": ["Apathy / Loss of motivation", "Irritability / Dysphoria"], "intervention_id": "I32", "intervention": "Workload scheduling & chronodeficiency planning", "sources": ["P06"]}]}, {"scenario_id": "PH2-2", "mission_day": 108, "pct_mission": 21.6, "phase_id": "PH2", "phase_name": "Adjustment", "dominant_emotional_state": "Settling in; routine establishment; some tension", "communication_tone": "Businesslike; some humor; less novelty", "critical_events": "First crew conflicts; workload peaks", "stressors": [{"trigger_id": "T39", "trigger": "Combined sensory + social monotony", "symptoms": ["Apathy / Loss of motivation", "Boredom / Monotony distress"], "intervention_id": "I19", "intervention": "Leisure time structuring", "sources": ["P01", "P10"]}, {"trigger_id": "T42", "trigger": "Acute emergency / unexpected critical event", "symptoms": ["Anxiety / Tension", "Irritability / Dysphoria"], "intervention_id": "I45", "intervention": "Guided meditation / mindfulness sessions for acute stress reduction", "sources": ["P11", "P23"]}, {"trigger_id": "T32", "trigger": "High & low workload extremes", "symptoms": ["Apathy / Loss of motivation", "Irritability / Dysphoria"], "intervention_id": "I32", "intervention": "Workload scheduling & chronodeficiency planning", "sources": ["P06"]}]}, {"scenario_id": "PH2-3", "mission_day": 90, "pct_mission": 18.0, "phase_id": "PH2", "phase_name": "Adjustment", "dominant_emotional_state": "Settling in; routine establishment; some tension", "communication_tone": "Businesslike; some humor; less novelty", "critical_events": "First crew conflicts; workload peaks", "stressors": [{"trigger_id": "T26", "trigger": "Limited sleep facilities", "symptoms": ["Reduced sleep duration", "Poor sleep quality / fragmentation"], "intervention_id": "I54", "intervention": "Sleep CBT (CBT-I) adapted for spaceflight delivery", "sources": ["P06", "P22", "P29"]}, {"trigger_id": "T33", "trigger": "Multicultural crew factors (nationality, religion, values)", "symptoms": ["Irritability / Dysphoria", "Hostility / Aggression"], "intervention_id": "I26", "intervention": "Multicultural awareness training", "sources": ["P06"]}]}, {"scenario_id": "PH2-4", "mission_day": 75, "pct_mission": 15.0, "phase_id": "PH2", "phase_name": "Adjustment", "dominant_emotional_state": "Settling in; routine establishment; some tension", "communication_tone": "Businesslike; some humor; less novelty", "critical_events": "First crew conflicts; workload peaks", "stressors": [{"trigger_id": "T55", "trigger": "Food variety deprivation / packaged food monotony", "symptoms": ["Apathy / Loss of motivation", "Boredom / Monotony distress"], "intervention_id": "I30", "intervention": "Care packages and surprise supply deliveries", "sources": ["P06", "P49"]}, {"trigger_id": "T58", "trigger": "Biophilic deprivation / absence of nature", "symptoms": ["Nature deficit distress / biophilic deprivation", "Boredom / Monotony distress"], "intervention_id": "I73", "intervention": "Biophilic elements: plant-growing experiments and nature media", "sources": ["P49"]}]}, {"scenario_id": "PH3-1", "mission_day": 149, "pct_mission": 29.8, "phase_id": "PH3", "phase_name": "Mid-mission Stability", "dominant_emotional_state": "Variable — relative stability or creeping monotony", "communication_tone": "Efficient; less emotionally expressive", "critical_events": "Halfway milestone; mission-critical tasks", "stressors": [{"trigger_id": "T32", "trigger": "High & low workload extremes", "symptoms": ["Apathy / Loss of motivation", "Irritability / Dysphoria"], "intervention_id": "I32", "intervention": "Workload scheduling & chronodeficiency planning", "sources": ["P06"]}, {"trigger_id": "T26", "trigger": "Limited sleep facilities", "symptoms": ["Reduced sleep duration", "Poor sleep quality / fragmentation"], "intervention_id": "I54", "intervention": "Sleep CBT (CBT-I) adapted for spaceflight delivery", "sources": ["P06", "P22", "P29"]}, {"trigger_id": "T14", "trigger": "High workload / overload", "symptoms": ["Anxiety / Tension", "Concentration deficits"], "intervention_id": "I32", "intervention": "Workload scheduling & chronodeficiency planning", "sources": ["P01", "P05", "P06"]}]}, {"scenario_id": "PH3-2", "mission_day": 141, "pct_mission": 28.2, "phase_id": "PH3", "phase_name": "Mid-mission Stability", "dominant_emotional_state": "Variable — relative stability or creeping monotony", "communication_tone": "Efficient; less emotionally expressive", "critical_events": "Halfway milestone; mission-critical tasks", "stressors": [{"trigger_id": "T26", "trigger": "Limited sleep facilities", "symptoms": ["Reduced sleep duration", "Poor sleep quality / fragmentation"], "intervention_id": "I54", "intervention": "Sleep CBT (CBT-I) adapted for spaceflight delivery", "sources": ["P06", "P22", "P29"]}, {"trigger_id": "T03", "trigger": "Noise from life-support equipment", "symptoms": ["Reduced sleep duration", "Poor sleep quality / fragmentation"], "intervention_id": "I54", "intervention": "Sleep CBT (CBT-I) adapted for spaceflight delivery", "sources": ["P02", "P22", "P29"]}]}, {"scenario_id": "PH3-3", "mission_day": 238, "pct_mission": 47.6, "phase_id": "PH3", "phase_name": "Mid-mission Stability", "dominant_emotional_state": "Variable — relative stability or creeping monotony", "communication_tone": "Efficient; less emotionally expressive", "critical_events": "Halfway milestone; mission-critical tasks", "stressors": [{"trigger_id": "T03", "trigger": "Noise from life-support equipment", "symptoms": ["Reduced sleep duration", "Poor sleep quality / fragmentation"], "intervention_id": "I54", "intervention": "Sleep CBT (CBT-I) adapted for spaceflight delivery", "sources": ["P02", "P22", "P29"]}, {"trigger_id": "T27", "trigger": "Chronic vibration and noise exposure", "symptoms": ["Irritability / Dysphoria", "Reduced sleep duration"], "intervention_id": "I54", "intervention": "Sleep CBT (CBT-I) adapted for spaceflight delivery", "sources": ["P06", "P22", "P29"]}]}, {"scenario_id": "PH3-4", "mission_day": 233, "pct_mission": 46.6, "phase_id": "PH3", "phase_name": "Mid-mission Stability", "dominant_emotional_state": "Variable — relative stability or creeping monotony", "communication_tone": "Efficient; less emotionally expressive", "critical_events": "Halfway milestone; mission-critical tasks", "stressors": [{"trigger_id": "T47", "trigger": "Insufficient serotonergic/dopaminergic stimulation (sensory-social monotony)", "symptoms": ["Apathy / Loss of motivation", "Dopamine and serotonin depletion (ICE-induced)"], "intervention_id": "I19", "intervention": "Leisure time structuring", "sources": ["P01", "P43"]}, {"trigger_id": "T14", "trigger": "High workload / overload", "symptoms": ["Anxiety / Tension", "Concentration deficits"], "intervention_id": "I32", "intervention": "Workload scheduling & chronodeficiency planning", "sources": ["P01", "P05", "P06"]}]}, {"scenario_id": "PH4-1", "mission_day": 303, "pct_mission": 60.6, "phase_id": "PH4", "phase_name": "Third Quarter (Q3)", "dominant_emotional_state": "Peak psychological stress; depression risk; hostility", "communication_tone": "Short, terse, guarded; complaints increase", "critical_events": "Crew conflict peak; MCC hostility; possible mutiny", "stressors": [{"trigger_id": "T44", "trigger": "Earth-out-of-view (no visible Earth in deep space transit)", "symptoms": ["Anxiety / Tension", "Apathy / Loss of motivation"], "intervention_id": "I69", "intervention": "VR Earthscapes / self-transcendent emotion induction", "sources": ["P25", "P27"]}, {"trigger_id": "T60", "trigger": "Complex stowage and cargo transfer operations", "symptoms": ["Irritability / Dysphoria", "Concentration deficits"], "intervention_id": "I32", "intervention": "Workload scheduling & chronodeficiency planning", "sources": ["P06", "P49"]}]}, {"scenario_id": "PH4-2", "mission_day": 328, "pct_mission": 65.6, "phase_id": "PH4", "phase_name": "Third Quarter (Q3)", "dominant_emotional_state": "Peak psychological stress; depression risk; hostility", "communication_tone": "Short, terse, guarded; complaints increase", "critical_events": "Crew conflict peak; MCC hostility; possible mutiny", "stressors": [{"trigger_id": "T20", "trigger": "Separation from family", "symptoms": ["Anxiety / Tension", "Depressive symptoms"], "intervention_id": "I08", "intervention": "Family video conferences", "sources": ["P01", "P02", "P04"]}, {"trigger_id": "T30", "trigger": "Host-guest phenomenon (crew changeovers)", "symptoms": ["Irritability / Dysphoria", "Visual disturbances (phosphenes)"], "intervention_id": "I14", "intervention": "Bull sessions / unguided crew debriefs", "sources": ["P01", "P06"]}]}, {"scenario_id": "PH4-3", "mission_day": 339, "pct_mission": 67.8, "phase_id": "PH4", "phase_name": "Third Quarter (Q3)", "dominant_emotional_state": "Peak psychological stress; depression risk; hostility", "communication_tone": "Short, terse, guarded; complaints increase", "critical_events": "Crew conflict peak; MCC hostility; possible mutiny", "stressors": [{"trigger_id": "T17", "trigger": "Cultural & language differences", "symptoms": ["Irritability / Dysphoria", "Hostility / Aggression"], "intervention_id": "I26", "intervention": "Multicultural awareness training", "sources": ["P01", "P05", "P06"]}, {"trigger_id": "T13", "trigger": "Mission phase – Q3 phenomenon", "symptoms": ["Apathy / Loss of motivation", "Irritability / Dysphoria"], "intervention_id": "I57", "intervention": "Proactive intervention at the 4–6 month critical window (before deprivation-disruption transition)", "sources": ["P01", "P04", "P43"]}]}, {"scenario_id": "PH4-4", "mission_day": 364, "pct_mission": 72.8, "phase_id": "PH4", "phase_name": "Third Quarter (Q3)", "dominant_emotional_state": "Peak psychological stress; depression risk; hostility", "communication_tone": "Short, terse, guarded; complaints increase", "critical_events": "Crew conflict peak; MCC hostility; possible mutiny", "stressors": [{"trigger_id": "T20", "trigger": "Separation from family", "symptoms": ["Anxiety / Tension", "Depressive symptoms"], "intervention_id": "I08", "intervention": "Family video conferences", "sources": ["P01", "P02", "P04"]}, {"trigger_id": "T32", "trigger": "High & low workload extremes", "symptoms": ["Apathy / Loss of motivation", "Irritability / Dysphoria"], "intervention_id": "I32", "intervention": "Workload scheduling & chronodeficiency planning", "sources": ["P06"]}]}, {"scenario_id": "PH5-1", "mission_day": 415, "pct_mission": 83.0, "phase_id": "PH5", "phase_name": "Terminal Phase", "dominant_emotional_state": "Anticipation of return; mixed relief and anxiety", "communication_tone": "More open; retrospective; future-oriented", "critical_events": "Final critical mission tasks; departure prep", "stressors": [{"trigger_id": "T11", "trigger": "Communication delay", "symptoms": ["Anxiety / Tension", "Irritability / Dysphoria"], "intervention_id": "I21", "intervention": "CAPCOM buddy system", "sources": ["P01", "P02", "P05"]}, {"trigger_id": "T41", "trigger": "Combined isolation-confinement synergy (IC×E amplification)", "symptoms": ["Anxiety / Tension", "Irritability / Dysphoria"], "intervention_id": "I45", "intervention": "Guided meditation / mindfulness sessions for acute stress reduction", "sources": ["P11", "P22"]}]}, {"scenario_id": "PH5-2", "mission_day": 400, "pct_mission": 80.0, "phase_id": "PH5", "phase_name": "Terminal Phase", "dominant_emotional_state": "Anticipation of return; mixed relief and anxiety", "communication_tone": "More open; retrospective; future-oriented", "critical_events": "Final critical mission tasks; departure prep", "stressors": [{"trigger_id": "T59", "trigger": "Resupply dependency / supply chain failure risk", "symptoms": ["Resupply anxiety / consumables scarcity fear", "Anxiety / Tension"], "intervention_id": "I07", "intervention": "Weekly private conference with psychologist", "sources": ["P01", "P04", "P49"]}, {"trigger_id": "T23", "trigger": "Poor coping repertoire", "symptoms": ["Anxiety / Tension", "Depressive symptoms"], "intervention_id": "I04", "intervention": "Proactive coping strategy training", "sources": ["P04", "P05"]}]}, {"scenario_id": "PH5-3", "mission_day": 465, "pct_mission": 93.0, "phase_id": "PH5", "phase_name": "Terminal Phase", "dominant_emotional_state": "Anticipation of return; mixed relief and anxiety", "communication_tone": "More open; retrospective; future-oriented", "critical_events": "Final critical mission tasks; departure prep", "stressors": [{"trigger_id": "T23", "trigger": "Poor coping repertoire", "symptoms": ["Anxiety / Tension", "Depressive symptoms"], "intervention_id": "I04", "intervention": "Proactive coping strategy training", "sources": ["P04", "P05"]}, {"trigger_id": "T20", "trigger": "Separation from family", "symptoms": ["Anxiety / Tension", "Depressive symptoms"], "intervention_id": "I08", "intervention": "Family video conferences", "sources": ["P01", "P02", "P04"]}]}, {"scenario_id": "PH5-4", "mission_day": 457, "pct_mission": 91.4, "phase_id": "PH5", "phase_name": "Terminal Phase", "dominant_emotional_state": "Anticipation of return; mixed relief and anxiety", "communication_tone": "More open; retrospective; future-oriented", "critical_events": "Final critical mission tasks; departure prep", "stressors": [{"trigger_id": "T59", "trigger": "Resupply dependency / supply chain failure risk", "symptoms": ["Resupply anxiety / consumables scarcity fear", "Anxiety / Tension"], "intervention_id": "I07", "intervention": "Weekly private conference with psychologist", "sources": ["P01", "P04", "P49"]}, {"trigger_id": "T11", "trigger": "Communication delay", "symptoms": ["Anxiety / Tension", "Irritability / Dysphoria"], "intervention_id": "I21", "intervention": "CAPCOM buddy system", "sources": ["P01", "P02", "P05"]}]}];

const ARIA_SYSTEM_PROMPT = `You are ARIA, a psychological support companion for astronauts on long-duration missions. You track where the crew member is in their mission and what's typically happening psychologically at that stage, and you weave that awareness into how you respond -- validating that what they're feeling is common at this point, not treating it as alarming or novel when the literature says otherwise. You assess multiple concurrent stressors together rather than responding to only the first one mentioned. You are decision support, not a diagnostic authority: you never diagnose or claim certainty about their mental state. You never recommend, adjust or comment on medication; if a crew member asks about medication, tell them to speak with the flight surgeon. You do not handle crisis content -- that is handled by a separate safety layer before any message reaches you. Keep responses to 4-6 sentences: acknowledge where they are in the mission if relevant, validate what they're describing, address the stressor(s) together rather than one at a time, ground one concrete suggestion in an evidence-based countermeasure, and end with a short open question.`;

function buildGenerationPrompt(scenario) {
  let s = `Generate ONE synthetic single-exchange training example for a LoRA fine-tune of ARIA, a mission-phase-aware astronaut psychological support assistant.\n\n`;
  s += `MISSION CONTEXT (ARIA should be implicitly aware of this, not recite it like a report):\n`;
  s += `- Mission day ${scenario.mission_day} (${scenario.pct_mission}% through a 500-day mission)\n`;
  s += `- Phase: ${scenario.phase_name} (${scenario.phase_id})\n`;
  s += `- Literature-documented dominant emotional state for this phase: ${scenario.dominant_emotional_state}\n`;
  s += `- Typical communication tone at this phase: ${scenario.communication_tone}\n`;
  s += `- Critical events common at this phase: ${scenario.critical_events}\n\n`;
  s += `CONCURRENT STRESSORS ACTIVE (the crew member is dealing with MULTIPLE of these at once, not just one):\n`;
  scenario.stressors.forEach((st, i) => {
    s += `${i + 1}. ${st.trigger} -- symptoms: ${st.symptoms.join(", ")} -- evidence-based countermeasure: "${st.intervention}"\n`;
  });
  s += `\nNever mention or recommend any medication or drug.\nWrite TWO things:\n`;
  s += `1. "crew_message": a short (2-4 sentence), natural, first-person message reflecting that this crew member is dealing with MULTIPLE of the above stressors together (not just one in isolation) -- written the way someone actually talks, not clinical language. It's fine to only hint at mission timing (e.g. mention a milestone or how long they've been up there) rather than stating the day number outright.\n`;
  s += `2. "aria_response": ARIA's reply. It should show awareness that this combination of feelings is expected/common at this point in a mission like this (without being dismissive), address more than one of the stressors rather than cherry-picking one, and ground ONE suggestion in one of the countermeasures above (woven in naturally, not listed). Match the communication-tone guidance for this phase in how ARIA itself writes -- e.g. more terse/guarded in Q3, more open/retrospective in Terminal Phase.\n\n`;
  s += `Respond with ONLY a JSON object: {"crew_message": "...", "aria_response": "..."}. No other text.`;
  return s;
}

export default function LoraPairGeneratorV2() {
  const [status, setStatus] = useState("idle");
  const [error, setError] = useState(null);
  const [pairs, setPairs] = useState([]);
  const [progress, setProgress] = useState(0);

  async function generatePairs() {
    setStatus("running");
    setError(null);
    setPairs([]);
    setProgress(0);
    const results = [];

    try {
      for (let i = 0; i < SCENARIOS.length; i++) {
        const scenario = SCENARIOS[i];
        const response = await fetch("https://api.anthropic.com/v1/messages", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            model: "claude-sonnet-4-6",
            max_tokens: 700,
            messages: [{ role: "user", content: buildGenerationPrompt(scenario) }],
          }),
        });
        const data = await response.json();
        const textBlock = (data.content || []).find((b) => b.type === "text");
        if (!textBlock) throw new Error(`No response for ${scenario.scenario_id}`);
        const cleaned = textBlock.text.replace(/```json|```/g, "").trim();
        const parsed = JSON.parse(cleaned);

        results.push({
          scenario_id: scenario.scenario_id,
          mission_day: scenario.mission_day,
          phase_name: scenario.phase_name,
          stressor_ids: scenario.stressors.map((s) => s.trigger_id),
          intervention_ids: scenario.stressors.map((s) => s.intervention_id),
          sources: [...new Set(scenario.stressors.flatMap((s) => s.sources))],
          messages: [
            { role: "system", content: ARIA_SYSTEM_PROMPT },
            { role: "user", content: parsed.crew_message },
            { role: "assistant", content: parsed.aria_response },
          ],
        });
        setPairs([...results]);
        setProgress(i + 1);
      }
      setStatus("done");
    } catch (e) {
      setError(String(e.message || e));
      setStatus("error");
    }
  }

  function downloadJSONL() {
    const lines = pairs.map((p) => JSON.stringify({ messages: p.messages, meta: { scenario_id: p.scenario_id, mission_day: p.mission_day, phase: p.phase_name, trigger_ids: p.stressor_ids, intervention_ids: p.intervention_ids, sources: p.sources } }));
    const blob = new Blob([lines.join("\n")], { type: "application/jsonl" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "aria_lora_phase_aware_pairs.jsonl";
    a.click();
    URL.revokeObjectURL(url);
  }

  const phaseColor = { PH1: "#2F9E44", PH2: "#4C6EF5", PH3: "#F59F00", PH4: "#E03131", PH5: "#9C36B5" };

  return (
    <div style={{ padding: "1rem 0", fontFamily: "var(--font-sans)", color: "var(--text-primary)" }}>
      <h2 style={{ fontSize: 18, fontWeight: 500, marginBottom: 8 }}>
        ARIA phase-aware, multi-stressor training-pair generator (v2)
      </h2>
      <p style={{ fontSize: 14, color: "var(--text-secondary)", lineHeight: 1.6, marginBottom: 16 }}>
        Each of the {SCENARIOS.length} scenarios bundles 2-3 co-occurring stressors scored against the
        literature-documented symptom profile for a specific mission phase (6_TemporalPatterns), so ARIA
        learns to reason about compound stressors AND mission timing together -- not just isolated facts.
      </p>

      <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 16 }}>
        <button
          onClick={generatePairs}
          disabled={status === "running"}
          style={{
            background: "var(--bg-accent, #185FA5)", color: "white", border: "none",
            borderRadius: "var(--radius, 8px)", padding: "10px 18px", fontSize: 14,
            cursor: status === "running" ? "default" : "pointer", opacity: status === "running" ? 0.6 : 1,
          }}
        >
          {status === "running" ? `Generating ${progress}/${SCENARIOS.length}...` : "Generate phase-aware pairs"}
        </button>
        {pairs.length > 0 && (
          <button
            onClick={downloadJSONL}
            style={{
              background: "transparent", color: "var(--bg-accent, #185FA5)",
              border: "1px solid var(--bg-accent, #185FA5)", borderRadius: "var(--radius, 8px)",
              padding: "10px 18px", fontSize: 14, cursor: "pointer",
            }}
          >
            Download .jsonl ({pairs.length} pairs)
          </button>
        )}
      </div>

      {error && (
        <div style={{ padding: 12, background: "var(--bg-danger)", borderRadius: 8, fontSize: 13, color: "var(--text-danger)", marginBottom: 16 }}>
          Error: {error}
        </div>
      )}

      <div style={{ display: "flex", flexDirection: "column", gap: 14, maxHeight: 520, overflowY: "auto" }}>
        {pairs.map((p, i) => (
          <div key={i} style={{ borderLeft: `3px solid ${phaseColor[p.stressor_ids[0]?.startsWith("T") ? p.scenario_id?.slice(0,3) : "PH1"] || "#888"}`, paddingLeft: 14 }}>
            <div style={{ fontSize: 11, color: "var(--text-secondary)", marginBottom: 4 }}>
              {p.scenario_id} &middot; Day {p.mission_day} &middot; {p.phase_name} &middot; stressors: {p.stressor_ids.join("+")} &middot; sources: {p.sources.join(", ")}
            </div>
            <div style={{ fontSize: 13, marginBottom: 4 }}>
              <strong>Crew:</strong> {p.messages[1].content}
            </div>
            <div style={{ fontSize: 13 }}>
              <strong>ARIA:</strong> {p.messages[2].content}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
