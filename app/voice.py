"""Optional Whisper transcription for a citizen's question."""

import logging
import wave
from io import BytesIO
from pathlib import Path

import streamlit as st

LOGGER = logging.getLogger(__name__)
SAMPLE_RATE = 16_000
MAX_SECONDS = 30
GENERATE_KWARGS = {
    "language": "en",
    "task": "transcribe",
    "temperature": (0.0, 0.2, 0.4, 0.6, 0.8, 1.0),
    "compression_ratio_threshold": 1.35,
    "logprob_threshold": -1.0,
}


class RecordingError(ValueError):
    """An audio problem the person recording can fix."""


@st.cache_resource(show_spinner=False)
def load_whisper(model_dir: str):
    """A function (audio, generate_kwargs) -> {"text": ...}.

    A folder with model.bin is a CTranslate2 conversion (int8), run with faster-whisper: about 4x faster on the
    server's CPU (eval/results/v-voice). Otherwise the Hugging Face checkpoint, run with transformers.
    """
    checkpoint = Path(model_dir).expanduser().resolve(strict=True)
    if not checkpoint.is_dir():
        raise NotADirectoryError(checkpoint)
    if (checkpoint / "model.bin").exists():
        return faster(checkpoint)
    from transformers import pipeline

    return pipeline("automatic-speech-recognition", model=str(checkpoint), device="cpu", chunk_length_s=30)


def faster(checkpoint: Path):
    from faster_whisper import WhisperModel

    model = WhisperModel(str(checkpoint), device="cpu", compute_type="default")  # as converted (int8 or float32)

    def run(audio, generate_kwargs):
        k = generate_kwargs  # the same settings as the transformers path; greedy, as its generation config is
        segments, _ = model.transcribe(
            audio, language=k["language"], task=k["task"], beam_size=1, temperature=list(k["temperature"]),
            compression_ratio_threshold=k["compression_ratio_threshold"], log_prob_threshold=k["logprob_threshold"],
            condition_on_previous_text=False, without_timestamps=True)
        return {"text": "".join(s.text for s in segments)}

    return run


def transcribe(model_dir: str, recording: bytes) -> str:
    """Read the browser's WAV in memory and follow the Prosit 3 decoding settings."""
    import numpy as np

    try:
        with wave.open(BytesIO(recording), "rb") as wav:
            if (wav.getnchannels(), wav.getsampwidth(), wav.getframerate()) != (1, 2, SAMPLE_RATE):
                raise RecordingError("Record again using the microphone above.")
            frames = wav.getnframes()
            if not 0 < frames <= MAX_SECONDS * SAMPLE_RATE:
                raise RecordingError(f"Record a question between 0 and {MAX_SECONDS} seconds long.")
            samples = wav.readframes(frames)
    except (wave.Error, EOFError) as exc:
        raise RecordingError("That recording could not be read. Try recording again.") from exc

    if len(samples) != frames * 2:
        raise RecordingError("That recording is incomplete. Try recording again.")
    audio = np.frombuffer(samples, dtype="<i2").astype(np.float32) / 32_768
    if not audio.any():
        raise RecordingError("No sound was detected. Check your microphone and try again.")
    return load_whisper(model_dir)(audio, generate_kwargs=GENERATE_KWARGS.copy())["text"].strip()


def question_input(label: str, topics: list[str], speaker_id: str, model_dir: str) -> str:
    """Use the normal typed search and wait for confirmation after transcription."""
    placeholder = "e.g. roads, galamsey, teachers' pay"
    if not model_dir:
        pick = st.pills("Popular topics", topics, selection_mode="single")
        return st.text_input(label, value=pick or "", placeholder=placeholder)

    draft_key = f"question-{speaker_id}"
    pending_key = f"voice-review-{speaker_id}"
    topic_key = f"topic-{speaker_id}"

    def select_topic():
        st.session_state[draft_key] = st.session_state[topic_key] or ""
        st.session_state[pending_key] = False

    st.pills(
        "Popular topics", topics, selection_mode="single", key=topic_key, on_change=select_topic,
    )
    recording = st.audio_input("Record a question", sample_rate=SAMPLE_RATE, key=f"audio-{speaker_id}")
    if recording is not None and st.button("Transcribe", key=f"transcribe-{speaker_id}"):
        try:
            with st.spinner("Transcribing your question..."):
                transcript = transcribe(model_dir, recording.getvalue())
        except RecordingError as exc:
            st.warning(str(exc))
        except Exception:
            LOGGER.exception("Whisper transcription failed")
            st.warning("Voice transcription is unavailable. You can type your question below.")
        else:
            if transcript:
                st.session_state[draft_key] = transcript
                st.session_state[pending_key] = True
            else:
                st.warning("No speech was transcribed. Try recording again or type your question.")

    question = st.text_input(label, key=draft_key, placeholder=placeholder)
    if st.session_state.get(pending_key):
        if not st.button("Search", key=f"search-{speaker_id}"):
            return ""
        st.session_state[pending_key] = False
    return question
