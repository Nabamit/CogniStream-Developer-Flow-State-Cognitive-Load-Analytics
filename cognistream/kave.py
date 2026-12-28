"""Source 1: KaVE, real coding activity recorded in Visual Studio (TU Darmstadt).

The full archive is 3 GB, but it holds one zip file per developer. The server allows
partial reads, so we fetch only the files we need: at most 100 MB.

PRIVACY: raw events can contain file paths and user names. They are read in memory,
and only times, event types and success flags are kept. Raw logs are never saved.
Terms of use (https://www.kave.cc/datasets): scientific purposes only, and no attempt
to identify the developers.
"""
import io
import json
import random
import re
import struct
import urllib.request
import zipfile
import zlib
from concurrent.futures import ThreadPoolExecutor

import polars as pl

from . import config

URL = "https://www.st.informatik.tu-darmstadt.de/artifacts/kave/Events-170301-2.zip"
TIME = re.compile(rb'"TriggeredAt":\s*"([^"]+)"')
DURATION = re.compile(rb'"Duration":\s*"([^"]+)"')
SCHEMA = {"developer": pl.String, "time_text": pl.String, "duration_text": pl.String,
          "event_type": pl.String, "detail": pl.String}


class RemoteFile(io.RawIOBase):
    """Lets zipfile read a file on a web server, piece by piece."""

    def __init__(self, url: str):
        self.url, self.position = url, 0
        with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=60) as r:
            self.size = int(r.headers["Content-Length"])

    def seekable(self):
        return True

    def tell(self):
        return self.position

    def seek(self, offset, whence=0):
        self.position = offset + {0: 0, 1: self.position, 2: self.size}[whence]
        return self.position

    def read(self, count=-1):
        end = self.size if count < 0 else min(self.size, self.position + count)
        if end <= self.position:
            return b""
        data = fetch_range(self.url, self.position, end)
        self.position = end
        return data


def fetch_range(url: str, start: int, end: int) -> bytes:
    request = urllib.request.Request(url, headers={"Range": f"bytes={start}-{end - 1}"})
    with urllib.request.urlopen(request, timeout=120) as response:
        if response.status != 206:  # never download the whole archive by accident
            raise RuntimeError("The KaVE server no longer supports partial reads")
        return response.read()


def choose_files(files: list[zipfile.ZipInfo]) -> list[zipfile.ZipInfo]:
    """A random sample with a fixed seed, so nobody can pick convenient developers."""
    low, high = config.KAVE_FILE_MB
    usable = sorted((f for f in files if low * 1e6 <= f.compress_size <= high * 1e6), key=lambda f: f.filename)
    random.Random(config.SEED).shuffle(usable)
    chosen, total = [], 0
    for f in usable:
        if total + f.compress_size <= config.KAVE_BUDGET_MB * 1e6:
            chosen.append(f)
            total += f.compress_size
    return chosen


def fetch_member(info: zipfile.ZipInfo) -> bytes:
    """Fetch one developer's zip out of the big remote zip, and check it is intact."""
    head = fetch_range(URL, info.header_offset, info.header_offset + 30)
    start = info.header_offset + 30 + sum(struct.unpack("<HH", head[26:30]))
    data = fetch_range(URL, start, start + info.compress_size)
    if info.compress_type == zipfile.ZIP_DEFLATED:
        data = zlib.decompress(data, -15)
    if zlib.crc32(data) != info.CRC:
        raise RuntimeError("A KaVE file arrived damaged. Run the pipeline again.")
    return data


def read_event(raw: bytes) -> tuple[str, str, str, str] | None:
    """Keep only (time, duration, type, detail). Everything else is dropped here."""
    kind = raw[:200].split(b",", 1)[0].rsplit(b".", 1)[-1].decode("ascii", "replace")
    times = TIME.findall(raw[-1500:]) or TIME.findall(raw)
    if not times:
        return None
    durations = DURATION.findall(raw[-1500:])
    detail = ""
    if kind == "WindowEvent":
        event = json.loads(raw)
        if str(event.get("Window", "")).startswith("0Win:main"):
            detail = f"main:{event.get('Action')}"
    elif kind == "BuildEvent":
        targets = json.loads(raw).get("Targets") or []
        if targets:
            detail = "ok" if all(t.get("Successful") for t in targets) else "failed"
    elif kind == "TestRunEvent":
        event = json.loads(raw)
        detail = ",".join(sorted({str(t.get("Result")) for t in event.get("Tests") or []}))
    elif kind == "DebuggerEvent":
        detail = str(json.loads(raw).get("Mode"))
    return times[-1].decode(), durations[-1].decode() if durations else "", kind, detail


def read_developer(archive: bytes, name: str) -> pl.DataFrame:
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        rows = [read_event(z.read(entry)) for entry in z.infolist()]
    return pl.DataFrame([(name, *r) for r in rows if r], orient="row", schema=SCHEMA)


def folder():
    return config.DATA_DIR / "raw" / "kave"


def extract_kave() -> int:
    """Fetch the sample once. Later runs use the saved copy and need no internet."""
    done = folder() / "sample.json"
    if not done.exists():
        folder().mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(RemoteFile(URL)) as archive:
            files = [f for f in archive.infolist() if f.file_size]
        chosen = choose_files(files)
        with ThreadPoolExecutor(3) as pool:
            for number, (info, data) in enumerate(zip(chosen, pool.map(fetch_member, chosen)), 1):
                name = f"Developer {number:02d}"
                frame = read_developer(data, name)
                frame.write_parquet(folder() / f"{number:02d}.parquet")
                print(f"     {name}: {len(frame):,} events ({number} of {len(chosen)})", flush=True)
        done.write_text(json.dumps({"developers": len(chosen), "available": len(files),
                                    "megabytes": round(sum(f.compress_size for f in chosen) / 1e6)}))
    return sum(pl.scan_parquet(p).select(pl.len()).collect().item() for p in folder().glob("*.parquet"))
