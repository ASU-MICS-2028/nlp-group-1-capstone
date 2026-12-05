import io
import urllib.error

from pipeline.data import download_corpus as dc

DATA = bytes(range(256)) * 10  # 2,560 bytes


def fake_server(fail_first: int):
    calls = {"n": 0}

    def urlopen(req, timeout=None):
        calls["n"] += 1
        if calls["n"] <= fail_first:
            raise urllib.error.HTTPError(req.full_url, 502, "Bad Gateway", {}, None)
        start, end = (int(x) for x in req.get_header("Range").removeprefix("bytes=").split("-"))
        if start >= len(DATA):
            raise urllib.error.HTTPError(req.full_url, 416, "Range Not Satisfiable", {}, None)
        return io.BytesIO(DATA[start:end + 1])

    return urlopen, calls


def test_downloads_in_pieces_and_retries(tmp_path, monkeypatch):
    urlopen, calls = fake_server(fail_first=2)
    monkeypatch.setattr(dc.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(dc.time, "sleep", lambda s: None)
    out = tmp_path / "africa.csv"
    dc.download(out, chunk=1000)
    assert out.read_bytes() == DATA
    assert not out.with_suffix(".part").exists()
