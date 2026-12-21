import os
from datetime import datetime

import streamlit as st
from groq import Groq

# -----------------------------
# Page configuration
# -----------------------------
st.set_page_config(
    page_title="AI Disaster Management Assistant",
    page_icon="🚨",
    layout="wide",
)

st.title("🚨 AI Disaster Management Assistant")
st.caption(
    "An educational decision-support tool for preparedness, response planning, "
    "and recovery guidance. It is not an emergency dispatch service."
)

# -----------------------------
# Groq configuration
# -----------------------------
DEFAULT_MODEL = "openai/gpt-oss-120b"

def get_groq_client():
    """Read the API key from Streamlit secrets first, then environment variables."""
    api_key = None

    try:
        api_key = st.secrets.get("GROQ_API_KEY")
    except Exception:
        pass

    api_key = api_key or os.getenv("GROQ_API_KEY")
    if not api_key:
        return None

    return Groq(api_key=api_key)


SYSTEM_PROMPT = """
You are an AI disaster management information assistant.
Give clear, calm, practical, location-aware general guidance for disaster
preparedness, response, and recovery.

Safety rules:
- For an immediate threat to life, tell the user to contact local emergency
  services immediately and follow official instructions.
- Never claim to have contacted emergency services, dispatched responders,
  checked live weather, detected a disaster, or verified a shelter.
- Do not invent phone numbers, evacuation routes, shelter locations, road
  conditions, weather alerts, or official announcements.
- Ask the user to rely on their national/local disaster management authority,
  emergency responders, and verified official channels for live instructions.
- Give concise numbered steps and distinguish preparation from immediate action.
- If the user describes an injury, recommend urgent professional medical help.
- Do not encourage entering floodwater, approaching damaged power lines,
  re-entering unsafe buildings, or using elevators during a fire or earthquake.
- State when information is general and may not fit local conditions.
"""


def ask_groq(client, model, question, location, disaster_type, stage):
    context = f"""
User's location or area: {location or 'Not provided'}
Disaster type: {disaster_type}
Situation stage: {stage}
User's question: {question}
Current date: {datetime.now().strftime('%Y-%m-%d')}
"""
    completion = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": context},
        ],
        temperature=0.3,
        max_tokens=1200,
    )
    return completion.choices[0].message.content


# -----------------------------
# Sidebar settings
# -----------------------------
with st.sidebar:
    st.header("⚙️ App settings")
    model_name = st.text_input(
        "Groq model ID",
        value=DEFAULT_MODEL,
        help="Use a model ID currently available in your Groq Console.",
    )
    st.info(
        "Add your Groq API key as GROQ_API_KEY in Streamlit Secrets. "
        "Do not paste it into this file or publish it on GitHub."
    )
    st.markdown("---")
    st.subheader("Important")
    st.write(
        "This app provides AI-generated general information. It does not "
        "replace emergency services, official alerts, or professional advice."
    )

# -----------------------------
# Main interface
# -----------------------------
tab_assistant, tab_checklist, tab_about = st.tabs(
    ["💬 AI Assistant", "🎒 Preparedness Checklist", "ℹ️ About"]
)

with tab_assistant:
    st.subheader("Ask for disaster guidance")

    col1, col2 = st.columns(2)
    with col1:
        location = st.text_input(
            "Your city / area (optional)",
            placeholder="e.g., Rawalpindi, Pakistan",
        )
        disaster_type = st.selectbox(
            "Disaster type",
            [
                "General / not sure",
                "Flood",
                "Earthquake",
                "Fire",
                "Heatwave",
                "Severe storm",
                "Landslide",
                "Building collapse",
                "Other emergency",
            ],
        )
    with col2:
        stage = st.selectbox(
            "What stage are you dealing with?",
            [
                "Preparedness — before a disaster",
                "Response — happening now",
                "Recovery — after the event",
            ],
        )
        st.write("")
        st.write("")

    question = st.text_area(
        "Describe your situation or ask a question",
        placeholder=(
            "Example: How can my family prepare an emergency bag for "
            "possible flooding?"
        ),
        height=130,
    )

    if st.button("Generate guidance", type="primary", use_container_width=True):
        if not question.strip():
            st.warning("Please enter a question or describe your situation.")
        else:
            client = get_groq_client()
            if client is None:
                st.error(
                    "Groq API key not found. Add GROQ_API_KEY to "
                    "Streamlit Secrets or your environment variables."
                )
            else:
                try:
                    with st.spinner("Preparing guidance..."):
                        answer = ask_groq(
                            client,
                            model_name.strip(),
                            question.strip(),
                            location.strip(),
                            disaster_type,
                            stage,
                        )
                    st.markdown("### AI-generated guidance")
                    st.markdown(answer)
                    st.caption(
                        "Verify time-sensitive instructions with official "
                        "local authorities. If there is immediate danger, "
                        "contact emergency services now."
                    )
                except Exception as error:
                    st.error(
                        "The request could not be completed. Check your "
                        "internet connection, API key, and model ID."
                    )
                    st.code(str(error))

with tab_checklist:
    st.subheader("Basic family preparedness checklist")
    st.write("Tick items as you prepare. Adapt this list to your household.")
    checklist_items = [
        "Store drinking water and ready-to-eat food.",
        "Keep essential medicines and a basic first-aid kit.",
        "Keep copies of important documents in a waterproof pouch.",
        "Keep a torch, spare batteries, and a power bank.",
        "Prepare a battery-powered or hand-crank radio if available.",
        "Write down important family and emergency contacts.",
        "Agree on a family meeting point and out-of-area contact.",
        "Plan for children, older adults, people with disabilities, and pets.",
        "Know how to turn off electricity, gas, and water if safe to do so.",
        "Monitor verified official alerts and evacuation instructions.",
    ]
    for item in checklist_items:
        st.checkbox(item, key=f"check_{item}")

    st.info(
        "Do not delay evacuation or emergency action to complete this checklist."
    )

with tab_about:
    st.subheader("What this application can do")
    st.markdown(
        """
        - Explain general disaster preparedness measures.
        - Help users organize a basic household readiness checklist.
        - Generate general response and recovery information.
        - Tailor explanations using the location and disaster type entered.

        **Limitations:** This starter version does not use live weather feeds,
        GIS data, official alert systems, shelter databases, or emergency
        dispatch integrations. AI responses can be incomplete or incorrect.
        """
    )

st.markdown("---")
st.caption("AI Disaster Management Assistant | Prototype")
