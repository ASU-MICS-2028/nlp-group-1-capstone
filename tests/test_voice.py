import wave
from io import BytesIO

import pytest
from streamlit.testing.v1 import AppTest

from app import voice


APP = (
    'import streamlit as st\n'
    'from app.voice import question_input\n'
    'query = question_input("Question", ["roads"], "mp", "{model}")\n'
    'if query:\n'
    '    st.write(query, st.session_state["source-mp"])\n'
)


def test_voice_fills_the_bar_and_waits_for_search(monkeypatch):
    calls = []

    def transcribe(model_dir, recording):
        calls.append((model_dir, recording))
        return "Roads in Tamil"

    monkeypatch.setattr(voice, "transcribe", transcribe)
    at = AppTest.from_string(APP.format(model="/model")).run()
    at.audio_input[0].upload("clip.wav", b"recording").run()
    assert not at.markdown and calls == []

    at.button(key="transcribe-mp").click().run()
    assert at.text_input[0].value == "Roads in Tamil"
    assert not at.markdown

    at.text_input[0].set_value("Roads in Tamale")
    at.button(key="search-mp").click().run()
    assert at.markdown[0].value == "Roads in Tamale voice"
    assert calls == [("/model", b"recording")]
    assert not at.exception


def test_typing_waits_for_search_without_a_checkpoint():
    at = AppTest.from_string(APP.format(model="")).run()
    assert not at.audio_input
    at.text_input[0].set_value("Roads in Tamale").run()
    assert not at.markdown  # typing alone does not search
    at.text_input[0].set_value("Roads in Tamale")
    at.button(key="search-mp").click().run()
    assert at.markdown[0].value == "Roads in Tamale typed"


def test_a_topic_searches_at_once():
    at = AppTest.from_string(APP.format(model="")).run()
    at.button_group[0].set_value("roads").run()
    assert at.markdown[0].value == "roads topic"
    assert at.text_input[0].value == "roads"



def test_a_topic_in_twi_shows_twi_but_searches_in_english():
    app = APP.format(model="").replace('"mp", "")', '"mp", "", t=lambda s: {"roads": "akwan"}.get(s, s))')
    at = AppTest.from_string(app).run()
    at.button_group[0].set_value("roads").run()
    assert at.markdown[0].value == "roads topic"
    assert at.text_input[0].value == "akwan"

def test_failed_transcription_keeps_the_typed_question(monkeypatch):
    def unavailable(model_dir, recording):
        raise FileNotFoundError(model_dir)

    monkeypatch.setattr(voice, "transcribe", unavailable)
    at = AppTest.from_string(APP.format(model="/missing-model")).run()
    at.text_input[0].set_value("Roads in Tamale")
    at.button(key="search-mp").click().run()
    at.audio_input[0].upload("clip.wav", b"recording").run()
    at.button(key="transcribe-mp").click().run()
    assert at.warning and not at.exception
    assert at.text_input[0].value == "Roads in Tamale"
    assert at.markdown[0].value == "Roads in Tamale typed"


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


def test_twi_voice_goes_to_khaya_and_is_marked_for_translation(monkeypatch):
    def whisper(model_dir, recording):
        raise AssertionError("Whisper must not hear Twi")

    monkeypatch.setattr(voice, "transcribe", whisper)
    app = APP.format(model="").replace(
        '"mp", "")', '"mp", "", twi_asr=lambda audio: "Akwan ne akwantu" if audio == b"recording" else "")')
    at = AppTest.from_string(app).run()
    at.audio_input[0].upload("clip.wav", b"recording").run()
    at.button(key="transcribe-mp").click().run()
    assert at.text_input[0].value == "Akwan ne akwantu"
    at.text_input[0].set_value("Akwan ne akwantu")
    at.button(key="search-mp").click().run()
    assert at.markdown[0].value == "Akwan ne akwantu voice-twi"
    assert not at.exception


def test_khaya_asr_sends_raw_wav_and_reads_text():
    sent = {}

    class Reply:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self):
            return b'{"text": "Akwan ne akwantu "}'

    def urlopen(req, timeout):
        sent.update(url=req.full_url, body=req.data, type=req.get_header("Content-type"), auth=req.get_header("Authorization"))
        return Reply()

    assert voice.khaya_asr("k", urlopen)(b"RIFF") == "Akwan ne akwantu"
    assert sent == {"url": "https://api.khaya.ai/asr/v1/transcribe?language=twi", "body": b"RIFF",
                    "type": "audio/wav", "auth": "Bearer k"}
