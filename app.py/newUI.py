import streamlit as st
import json, requests

st.set_page_config(page_title="🤖 Chatbot Admin Panel", page_icon="🛠️", layout="centered")

st.markdown("""
    <style>
    .stApp {
        background-color: #f5f6fa !important;
    }
    html, body, [class*="css"] {
        color: #22223B !important;
        font-family: 'Segoe UI', sans-serif;
    }
    /* Inputs and select boxes */
    input, textarea, select {
        color: #22223B !important;
    }
    .stTextInput > div > div > input,
    .stTextArea textarea,
    .stSelectbox > div > div {
        background-color: #fff !important;
        color: #22223B !important;
        border-radius: 7px;
        border: 1px solid #B5C0D0 !important;
        box-shadow: none !important;
    }
    .stTextInput > div > div > input:focus,
    .stTextArea textarea:focus,
    .stSelectbox > div > div:focus {
        outline: 2px solid #355c7d !important;
        color: #22223B !important;
    }

    /* Fix label visibility */
    label, .stRadio > label, .stSelectbox label, .stTextInput label, .stTextArea label {
        color: #22223B !important;
        font-weight: 500 !important;
    }

    /* Placeholder text */
    ::placeholder {
        color: #999 !important;
        opacity: 1 !important;
    }

    /* Expander headers and captions */
    .st-expanderHeader, .stCaption {
        color: #355c7d !important;
        font-weight: 600 !important;
    }

    /* Section headers */
    .big-title {
        font-size: 2.3em;
        font-weight: 700;
        color: #2d3142 !important;
    }
    .section-header {
        color: #355c7d !important;
        font-size: 1.19em;
        font-weight: 600;
        margin-bottom: 0.6em;
    }
    </style>
       <style>
    .stApp {
        background-color: #16181c !important;
        color: #f5f6fa !important;
    }
    /* ...your other custom styles... */

    /* --- Add this section for radio/checkbox/select label text --- */
    label, .css-16idsys p, .css-1bztvtp, .css-10trblm, .stRadio label {
        color: #f8f8fa !important;
        font-weight: 500 !important;
    }
    .stRadio > div > label, .stRadio label {
        color: #f8f8fa !important;
        font-weight: 500 !important;
    }
    </style>
""", unsafe_allow_html=True)



st.markdown('<div class="big-title">🚀 Mobility Chatbot — Intent & API Designer</div>', unsafe_allow_html=True)
st.caption("Easily add new chatbot use cases and API integrations with no code.")

st.markdown("---")

# ---------- STEP 1: INTENT & RASA EXAMPLES WITH AI ENRICHMENT ----------

with st.expander("🧠 1. Define your chatbot intent & examples", expanded=True):
    intent_name = st.text_input("🆔 Intent name", placeholder="e.g. get_active_agents")
    st.caption("Name used in both Rasa and backend config.")

    st.write("✍️ **Add at least 1 user example phrase (more is better):**")
    col1, col2, col3 = st.columns(3)
    ex1 = col1.text_input("Example 1", key="ex1", placeholder="e.g. Show me all active agents")
    ex2 = col2.text_input("Example 2", key="ex2")
    ex3 = col3.text_input("Example 3", key="ex3")
    # Collect original examples (non-empty)
    manual_examples = [ex for ex in [ex1, ex2, ex3] if ex]

    # State to hold AI-generated examples
    if 'ai_examples' not in st.session_state:
        st.session_state['ai_examples'] = []

    st.markdown("")
    # --- AI Enrich Button ---
    if st.button("✨ Enrich Examples with AI"):
        if not intent_name or len(manual_examples) < 1:
            st.warning("Enter the intent name and at least one example.")
        else:
            try:
                response = requests.post(
                    "http://localhost:8000/enrich_examples",
                    json={"intent_name": intent_name, "examples": manual_examples},
                    timeout=30
                )
                if response.ok:
                    ai_examples = response.json().get("enriched_examples", [])
                    st.session_state['ai_examples'] = ai_examples
                    if ai_examples:
                        st.success(f"Generated {len(ai_examples)} new AI examples! Edit as needed below.")
                    else:
                        st.info("No new examples generated.")
                else:
                    st.error("Error from backend: " + response.text)
            except Exception as e:
                st.error(f"Failed to contact backend: {e}")

    # --- Combine and Edit All Examples (Manual + AI) ---
    st.markdown("#### ✏️ All examples for this intent (editable):")
    all_examples = manual_examples.copy()
    # Display AI examples in extra fields
    ai_examples = st.session_state.get('ai_examples', [])
    for i, ex in enumerate(ai_examples):
        # Create editable fields for each AI-generated example
        updated = st.text_input(f"AI Example {i+1}", value=ex, key=f"ai_ex_{i}")
        all_examples.append(updated)

    # Optional: Let user add even more examples
    new_ex = st.text_input("Add another example (optional)", key="add_ex")
    if new_ex:
        all_examples.append(new_ex)

    # Remove empty strings and duplicates, just in case
    all_examples = [ex for i, ex in enumerate(all_examples) if ex and ex.strip() and ex not in all_examples[:i]]

    # Show a preview (or store `all_examples` for later steps)
    st.info(f"**Total examples for this intent:** {len(all_examples)}")
st.markdown("---")

# Step 2: Fetcher Selection & API Details
with st.expander("🔌 2. API logic & endpoint mapping", expanded=True):
    fetcher_options = {
        "fetch_data": "🗂️ Fetch list or item (default, flexible)",
        "fetch_by_field": "🔎 Fetch field values from API list",
        "fetch_by_field_and_value": "🎯 Filter list where field = value",
        "count_by_field": "📊 Count/group by field",
        "existence_by_field_and_value": "✅ Check if a field/value exists",
        "delete_resource_by_urn": "❌ Delete by unique ID",
        "update_resource_status": "🔄 Change status/action",
        "add_resource": "➕ Add a new resource (POST)"
    }
    fetcher = st.selectbox(
        "🧩 Fetcher type (choose logic)",
        options=list(fetcher_options.keys()),
        format_func=lambda k: fetcher_options[k]
    )
    st.caption("This determines how the API response is handled. Choose the closest logic to your use case.")

    endpoint = st.text_input("🌐 API Endpoint", placeholder="e.g. agents/filtered-agents?pageNumber={pageNumber}&pageSize={pageSize}")
    method = st.radio("HTTP Method", ["GET", "POST", "PUT", "DELETE"], horizontal=True)
    bearer_token = st.text_input("🔑 Bearer Token (optional)", type="password", placeholder="Paste token if needed...")

    param_count = st.slider("📝 Number of parameters", min_value=0, max_value=10, value=0)
    parameters = []
    if param_count > 0:
        st.markdown("<b>Define your parameters:</b>", unsafe_allow_html=True)
        for i in range(param_count):
            c1, c2 = st.columns([2,1])
            param_name = c1.text_input(f"Param {i+1} name", key=f"param_name_{i}", placeholder="e.g. pageNumber")
            param_type = c2.selectbox(f"Type", ["int", "str", "bool"], key=f"param_type_{i}")
            if param_name:
                parameters.append({"name": param_name, "type": param_type})

# Step 3: Payload (if POST/PUT)
payload = None
if method in ["POST", "PUT"]:
    with st.expander("📦 3. API Payload (optional)", expanded=True):
        st.caption("Use {param} for placeholders. Example: { \"enabled\": true }")
        payload_str = st.text_area("Payload JSON", placeholder='e.g. {"enabled": true, "query": "{query}"}', height=140)
        if payload_str:
            try:
                payload = json.loads(payload_str)
                st.success("Payload valid JSON ✅")
            except Exception as e:
                st.warning(f"⚠️ Invalid JSON: {e}")

# Review Card
with st.container():
    st.markdown("---")
    st.markdown("<div class='section-header'>📝 Preview & Save</div>", unsafe_allow_html=True)
    config_entry = {
        intent_name: {
            "examples": all_examples,
            "fetcher": fetcher,
            "method": method,
            "endpoint": endpoint,
            "parameters": parameters,
            "bearer_token": bearer_token if bearer_token else None
        }
    }
    if payload:
        config_entry[intent_name]["payload"] = payload
    st.code(json.dumps(config_entry, indent=2), language="json")

    col_save, col_nlu = st.columns([1,1])
    with col_save:
        if st.button("💾 Save intent", use_container_width=True):
            st.success("Intent saved! (This would append to your config file.)")

    with col_nlu:
        if st.button("🧑‍💻 Export Rasa NLU", use_container_width=True):
            nlu = {
                "rasa_nlu_data": {
                    "common_examples": [
                        {"text": ex, "intent": intent_name, "entities": []}
                        for ex in all_examples
                    ]
                }
            }
            st.download_button(
                label="⬇️ Download Rasa NLU JSON",
                data=json.dumps(nlu, indent=2),
                file_name=f"{intent_name}_nlu.json"
            )

st.info("💡 Tip: Save, then export NLU examples to keep your chatbot and backend in sync!")

