"""Builds the anonymised supplementary archive for the TMLR submission (paper/tmlr/supplementary.zip).

The archive holds what reproduce.sh needs, the preregistration and logs, every result file, and a
list of the repository's commits without author fields. Author-identifying strings are redacted,
and the build fails if any survive.
"""
import re
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).with_name("supplementary.zip")

FILES = ["PREREG.md", "DEVIATIONS.md", "CLAIMS.md", "DATASETS.md", "AUDIT.md", "DELTA_LOG.md", "RESULTS_LOG.md",
         "related_work_log.md", "reproduce.sh", "requirements.txt", "docs/project_plan.md",
         "docs/dataset_audit.md", "docs/decisions.md",
         "docs/reproduction_2026-10-23.log", "paper/journal_neutral_style.sty", "paper/v2/main.tex",
         "paper/v2/numbers.tex", "paper/v2/refs.bib", "paper/tmlr/main.tex", "paper/tmlr/tmlr.sty",
         "paper/tmlr/tmlr.bst"]
DIRS = ["src", "experiments", "tests", "results", "paper/v2/sections", "paper/v2/tables", "paper/v2/figures",
        "paper/tmlr/sections", "paper/q1/sections", "paper/mathematics/figures", "paper/mathematics/tables"]
MATH = ["paper/mathematics/numbers_extra.tex", "paper/mathematics/refs_extra.bib"]

REDACT = [(re.compile(r"\\author\{.*\}"), r"\\author{Anonymous}"),
          (re.compile(r"Md\.?\\? Mahbubul Islam"), "[author, redacted for review]"),
          (re.compile(r"[\w.\\]+@[\w.]*kaznu\.kz"), "[email redacted]"),
          (re.compile(r"0009-0009-1910-1980"), "[ORCID redacted]"),
          (re.compile(r"Al-Farabi Kazakh National University"), "[affiliation redacted]")]
IDENTITY = re.compile(r"(?i)mahbub|islam\b|kaznu|farabi|kazakh|1910-1980|mehedi")

README = """Supplementary material: anonymised code, preregistration and results

Contents
  PREREG.md, DEVIATIONS.md, CLAIMS.md   preregistration with addenda; logged deviations; claim-to-file map
  src/, experiments/, tests/            analysis code and checks
  results/                              every result file; results/MANIFEST.json holds their SHA-256
  paper/tmlr/main.tex                   the submitted manuscript; it reads its sections from paper/q1/sections,
                                        its macros, tables and figures from paper/mathematics and paper/v2
  paper/v2/                             shared sources; tables, figures and numbers.tex are generated
  results/paper_master_summary.csv      the full per-protocol table cited in the caption of Figure 6
                                        (also typeset as paper/v2/tables/master_summary.tex)
  reproduce.sh                          regenerates all results, tables, figures and quoted numbers
  docs/reproduction_2026-10-23.log      log of a full reproduction from raw data (46 of 46 outputs bit for bit)
  commit_log.txt                        the repository's commits (hash, date, message) and tags, without author fields

Reproduction
  ./reproduce.sh --outputs   rebuilds tables, figures and number macros from results/ and checks them (minutes)
  ./reproduce.sh             full re-run from raw data (several hours on a laptop CPU)
  Python 3.14.0 with requirements.txt. Cao 2019, pBCI 2021 and COG-BCI are fetched and checksum-verified by
  src/fetch_public_data.py; SEED-VIG, STEW and CL-Drive are placed under Datasets/ as in docs/dataset_audit.md.

Anonymisation
  Author names, e-mail, ORCID and affiliation are replaced by bracketed placeholders, including the sign-off
  line of PREREG.md; no other text is changed. The git history itself is withheld because commits carry the author's name;
  commit_log.txt lists every commit and tag so the anchors cited in the paper (5bf8c6b, 6455147,
  pipeline-frozen-v1) can be located.
"""


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout


def members():
    for name in FILES + MATH:
        yield ROOT / name
    for d in DIRS:
        for p in sorted((ROOT / d).rglob("*")):
            # the named journal statements are replaced by paper/tmlr/sections/statements_anonymous.tex
            if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".lock" and p != ROOT / "paper/q1/sections/statements.tex":
                yield p


def main():
    log = git("log", "--format=%h %ad %s", "--date=iso-strict")
    tags = git("show-ref", "--tags", "--abbrev")
    entries = {"README.md": README, "commit_log.txt": "Commits, newest first\n" + log + "\nTags\n" + tags}
    leaks = []
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in members():
            arc = path.relative_to(ROOT).as_posix()
            data = path.read_bytes()
            if path.suffix.lower() in {".pdf", ".png"}:
                zf.writestr(arc, data)
                continue
            text = data.decode("utf-8")
            for pattern, repl in REDACT:
                text = pattern.sub(repl, text)
            if IDENTITY.search(text):
                leaks.append(arc)
            zf.writestr(arc, text.encode("utf-8"))
        for arc, text in entries.items():
            if IDENTITY.search(text):
                leaks.append(arc)
            zf.writestr(arc, text)
    if leaks:
        OUT.unlink()
        raise SystemExit("identifying text survives in: " + ", ".join(leaks))
    print(f"wrote {OUT} ({OUT.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
