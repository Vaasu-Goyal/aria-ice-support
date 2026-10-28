import React, { useState } from "react";

const SCENARIOS = __SCENARIOS_JSON__;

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
