# AI English Coach Pro 🎙️

An AI-powered English speaking practice assistant that combines **voice input, speech-to-text, conversational AI, fluency scoring, and text-to-speech** in a Streamlit application.

## ✨ Features

- 🎤 Voice input through the browser
- 📝 Speech-to-text transcription with OpenAI Whisper
- 🤖 Local conversational AI using Ollama + Mistral 7B
- 📚 Beginner, Intermediate, and Advanced practice levels
- 💼 Practice and Interview modes
- ✍️ Grammar correction and improvement tips
- 📊 Fluency scoring and practice metrics
- 🔊 Text-to-speech responses with gTTS
- 📁 Exportable JSON practice reports
- 🔄 Conversation reset and session tracking

## 🧠 How It Works

```text
Voice / Text Input
       ↓
   Whisper STT
       ↓
Conversation + Context
       ↓
 Ollama / Mistral 7B
       ↓
Correction + Fluency Score
       ↓
     gTTS
       ↓
 Spoken AI Response
```

## 🛠️ Tech Stack

- **Python**
- **Streamlit** — application UI
- **OpenAI Whisper** — speech recognition
- **Ollama** — local LLM runtime
- **Mistral 7B** — conversational model
- **gTTS** — text-to-speech
- **streamlit-mic-recorder** — browser voice input

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/Vijaykio10/ai-english-coach.git
cd ai-english-coach
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Install and run Ollama

Make sure Ollama is installed and the Mistral model is available:

```bash
ollama pull mistral:7b
```

Keep Ollama running while using the application.

### 4. Start the application

```bash
streamlit run app.py
```

## 🎯 Practice Modes

| Mode | Purpose |
|---|---|
| Practice | Everyday English speaking practice and feedback |
| Interview | Job-interview style speaking practice |

The application also adapts feedback to three levels: **Beginner, Intermediate, and Advanced**.

## 📊 Session Tracking

The app tracks practice turns, fluency scores, average fluency, and conversation history during a session. Practice history can be exported as a JSON report.

## 🔐 Privacy-Oriented Design

The conversational model runs locally through Ollama, avoiding the need to send conversation prompts to a hosted LLM API. Speech recognition and text-to-speech behavior depend on the libraries/services used by the application.

## 📌 Project Focus

This project demonstrates how a lightweight Python application can combine **LLMs + speech AI + interactive UI + session analytics** into a practical end-user product.

## 👨‍💻 Author

**Vijaya Ragunath**

- GitHub: https://github.com/Vijaykio10
- LinkedIn: https://www.linkedin.com/in/vijayaragunath
- Portfolio: https://vijaya-portfolio-seven.vercel.app/
