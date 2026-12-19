# AI English Coach Pro 🎙️

> A voice-first English speaking practice application combining **speech recognition, a local LLM, feedback generation, fluency scoring, text-to-speech, and session analytics** in one lightweight Streamlit app.

## 🎯 Problem

English learners can practice grammar with static exercises, but speaking practice needs an interactive feedback loop: **speak → understand → respond → correct → practice again**.

This project explores that loop with an AI assistant that can accept either voice or text and return structured coaching feedback.

## 💡 Solution

AI English Coach Pro provides two practice modes:

- **Practice** — everyday English conversation and correction
- **Interview** — job-interview style speaking practice

The learner can choose **Beginner, Intermediate, or Advanced** difficulty. Each interaction produces a corrected sentence, a natural response, an improvement tip, a practice question, and, when available, a fluency score.

## 🏗️ Architecture

```text
                 ┌─────────────────────┐
                 │   Streamlit UI      │
                 │ Voice / Text Input  │
                 └──────────┬──────────┘
                            │
                 ┌──────────▼──────────┐
                 │   Input Processing  │
                 │                     │
                 │ Voice → Whisper STT │
                 │ Text  → Direct      │
                 └──────────┬──────────┘
                            │
                 ┌──────────▼──────────┐
                 │ Conversation Layer │
                 │ Session + Context  │
                 └──────────┬──────────┘
                            │
                 ┌──────────▼──────────┐
                 │  Ollama + Mistral 7B│
                 │   Local LLM         │
                 └──────────┬──────────┘
                            │
             ┌──────────────┼──────────────┐
             │              │              │
        Correction      Fluency        Practice
        + Response       Score           Prompt
             │              │              │
             └──────────────┼──────────────┘
                            │
                 ┌──────────▼──────────┐
                 │      gTTS           │
                 │ Spoken Response     │
                 └─────────────────────┘

          Session history → Dashboard → JSON Export
```

## ✨ Key Features

- 🎤 Browser-based voice recording
- 📝 Speech-to-text with OpenAI Whisper
- 🤖 Local conversational AI with Ollama + Mistral 7B
- 📚 Beginner, Intermediate, and Advanced levels
- 💼 Practice and Interview modes
- ✍️ Structured grammar and vocabulary feedback
- 📊 Fluency scoring with session-level metrics
- 🔊 Text-to-speech responses with gTTS
- 📁 JSON export of practice history
- 🔄 Conversation reset and session state management

## 🔄 Core Interaction Flow

```text
User speaks or types
        ↓
Convert voice to text (Whisper)
        ↓
Add conversation context
        ↓
Generate coaching response (Mistral 7B)
        ↓
Extract optional fluency score
        ↓
Store session metrics
        ↓
Speak the response (gTTS)
```

## 🧠 Engineering Highlights

### Conversation state

Streamlit session state is used to maintain messages, practice turns, fluency scores, and interaction history during a session.

### Structured AI responses

The system prompt asks the model to consistently return four coaching components:

1. Corrected Sentence
2. Natural Response
3. Improvement Tip
4. Practice Question

A fluency score is also requested and extracted programmatically.

### Missing scores

Only scores from 0 to 10 count toward the average. If the model omits a score or returns an invalid one, the export records `null`. A failed model call does not count as a turn.

### Local LLM inference

Ollama runs the conversational model locally, making the project useful as an example of integrating an LLM without building the application around a hosted LLM API.

### Resource management

Whisper loads on the first recording. Each recording is processed once. The app removes the temporary WAV after transcription and plays synthesised audio from memory.

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| UI | Streamlit |
| Language | Python |
| Speech-to-Text | OpenAI Whisper |
| LLM Runtime | Ollama |
| LLM | Mistral 7B |
| Text-to-Speech | gTTS |
| Voice Input | streamlit-mic-recorder |
| Session Data | Streamlit Session State |
| Export | JSON |

## 🚀 Getting Started

### Prerequisites

- Python 3.12 (tested)
- Ollama
- Mistral 7B model
- A microphone and FFmpeg on your PATH for voice practice

### 1. Clone

```bash
git clone https://github.com/Vijaykio10/ai-english-coach.git
cd ai-english-coach
```

### 2. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 3. Download the local LLM

```bash
ollama pull mistral:7b
```

Make sure the Ollama service is running.

### 4. Launch

```bash
streamlit run app.py
```

Open the local Streamlit URL shown in your terminal.

## 📊 Session Analytics

The application tracks:

- Total practice turns
- Average fluency
- Latest fluency score
- Conversation history
- Timestamped interaction records

The session can be exported as a JSON report from the sidebar.

## ⚠️ Current Limitations

This is a portfolio/learning project rather than a production language-assessment system.

- Scores reflect model feedback on text, not a validated measure of pronunciation or speaking ability.
- LLM-generated feedback can be imperfect.
- Whisper and local Mistral inference can require significant CPU/RAM depending on the machine.
- Read-aloud is off by default. Enabling it sends reply text to Google via gTTS. Keep downloaded JSON reports private.
- Session analytics are maintained in Streamlit session state rather than a persistent database.

## 🔮 Possible Next Steps

- Persistent user profiles and progress history
- More robust pronunciation analysis
- Better rubric-based fluency evaluation
- Persistent database storage
- Authentication and multi-user support
- Automated evaluation tests for coaching responses
- Containerized deployment
- Optional cloud LLM provider support

## 📌 What This Project Demonstrates

This project is intentionally more than a chatbot UI. It demonstrates how to combine several AI capabilities into an end-to-end application:

**Speech AI → LLM → Structured feedback → Scoring → TTS → Analytics**

It is a practical example of building an AI feature as a complete user workflow rather than exposing a model through a single prompt.

## 👨‍💻 Author

**Vijaya Ragunath** — M.Sc. Applied Data Science | AI/ML | Generative AI

- GitHub: https://github.com/VijayaKio10
- LinkedIn: https://www.linkedin.com/in/vijayaragunath
- Portfolio: https://vijaya-portfolio-seven.vercel.app/

## Try your first conversation

Start Ollama and run the app. Choose **Practice**, type “I went to the library yesterday,” and check that the turn count increases by one. Switch to **Interview** for job interview prompts. To test speech, record a short sentence and stop. The first recording may trigger a Whisper model download.

## Testing and contributing

After installing dependencies, run `python smoke.py` to test the Streamlit interface with a simulated Ollama service. To share [feedback](https://github.com/Vijaykio10/ai-english-coach/issues/new), describe the exercise, what helped and one thing you would change.

Run `python -m unittest -v test_coach` from the repository root. These tests use simulated services and require only Python. They check conversation history, failed model calls and audio playback. Test real microphone input, local inference and playback separately before a release.

To report a bug, open a GitHub issue with your OS, Python version, practice mode, steps to reproduce, expected result and actual result. Use a fictional example. Keep recordings, personal transcripts and credentials private.

For a pull request, describe the problem and include a regression test when possible.

## License

The original project code is available under the [MIT License](LICENSE). Third-party models, libraries and services have their own terms.
