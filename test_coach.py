import runpy
import sys
import unittest
from unittest.mock import MagicMock, patch


class State(dict):
    __setattr__ = dict.__setitem__
    __getattr__ = dict.__getitem__


class TestCoach(unittest.TestCase):
    def setUp(self):
        self.st = MagicMock()
        self.st.cache_resource = lambda fn: fn
        self.st.session_state = State()
        self.st.sidebar.selectbox.side_effect = ["Beginner", "Practice"]
        self.st.sidebar.button.return_value = False
        self.st.sidebar.checkbox.return_value = False
        self.st.chat_input.return_value = None
        self.mods = {name: MagicMock() for name in
                     ("ollama", "whisper", "streamlit_mic_recorder", "gtts")}
        self.mods["streamlit"] = self.st
        self.mods["streamlit_mic_recorder"].mic_recorder.return_value = None
        self.chat = self.mods["ollama"].chat
        self.chat.return_value = {"message": {"content": "Fluency Score: 8/10"}}
        with patch.dict(sys.modules, self.mods):
            self.send = runpy.run_path("app.py")["handle_input"]

    def test_outage(self):
        self.chat.side_effect = ConnectionError()
        self.send("Hello")
        state = self.st.session_state
        self.assertEqual(state.turn_count, 0)
        self.assertEqual(state.fluency_scores, [])
        self.assertEqual(state.history_log, [])
        self.assertEqual(state.messages, [])
        self.mods["gtts"].gTTS.assert_not_called()

    def test_audio_in_memory(self):
        self.send.__globals__["read_aloud"] = True
        tts = self.mods["gtts"].gTTS.return_value
        tts.write_to_fp.side_effect = lambda stream: stream.write(b"mp3")
        self.send("Hello")
        self.st.audio.assert_called_once_with(b"mp3", format="audio/mpeg")

    def test_no_invented_scores(self):
        for answer in ("Try again", "Fluency Score: 12/10", "Fluency Score: 5/100"):
            self.chat.return_value = {"message": {"content": answer}}
            self.send("Hi")
        self.assertEqual(self.st.session_state.fluency_scores, [])
        self.assertEqual(self.st.session_state.turn_count, 3)
        self.assertIsNone(self.st.session_state.history_log[-1]["score"])

    def test_text_only_defaults(self):
        self.send("Hello")
        self.mods["whisper"].load_model.assert_not_called()
        self.mods["gtts"].gTTS.assert_not_called()

    def test_history(self):
        self.send("Hello")
        self.send("Next")
        roles = [m["role"] for m in self.chat.call_args.kwargs["messages"]]
        self.assertEqual(roles, ["system", "user", "assistant", "user"])
        self.assertEqual(self.st.session_state.fluency_scores, [8, 8])


if __name__ == "__main__":
    unittest.main()
