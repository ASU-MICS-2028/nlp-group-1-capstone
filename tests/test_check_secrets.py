import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_secrets.py"


def run_on(tmp_path, files):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    for name, text in files.items():
        p = tmp_path / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
        subprocess.run(["git", "add", "-f", name], cwd=tmp_path, check=True)
    return subprocess.run([sys.executable, str(SCRIPT), "--staged"], cwd=tmp_path, capture_output=True, text=True)


def test_blocks_env(tmp_path):
    r = run_on(tmp_path, {".env": "HF_TOKEN=x\n"})
    assert r.returncode == 1 and ".env" in r.stderr


def test_blocks_audio_and_models(tmp_path):
    for name in ["a.wav", "x.safetensors", "data/clip.flac", "audio.tar.gz", "w.pt", "m.bin", "c.ckpt"]:
        d = tmp_path / name.replace("/", "_").replace(".", "_")
        d.mkdir()
        r = run_on(d, {name: "x"})
        assert r.returncode == 1, name


def test_blocks_hf_token(tmp_path):
    r = run_on(tmp_path, {"notes.md": "token hf_" + "a" * 34 + "\n"})
    assert r.returncode == 1 and "notes.md:1" in r.stderr


def test_allows_csv(tmp_path):
    r = run_on(tmp_path, {"common/test_set.csv": "audio_id,transcript\n1,the patient has fever\n"})
    assert r.returncode == 0, r.stderr


def test_allows_code_under_models(tmp_path):
    r = run_on(tmp_path, {"models/rnn_ctc/train.py": "print('hi')\n"})
    assert r.returncode == 0, r.stderr


def test_blocks_more_audio_and_data_formats(tmp_path):
    for name in ["A.WAV", "note.webm", "c.ogg", "d.m4a", "f.npy", "g.parquet", "h.zip", "k.tgz", "j.pkl"]:
        d = tmp_path / name.replace(".", "_")
        d.mkdir()
        r = run_on(d, {name: "x"})
        assert r.returncode == 1, name


def test_blocks_rename_into_data(tmp_path):
    run_on(tmp_path, {"note.txt": "x"})
    subprocess.run(["git", "commit", "-qm", "x", "--no-verify"], cwd=tmp_path, check=True,
                   env={"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t", "PATH": "/usr/bin:/bin"})
    (tmp_path / "data").mkdir()
    subprocess.run(["git", "mv", "-f", "note.txt", "data/clip.txt"], cwd=tmp_path, check=True)
    r = subprocess.run([sys.executable, str(SCRIPT), "--staged"], cwd=tmp_path, capture_output=True, text=True)
    assert r.returncode == 1 and "data/clip.txt" in r.stderr


def test_blocks_hansard_pdf(tmp_path):
    r = run_on(tmp_path, {"hansard/18th November, 2026.pdf": "%PDF-1.4"})
    assert r.returncode == 1 and "hansard/18th November, 2026.pdf" in r.stderr


def test_allows_report_pdf(tmp_path):
    r = run_on(tmp_path, {"report/final.pdf": "%PDF-1.4"})
    assert r.returncode == 0, r.stderr


def test_blocks_corpus_csv(tmp_path):
    r = run_on(tmp_path, {"scratch/africa.csv": "ID,date,speaker,text\n"})
    assert r.returncode == 1 and "africa.csv" in r.stderr


def test_allows_sample_csv(tmp_path):
    r = run_on(tmp_path, {"samples/utterances_sample.csv": "utt_id,text\n" + "x,y\n" * 500})
    assert r.returncode == 0, r.stderr


def test_report_exception_is_pdf_only(tmp_path):
    for name in ["report/.env", "report/w.pt", "report/clip.wav"]:
        d = tmp_path / name.replace("/", "_").replace(".", "_")
        d.mkdir()
        r = run_on(d, {name: "x"})
        assert r.returncode == 1, name


def test_allows_code_under_pipeline_data(tmp_path):
    r = run_on(tmp_path, {"pipeline/data/link.py": "print('hi')\n"})
    assert r.returncode == 0, r.stderr


def test_blocks_env_variants_and_more_keys(tmp_path):
    keys = {
        ".env.local": "X=1\n",
        "a.md": "AIza" + "B" * 35 + "\n",
        "b.md": "sk-proj-" + "a1_-" * 10 + "\n",
        "c.md": "gsk_" + "a" * 44 + "\n",
        "d.md": "ghp_" + "a" * 36 + "\n",
    }
    for name, text in keys.items():
        d = tmp_path / name.replace(".", "_")
        d.mkdir()
        r = run_on(d, {name: text})
        assert r.returncode == 1, name


def test_allows_env_example(tmp_path):
    r = run_on(tmp_path, {".env.example": "HF_TOKEN=\n"})
    assert r.returncode == 0, r.stderr


def test_size_uses_bytes_not_decoded_text(tmp_path):
    p = tmp_path / "fig.png"
    p.write_bytes(bytes(range(128, 256)) * (3 * 1024 * 1024 // 128))  # 3 MB of non-UTF-8 bytes
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    subprocess.run(["git", "add", "fig.png"], cwd=tmp_path, check=True)
    r = subprocess.run([sys.executable, str(SCRIPT), "--staged"], cwd=tmp_path, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def test_non_ascii_pdf_name_is_blocked_clearly(tmp_path):
    r = run_on(tmp_path, {"Hansard – 18 Nov.pdf": "%PDF"})
    assert r.returncode == 1 and "Hansard – 18 Nov.pdf" in r.stderr and "Traceback" not in r.stderr


def test_report_pdf_only_at_top_level(tmp_path):
    r = run_on(tmp_path, {"report/figures/hansard-2026-11-18.pdf": "%PDF"})
    assert r.returncode == 1
