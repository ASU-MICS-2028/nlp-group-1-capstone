"""Optional Whisper transcription for a citizen's question, and the question bar it fills.

English speech goes through the Prosit 3 Whisper-small (M3) on the server's CPU, forced to English, with Prosit 3's
decoding settings (GENERATE_KWARGS). In Twi mode the recording goes to GhanaNLP's Khaya speech API instead. The
microphone only shows when WHISPER_MODEL_DIR is set, or in Twi mode when KHAYA_API_KEY is set.

Run: not on its own; app/streamlit_app.py calls question_input. To switch English voice on locally:

    WHISPER_MODEL_DIR=/path/to/checkpoint uv run streamlit run app/streamlit_app.py

Reads: the model folder in WHISPER_MODEL_DIR (on the server, a CTranslate2 int8 conversion, decision 0019) and the
browser's recording, in memory. Writes: nothing; the app does not save recordings.

Place in the pipeline: before the search. The transcript fills the question bar and waits for the search button, so
the person can fix it first: Ghanaian names often come out wrong ("Jaman North" became "German Nord",
eval/results/v-voice/run.md).
"""

import json
import logging
import urllib.request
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

    Kept once per server process (st.cache_resource), so only the first question waits for the model to load.

    Args:
        model_dir: the model folder (WHISPER_MODEL_DIR).

    Returns:
        The function above.

    Raises:
        FileNotFoundError: the folder does not exist.
        NotADirectoryError: the path is a file.
    """
    checkpoint = Path(model_dir).expanduser().resolve(strict=True)
    if not checkpoint.is_dir():
        raise NotADirectoryError(checkpoint)
    if (checkpoint / "model.bin").exists():
        return faster(checkpoint)
    from transformers import pipeline

    return pipeline("automatic-speech-recognition", model=str(checkpoint), device="cpu", chunk_length_s=30)


def faster(checkpoint: Path):
    """A CTranslate2 Whisper folder loaded with faster-whisper, wrapped to be called like the transformers pipeline.

    Args:
        checkpoint: the folder with model.bin.

    Returns:
        A function (audio, generate_kwargs) -> {"text": ...}.
    """
    from faster_whisper import WhisperModel

    model = WhisperModel(str(checkpoint), device="cpu", compute_type="default")  # as converted (int8 or float32)

    def run(audio, generate_kwargs):
        """Transcribe one clip (float32 samples at 16 kHz) into {"text": ...}."""
        k = generate_kwargs  # the same settings as the transformers path; greedy, as its generation config is
        segments, _ = model.transcribe(
            audio, language=k["language"], task=k["task"], beam_size=1, temperature=list(k["temperature"]),
            compression_ratio_threshold=k["compression_ratio_threshold"], log_prob_threshold=k["logprob_threshold"],
            condition_on_previous_text=False, without_timestamps=True)
        return {"text": "".join(s.text for s in segments)}

    return run


def transcribe(model_dir: str, recording: bytes) -> str:
    """Read the browser's WAV in memory and follow the Prosit 3 decoding settings.

    Steps:
      1. Open the WAV from memory (nothing is written to disk). It must be mono, 16-bit, 16 kHz, which is what
         st.audio_input(sample_rate=SAMPLE_RATE) sends.
      2. Check it is between 1 frame and MAX_SECONDS (30 s) long, and that all its frames are there.
      3. Turn the 16-bit samples into floats between -1 and 1 (divide by 32,768), as Whisper expects.
      4. Refuse a recording that is all silence.
      5. Transcribe with a copy of GENERATE_KWARGS, so a call cannot change the shared settings.

    Args:
        model_dir: the model folder (WHISPER_MODEL_DIR).
        recording: the WAV bytes from the browser.

    Returns:
        The transcript, trimmed.

    Raises:
        RecordingError: the recording is in the wrong format, too long, cut short or silent; the message tells the
            person what to do.
    """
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


KHAYA_ASR = "https://api.khaya.ai/asr/v1/transcribe?language=twi"


def khaya_asr(key: str, urlopen=urllib.request.urlopen):
    """Twi speech to Twi text with GhanaNLP's Khaya (docs.khaya.ai/asr): the browser's WAV as the body.

    Args:
        key: the KHAYA_API_KEY.
        urlopen: urllib's urlopen; tests pass a fake, so no call leaves the machine.

    Returns:
        A function recording -> Twi text. It raises on a network or API error; question_input catches that.
    """
    def transcribe_twi(recording: bytes) -> str:
        """Send one WAV to Khaya and return its Twi text, trimmed."""
        req = urllib.request.Request(KHAYA_ASR, data=recording, method="POST",
                                     headers={"Content-Type": "audio/wav", "Authorization": f"Bearer {key}"})
        with urlopen(req, timeout=60) as r:
            return json.loads(r.read())["text"].strip()
    return transcribe_twi


def question_input(label: str, topics: list[str], speaker_id: str, model_dir: str, t=str,
                   placeholder: str = "e.g. roads, galamsey, teachers' pay", twi_asr=None) -> str:
    """One search bar: type and press search, tap a topic, or speak. Returns the question last searched ("" before).

    How it was asked is kept in st.session_state[f"source-{speaker_id}"]: "typed", "topic", "voice" or
    "voice-twi". Topics and Whisper transcripts are English (Whisper is forced to English); with twi_asr (Khaya, in
    Twi mode) the recording is written down in Twi, so typed and "voice-twi" questions may need translating.
    A transcript fills the bar and waits for the search button, so the person can fix it first. t translates the
    page's own words (app/twi_ui.csv).

    Args:
        label: the question box's label (hidden on the page).
        topics: the topic pills (common/topics.csv).
        speaker_id: the MP's mp_id; every key ends with it, so each MP has their own bar and last question.
        model_dir: the Whisper folder; "" or None for no English voice.
        t: the translator from app/twi_ui.py.
        placeholder: the grey hint in the empty bar.
        twi_asr: khaya_asr(...) in Twi mode with a Khaya key, else None.

    Returns:
        The question last searched for this MP, or "" before the first search.
    """
    draft, asked, source = f"question-{speaker_id}", f"asked-{speaker_id}", f"source-{speaker_id}"
    topic_key, heard = f"topic-{speaker_id}", f"heard-{speaker_id}"
    if heard in st.session_state:  # a transcript from the last run goes into the bar before the bar is drawn
        st.session_state[draft] = st.session_state.pop(heard)
        st.session_state[source] = "voice-twi" if twi_asr else "voice"

    with st.container(key=f"ask-{speaker_id}"), st.form(f"form-{speaker_id}", border=False, enter_to_submit=True):
        box, button = st.columns([0.86, 0.14], vertical_alignment="center")
        box.text_input(label, key=draft, placeholder=placeholder, label_visibility="collapsed")
        if button.form_submit_button(t("Search"), icon=":material/search:", type="primary", key=f"search-{speaker_id}"):
            st.session_state[asked] = st.session_state[draft]
            if not str(st.session_state.get(source, "")).startswith("voice"):
                st.session_state[source] = "typed"

    def pick():
        """A topic was tapped: search the English topic and show it in the bar in the page's language."""
        if st.session_state[topic_key]:
            st.session_state[asked] = st.session_state[topic_key]  # the search runs on the English topic
            st.session_state[draft] = t(st.session_state[topic_key])  # the bar shows it in the page's language
            st.session_state[source] = "topic"

    st.pills(t("Or tap a topic"), topics, selection_mode="single", key=topic_key, on_change=pick, format_func=t)

    if model_dir or twi_asr:
        if twi_asr:
            prompt = t("Or ask by voice, in Twi: tap the microphone, speak, then tap it again to stop")
        else:
            prompt = t("Or ask by voice, in English: tap the microphone, speak, then tap it again to stop")
        recording = st.audio_input(prompt, sample_rate=SAMPLE_RATE, key=f"audio-{speaker_id}")
        if recording is not None and st.button(t("Write down what I said"), key=f"transcribe-{speaker_id}"):
            try:
                with st.spinner(t("Writing down your question (about 7 seconds)...")):
                    transcript = twi_asr(recording.getvalue()) if twi_asr else transcribe(model_dir, recording.getvalue())
            except RecordingError as exc:
                st.warning(str(exc))
            except Exception:
                LOGGER.exception("Transcription failed")
                st.warning(t("Voice is not working right now. Please type your question."))
            else:
                if transcript:
                    st.session_state[heard] = transcript
                    st.rerun()
                st.warning(t("No speech was heard. Try again, or type your question."))
    return st.session_state.get(asked, "")
