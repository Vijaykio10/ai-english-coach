import streamlit as st
import ollama
from streamlit_mic_recorder import mic_recorder
from gtts import gTTS
import whisper
import tempfile
import datetime
import json
import os
import re

# ------------------------------
# CONFIG
# ------------------------------
st.set_page_config(page_title="AI English Coach Pro", page_icon="🚀")

# ------------------------------
# LOAD MODELS (CACHED)
# ------------------------------
@st.cache_resource
def load_whisper():
    return whisper.load_model("base")

whisper_model = load_whisper()

# ------------------------------
# SIDEBAR SETTINGS
# ------------------------------
st.sidebar.title("⚙️ Settings")

level = st.sidebar.selectbox(
    "Level",
    ["Beginner", "Intermediate", "Advanced"],
    key="level"
)

mode = st.sidebar.selectbox(
    "Mode",
    ["Practice", "Interview"],
    key="mode"
)

# Reset conversation button
if st.sidebar.button("🔄 New Conversation"):
    st.session_state.messages = []
    st.session_state.turn_count = 0
    st.session_state.fluency_scores = []
    st.session_state.history_log = []
    st.rerun()

# ------------------------------
# SESSION STATE INIT
# ------------------------------
def init_session():
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "turn_count" not in st.session_state:
        st.session_state.turn_count = 0
    if "fluency_scores" not in st.session_state:
        st.session_state.fluency_scores = []
    if "history_log" not in st.session_state:
        st.session_state.history_log = []

init_session()

# ------------------------------
# SYSTEM PROMPT
# ------------------------------
def get_system_prompt(level, mode):
    return f"""You are a professional English speaking coach.

Student level: {level}
Session mode: {mode}

Your responses must follow this structure:

1. Corrected Sentence
2. Natural Response
3. Improvement Tip
4. Practice Question

Additionally, at the end of your response include a fluency score like: "Fluency Score: X/10" (replace X with a number 0-10).

Rules:
- Be concise and encouraging.
- Adapt your language to the student's level.
- Point out grammar/vocabulary mistakes gently.
- In Interview mode, simulate a real job interview."""

# ------------------------------
# EXTRACT FLUENCY SCORE FROM AI RESPONSE
# ------------------------------
def extract_fluency_score(text):
    match = re.search(r"Fluency Score:\s*(\d+(?:\.\d+)?)/10", text, re.IGNORECASE)
    if match:
        return float(match.group(1))
    return None

# ------------------------------
# FALLBACK SCORING (if AI doesn't provide one)
# ------------------------------
def fallback_score(user_input):
    words = user_input.split()
    length = len(words)
    grammar_penalty = 0
    if "yesterday" in user_input and "went" not in user_input:
        grammar_penalty += 2
    score = max(3, min(10, length // 2 + 3 - grammar_penalty))
    return score

# ------------------------------
# AI RESPONSE GENERATION
# ------------------------------
def generate_response(user_input):
    # Build message history for Ollama
    messages = [{"role": "system", "content": get_system_prompt(level, mode)}]
    for msg in st.session_state.messages:
        # Skip system messages that might have been stored accidentally
        if msg["role"] in ("user", "assistant"):
            messages.append({"role": msg["role"], "content": msg["content"]})
    # Add current user input
    messages.append({"role": "user", "content": user_input})

    try:
        response = ollama.chat(model="mistral:7b", messages=messages)
        reply = response["message"]["content"]
    except Exception as e:
        reply = f"⚠️ Error connecting to Ollama: {e}\n\nPlease ensure Ollama is running and the model 'mistral:7b' is available."

    # Try to get fluency score from AI response
    score = extract_fluency_score(reply)
    if score is None:
        score = fallback_score(user_input)
        # Append score to reply if missing
        reply += f"\n\n⭐ Fluency Score: {score}/10"
    else:
        # Ensure score is displayed (it might already be in the text)
        if f"Fluency Score: {score}/10" not in reply:
            reply += f"\n\n⭐ Fluency Score: {score}/10"

    # Log the interaction
    log_entry = {
        "time": str(datetime.datetime.now()),
        "input": user_input,
        "response": reply,
        "score": score
    }
    st.session_state.history_log.append(log_entry)
    st.session_state.fluency_scores.append(score)
    st.session_state.turn_count += 1

    return reply

# ------------------------------
# TEXT TO SPEECH (only natural response part)
# ------------------------------
def speak(text):
    # Extract the "Natural Response" part for speech
    natural_part = ""
    lines = text.split('\n')
    capture = False
    for line in lines:
        if line.lower().startswith("2. natural response"):
            capture = True
            # Optionally include the line itself, but usually the content follows
            continue
        if capture and line.strip() and not line[0].isdigit() and not line.lower().startswith("3."):
            natural_part += line + " "
        if line.lower().startswith("3."):
            break

    if not natural_part.strip():
        # Fallback: read first 200 characters
        natural_part = text[:200]

    try:
        tts = gTTS(natural_part)
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as fp:
            tts.save(fp.name)
            audio_bytes = open(fp.name, "rb").read()
        st.audio(audio_bytes, format="audio/mp3")
        os.unlink(fp.name)  # Clean up temp file
    except Exception as e:
        st.warning(f"Text-to-speech failed: {e}")

# ------------------------------
# UI TITLE
# ------------------------------
st.title("🚀 AI English Coach Pro")

# ------------------------------
# DISPLAY CHAT HISTORY
# ------------------------------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# ------------------------------
# VOICE INPUT
# ------------------------------
if "voice_text" not in st.session_state:
    st.session_state.voice_text = None

voice = mic_recorder(
    start_prompt="🎤 Speak",
    stop_prompt="Stop",
    key="rec"
)

if voice and voice["bytes"]:
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as f:
        f.write(voice["bytes"])
        audio_path = f.name

    try:
        result = whisper_model.transcribe(audio_path)
        st.session_state.voice_text = result["text"]
    except Exception as e:
        st.error(f"Speech recognition failed: {e}")
    finally:
        os.unlink(audio_path)  # Clean up

# ------------------------------
# HANDLE USER INPUT (voice or text)
# ------------------------------
def handle_input(user_input):
    if not user_input.strip():
        return

    # Display user message
    with st.chat_message("user"):
        st.write(user_input)
    st.session_state.messages.append({"role": "user", "content": user_input})

    # Generate and display assistant response
    reply = generate_response(user_input)
    with st.chat_message("assistant"):
        st.write(reply)
    st.session_state.messages.append({"role": "assistant", "content": reply})

    # Text-to-speech
    speak(reply)

# Process voice input
if st.session_state.voice_text:
    handle_input(st.session_state.voice_text)
    st.session_state.voice_text = None

# Process text input
user_input = st.chat_input("Speak or type...")
if user_input:
    handle_input(user_input)

# ------------------------------
# DASHBOARD (sidebar)
# ------------------------------
st.sidebar.title("📊 Dashboard")

st.sidebar.metric("Total Practice Turns", st.session_state.turn_count)

if st.session_state.fluency_scores:
    avg_fluency = sum(st.session_state.fluency_scores) / len(st.session_state.fluency_scores)
    st.sidebar.metric("Avg Fluency", round(avg_fluency, 1))
    last_score = st.session_state.fluency_scores[-1]
    st.sidebar.metric("Last Fluency", round(last_score, 1))

# ------------------------------
# EXPORT REPORT
# ------------------------------
st.sidebar.title("📁 Export")

if st.sidebar.button("Download Report"):
    avg = sum(st.session_state.fluency_scores) / len(st.session_state.fluency_scores) if st.session_state.fluency_scores else 0
    report = {
        "total_turns": st.session_state.turn_count,
        "average_fluency": round(avg, 2),
        "history": st.session_state.history_log
    }
    report_json = json.dumps(report, indent=4)
    st.sidebar.download_button(
        label="✅ Click to Save JSON",
        data=report_json,
        file_name=f"english_coach_report_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
        mime="application/json"
    )

# ------------------------------
# INTERVIEW MODE SUGGESTION
# ------------------------------
if mode == "Interview":
    st.sidebar.title("💼 Interview Practice")
    interview_questions = [
        "Tell me about yourself.",
        "What are your strengths and weaknesses?",
        "Why do you want this job?",
        "Where do you see yourself in 5 years?",
        "Describe a challenging situation and how you handled it."
    ]
    import random
    q = random.choice(interview_questions)
    st.sidebar.info(f"**Try answering:** {q}")

# ------------------------------
# DAILY TASK
# ------------------------------
st.sidebar.title("🎯 Daily Task")
daily_tasks = {
    "Beginner": "Describe your daily routine in 5 sentences.",
    "Intermediate": "Talk about a recent challenge and how you overcame it.",
    "Advanced": "Explain your career goals and the steps you're taking to achieve them."
}
st.sidebar.write(daily_tasks[level])