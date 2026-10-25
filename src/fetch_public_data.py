"""Download public datasets with checksum verification.

Each file is written to a .part path and renamed only after its MD5 matches the value
published by the host, so an interrupted run never leaves a file that looks complete. Files
already present with a matching checksum are skipped, so the script can be rerun to resume.
A manifest of name, size and MD5 is written next to the data.

    python src/fetch_public_data.py cao2019
    python src/fetch_public_data.py cogbci
    python src/fetch_public_data.py pbci2021
"""

import hashlib
import json
import shutil
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = {
    # Cao et al. 2019, Scientific Data 6:19, CC BY 4.0
    "cao2019": ("figshare", "6427334", ROOT / "Datasets" / "Cao2019"),
    # Hinss et al. 2023, Scientific Data 10:85, CC BY 4.0, version 3
    "cogbci": ("zenodo", "6923638", ROOT / "Datasets" / "COG-BCI"),
    # Neuroergonomics 2021 passive-BCI competition, Zenodo version 2, CC BY-SA 4.0
    "pbci2021": ("zenodo", "5055046", ROOT / "Datasets" / "pBCI2021"),
}


def list_files(host, record):
    if host == "figshare":
        url = f"https://api.figshare.com/v2/articles/{record}/files?page_size=1000"
        files = json.load(urllib.request.urlopen(url))
        return [(f["name"], f["download_url"], f["size"], f["computed_md5"]) for f in files]
    url = f"https://zenodo.org/api/records/{record}"
    files = json.load(urllib.request.urlopen(url))["files"]
    return [(f["key"], f["links"]["self"], f["size"], f["checksum"].removeprefix("md5:"))
            for f in files]


def md5_of(path):
    digest = hashlib.md5()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download(url, path, attempts=5):
    # figshare redirects to short-lived signed storage URLs that intermittently answer 403,
    # so a failed attempt is retried from scratch rather than treated as fatal
    for attempt in range(1, attempts + 1):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "fetch_public_data"})
            with urllib.request.urlopen(request, timeout=120) as resp, open(path, "wb") as out:
                shutil.copyfileobj(resp, out, 1 << 20)
            return
        except (urllib.error.URLError, TimeoutError, ConnectionError) as err:
            print(f"retry   attempt {attempt} failed: {err}", flush=True)
            if attempt == attempts:
                raise
            time.sleep(30 * attempt)


def fetch(name):
    host, record, out_dir = SOURCES[name]
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest = []
    for fname, url, size, md5 in sorted(list_files(host, record), key=lambda f: f[2]):
        target = out_dir / fname
        if target.exists() and target.stat().st_size == size and md5_of(target) == md5:
            print(f"ok      {fname}", flush=True)
        else:
            part = target.with_name(target.name + ".part")
            print(f"get     {fname} ({size / 1e6:.0f} MB)", flush=True)
            download(url, part)
            got = md5_of(part)
            if got != md5:
                part.unlink()
                raise RuntimeError(f"{fname}: md5 {got} does not match published {md5}")
            part.replace(target)
        manifest.append({"file": fname, "bytes": size, "md5": md5})
        tmp = out_dir / "MANIFEST.json.part"
        tmp.write_text(json.dumps({"source": f"{host}:{record}", "files": manifest}, indent=1))
        tmp.replace(out_dir / "MANIFEST.json")
    print("done", flush=True)


def extract_pbci():
    """Sessions 1-2 MATB condition files and the preprocessed resting state of pBCI 2021, the
    members the analysis reads (session 3 carries no labels)."""
    import re
    import zipfile
    src = SOURCES["pbci2021"][2]
    pattern = re.compile(r"sess[12]_(MATB\w+|RS)\.set$")
    for z in sorted(src.glob("P*.zip")):
        with zipfile.ZipFile(z) as zf:
            for member in zf.namelist():
                if pattern.search(member):
                    zf.extract(member, src / "extracted")
    print("extracted to", src / "extracted", flush=True)


if __name__ == "__main__":
    extract_pbci() if sys.argv[1] == "extract-pbci" else fetch(sys.argv[1])
