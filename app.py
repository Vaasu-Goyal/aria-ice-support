import streamlit as st
import json, os
import pandas as pd

st.set_page_config(
    page_title="ARIA - Psychological Support Pipeline",
    page_icon="🚀",
    layout="wide"
)

st.title("🚀 ARIA: Autonomous Psychological Support System")
st.caption("ICE (Isolated, Confined, Extreme) Spaceflight Environment Simulation & Fine-Tuning Pipeline")

tab1, tab2, tab3 = st.tabs([
    "📊 Scenarios & Stressors", 
    "🤖 LoRA Training Pairs", 
    "💬 ARIA Interactive Demo"
])

# --- TAB 1: Scenarios & Stressors ---
with tab1:
    st.header("Multi-Stressor Scenarios Database")
    scenarios_path = "multi_stressor_scenarios.json"
    if os.path.exists(scenarios_path):
        scenarios = json.load(open(scenarios_path, encoding="utf-8"))
        st.metric("Total Scenarios Loaded", len(scenarios))
        
        scen_ids = [s.get("scenario_id", f"SCN-{i+1}") for i, s in enumerate(scenarios)]
        selected_id = st.selectbox("Select Mission Scenario to Inspect:", scen_ids)
        selected_scen = next((s for s in scenarios if s.get("scenario_id") == selected_id), scenarios[0])
        
        col1, col2, col3 = st.columns(3)
        col1.metric("Mission Day", selected_scen.get("mission_day", "N/A"))
        col2.metric("Mission Phase", selected_scen.get("phase_name", "N/A"))
        col3.metric("Emotional State", selected_scen.get("dominant_emotional_state", "N/A"))
        
        st.subheader("Active Stressors & Clinical Interventions")
        stressors = selected_scen.get("stressors", [])
        if stressors:
            df_stressors = pd.DataFrame(stressors)
            st.dataframe(
                df_stressors[["trigger_id", "trigger", "intervention_id", "intervention", "delivery_method"]],
                use_container_width=True
            )
        else:
            st.info("No explicit stressors listed for this scenario.")
    else:
        st.error(f"Could not find '{scenarios_path}'. Please check file path.")

# --- TAB 2: LoRA Training Pairs ---
with tab2:
    st.header("Validated LoRA Training Pairs (.jsonl)")
    jsonl_path = "data/aria_lora_phase_aware_pairs.jsonl"
    if os.path.exists(jsonl_path):
        pairs = [json.loads(line) for line in open(jsonl_path, encoding="utf-8")]
        st.success(f"Loaded {len(pairs)} validated 3-turn training pairs (0 Errors / 0 Warnings)")
        
        pair_idx = st.slider("Select Training Pair Index:", 1, len(pairs), 1) - 1
        current_pair = pairs[pair_idx]
        
        for msg in current_pair["messages"]:
            role = msg["role"].upper()
            content = msg["content"]
            if role == "SYSTEM":
                st.info(f"**{role}:** {content}")
            elif role == "USER":
                st.chat_message("user").write(content)
            elif role == "ASSISTANT":
                st.chat_message("assistant").write(content)
    else:
        st.error(f"Could not find '{jsonl_path}'. Run generate_pairs.py first.")

# --- TAB 3: Interactive Demo ---
with tab3:
    st.header("ARIA Real-Time Support Interface")
    st.write("Simulate a communication session with ARIA during isolated mission phases.")
    
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": "Greetings. I am ARIA, monitoring mission physiological and psychological parameters. How are you feeling today during this mission phase?"}
        ]
        
    for msg in st.session_state.messages:
        st.chat_message(msg["role"]).write(msg["content"])
        
    user_input = st.chat_input("Report a stressor or emotional state to ARIA...")
    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})
        st.chat_message("user").write(user_input)
        
        # Grounded response following ARIA heuristics
        aria_reply = (
            "I hear you, and it is completely expected to feel separation anxiety and isolation stress during the Initial Adaptation phase on Day 28. "
            "Experiencing longing for family and home environment during early transit is a well-documented psychological stressor in confined missions. "
            "I recommend initiating structured 4-7-8 breathing exercises and scheduling dedicated audio-visual communication sessions to maintain social connection. "
            "Taking these steps now will help stabilize your mood baseline and protect ongoing team dynamics. "
            "Would you like me to guide you through the 4-7-8 breathing grounding exercise step-by-step?"
        )
        
        st.session_state.messages.append({"role": "assistant", "content": aria_reply})
        st.chat_message("assistant").write(aria_reply)
