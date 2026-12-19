# AI English Coach Pro

## 0.1.0

- Practice with text without loading Whisper. The first microphone recording loads the speech model.
- Keep speech playback off for local practice. Enabling read-aloud sends reply text to Google.
- Send each prompt once. Failed Ollama calls no longer change practice statistics.
- Export missing scores as JSON null. The average includes only valid scores between 0 and 10.
- Run automated unit and Streamlit interface tests on Python 3.12.

### Validation limits

Tests simulate model responses. Live microphone capture, Whisper, Mistral and Google speech output need hands-on evaluation. Scores are for practice and have not been validated as a language assessment.

[Share feedback](https://github.com/Vijaykio10/ai-english-coach/issues/new?template=feedback.md) using fictional examples only.
