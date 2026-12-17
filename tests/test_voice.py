import wave
from io import BytesIO

import pytest
from streamlit.testing.v1 import AppTest

from app import voice


def test_voice_waits_for_search_and_uses_the_edited_question(monkeypatch):
    calls = []

    def transcribe(model_dir, recording):
        calls.append((model_dir, recording))
        return "Roads in Tamil"

    monkeypatch.setattr(voice, "transcribe", transcribe)
    at = AppTest.from_string(
        'import streamlit as st\n'
        'from app.voice import question_input\n'
        'query = question_input("Question", ["roads"], "mp", "/model")\n'
        'if query:\n'
        '    st.write(query)\n'
    ).run()
    at.audio_input[0].upload("clip.wav", b"recording").run()
    assert not at.markdown
    assert calls == []

    at.button(key="transcribe-mp").click().run()
    assert at.text_input[0].value == "Roads in Tamil"
    assert not at.markdown

    at.text_input[0].set_value("Roads in Tamale").run()
    assert not at.markdown
    at.button(key="search-mp").click().run()
    assert at.markdown[0].value == "Roads in Tamale"
    assert calls == [("/model", b"recording")]
    assert not at.exception


def test_typing_works_without_a_checkpoint():
    at = AppTest.from_string(
        'import streamlit as st\n'
        'from app.voice import question_input\n'
        'st.write(question_input("Question", ["roads"], "mp", ""))\n'
    ).run()
    assert not at.audio_input
    at.text_input[0].set_value("Roads in Tamale").run()
    assert at.markdown[0].value == "Roads in Tamale"


def test_failed_transcription_keeps_typed_question(monkeypatch):
    def unavailable(model_dir, recording):
        raise FileNotFoundError(model_dir)

    monkeypatch.setattr(voice, "transcribe", unavailable)
    at = AppTest.from_string(
        'import streamlit as st\n'
        'from app.voice import question_input\n'
        'query = question_input("Question", ["roads"], "mp", "/missing-model")\n'
        'if query:\n'
        '    st.write(query)\n'
    ).run()
    at.text_input[0].set_value("Roads in Tamale").run()
    at.audio_input[0].upload("clip.wav", b"recording").run()
    at.button(key="transcribe-mp").click().run()
    assert at.warning
    assert not at.exception
    assert at.text_input[0].value == "Roads in Tamale"
    assert at.markdown[0].value == "Roads in Tamale"


def test_decoding_uses_prosit_settings_and_normalised_pcm(monkeypatch):
    def decode(audio, generate_kwargs):
        assert audio.tolist() == [-1.0, 0.5]
        assert generate_kwargs == {
            "language": "en",
            "task": "transcribe",
            "temperature": (0.0, 0.2, 0.4, 0.6, 0.8, 1.0),
            "compression_ratio_threshold": 1.35,
            "logprob_threshold": -1.0,
        }
        return {"text": " roads "}

    monkeypatch.setattr(voice, "load_whisper", lambda _: decode)
    recording = BytesIO()
    with wave.open(recording, "wb") as wav:
        wav.setparams((1, 2, 16000, 0, "NONE", "not compressed"))
        wav.writeframes(bytes.fromhex("00800040"))

    assert voice.transcribe("/model", recording.getvalue()) == "roads"
    with pytest.raises(voice.RecordingError):
        voice.transcribe("/model", b"not a WAV")


def test_a_ctranslate2_folder_runs_with_faster_whisper(tmp_path, monkeypatch):
    (tmp_path / "model.bin").write_bytes(b"")
    monkeypatch.setattr(voice, "faster", lambda checkpoint: ("faster", checkpoint))
    assert voice.load_whisper.__wrapped__(str(tmp_path)) == ("faster", tmp_path.resolve())
