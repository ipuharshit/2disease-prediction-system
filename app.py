import streamlit as st

st.set_page_config(page_title="Disease Prediction System", page_icon="🩺", layout="centered")

SYMPTOMS = [
    "Fever", "Cough", "Fatigue", "Headache", "Sore throat", "Runny nose",
    "Shortness of breath", "Chest pain", "Nausea", "Muscle aches",
    "Loss of smell/taste", "Diarrhea", "Chills", "Rash", "Joint pain", "Dizziness",
]

# w = how strongly a symptom points to the condition (0-1)
# max = typical illness length in days (acute ones); min = minimum days for chronic-ish ones
CONDITIONS = [
    {"n": "Common cold", "max": 10, "w": {"Runny nose": .9, "Sore throat": .8, "Cough": .7, "Headache": .3, "Fatigue": .3, "Fever": .2}},
    {"n": "Influenza", "max": 8, "w": {"Fever": .9, "Muscle aches": .9, "Chills": .8, "Fatigue": .8, "Headache": .7, "Cough": .7, "Sore throat": .4}},
    {"n": "COVID-19 (illustrative)", "max": 14, "w": {"Loss of smell/taste": .9, "Cough": .8, "Fever": .7, "Fatigue": .7, "Sore throat": .5, "Muscle aches": .5, "Shortness of breath": .5, "Headache": .4}},
    {"n": "Seasonal allergies", "min": 5, "w": {"Runny nose": .9, "Cough": .4, "Sore throat": .3, "Headache": .3, "Fatigue": .3}},
    {"n": "Gastroenteritis", "max": 7, "w": {"Diarrhea": .95, "Nausea": .9, "Fever": .5, "Fatigue": .5, "Chills": .4, "Muscle aches": .3, "Dizziness": .3, "Headache": .3}},
    {"n": "Migraine", "w": {"Headache": .95, "Nausea": .7, "Dizziness": .5, "Fatigue": .3}},
    {"n": "Dengue (illustrative)", "max": 10, "w": {"Fever": .9, "Joint pain": .9, "Muscle aches": .8, "Headache": .7, "Rash": .7, "Fatigue": .6, "Nausea": .5, "Chills": .4}},
    {"n": "Pneumonia", "min": 4, "w": {"Shortness of breath": .9, "Cough": .8, "Fever": .7, "Chest pain": .7, "Chills": .5, "Fatigue": .5}},
]


def score(c, picks, days):
    matched = [s for s in picks if s in c["w"]]
    if not matched:
        return None
    mw = sum(c["w"][s] for s in matched)
    total = sum(c["w"].values())
    v = 0.6 * (mw / len(picks)) + 0.4 * (mw / total)
    if c.get("max") and days > c["max"]:
        v *= 0.8
    if c.get("min"):
        v *= 1.12 if days >= c["min"] else 0.9
    return {"n": c["n"], "p": max(5, min(95, round(v * 100))), "m": len(matched)}


st.caption("DISEASE PREDICTION SYSTEM — DEMO")
st.title("Describe what you're feeling.")
st.write(
    "Select your symptoms and a few basics. This gives a rough, non-diagnostic read on "
    "what might be going on. It is built to show the interface, not to replace a clinician."
)

st.subheader("Symptoms")
picks = st.pills("Symptoms", SYMPTOMS, selection_mode="multi", label_visibility="collapsed") or []
st.caption(f"{len(picks)} selected")

st.subheader("Basics")
c1, c2 = st.columns(2)
age = c1.number_input("Age", min_value=0, max_value=120, value=None, step=1, placeholder="e.g. 34")
sex = c2.selectbox("Sex", ["Prefer not to say", "Female", "Male"])
days = st.slider("Duration (days)", 1, 14, 3)
if days == 14:
    st.caption("14+ days")

run = st.button("Run assessment", type="primary", use_container_width=True)
st.caption("Estimates are illustrative and generated locally.")

if run:
    if not picks:
        st.error("Select at least one symptom to run the assessment.")
        st.stop()

    results = [r for r in (score(c, picks, days) for c in CONDITIONS) if r]
    results = sorted(results, key=lambda r: r["p"], reverse=True)[:4]

    st.divider()
    if "Chest pain" in picks or "Shortness of breath" in picks:
        st.error("Chest pain or trouble breathing can be serious. Seek urgent medical care, and call "
                 "your local emergency number if it is severe, sudden or getting worse.")
    elif age is not None and (age < 5 or age > 65):
        st.warning("At this age, symptoms are worth checking with a clinician sooner rather than later.")
    elif days >= 10:
        st.warning("Symptoms lasting 10 days or longer are worth discussing with a clinician.")

    st.subheader("Likely matches")
    if not results:
        st.write("None of the conditions in this demo match your symptoms. "
                 "If you feel unwell, speak with a healthcare provider.")
    for r in results:
        label = "higher likelihood" if r["p"] >= 60 else "moderate likelihood" if r["p"] >= 40 else "lower likelihood"
        left, right = st.columns([4, 1])
        left.markdown(f"### {r['n']}")
        right.markdown(f"<p style='text-align:right;padding-top:1.4rem;font-family:monospace'>{r['p']}%</p>",
                       unsafe_allow_html=True)
        st.progress(r["p"] / 100)
        st.caption(f"`{label}` — matched on {r['m']} of your {len(picks)} selected "
                   f"{'symptom' if len(picks) == 1 else 'symptoms'}.")

    st.info("This is a demo interface with illustrative, rule-based output. It is not a medical device "
            "and not a diagnosis. Speak with a healthcare provider about real symptoms.")
