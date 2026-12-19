from streamlit.testing.v1 import AppTest
from unittest.mock import patch
at=AppTest.from_file("app.py").run()
assert not at.exception,at.exception
with patch("ollama.chat",return_value={"message":{"content":"Nice job. Fluency Score: 8/10"}}):
    at.chat_input[0].set_value("Hello").run()
assert not at.exception and at.session_state['turn_count']==1
with patch("ollama.chat",side_effect=ConnectionError()):
    at.chat_input[0].set_value("Retry").run()
assert not at.exception and at.session_state['turn_count']==1 and len(at.error)==1
print("Streamlit passes")
