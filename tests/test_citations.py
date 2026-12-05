"""Citation check for the manuscripts. Run: python tests/test_citations.py

1. Every \\cite key in each manuscript (paper/v2, and paper/mathematics when present) exists in
   that manuscript's bibliography files.
2. Every cited bib entry is traceable to a verified source: an entry in related_work_log.md
   (matched by DOI, else by normalised title), or, for the two datasets verified outside the
   log, DATASETS.md.
3. No cited entry's source carries a [VERIFY] tag without a "Resolved" note after it.
4. No refs.bib entry itself contains [VERIFY], which would print in the references.
Exits non-zero and lists every failure.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# each manuscript folder with the bibliography files it uses (the Mathematics version adds a
# few statistical references to the shared list)
PAPERS = {ROOT / "paper" / "v2": ["refs.bib"],
          ROOT / "paper" / "mathematics": ["../v2/refs.bib", "refs_extra.bib"],
          ROOT / "paper" / "q1": ["../v2/refs.bib", "../mathematics/refs_extra.bib"],
          ROOT / "paper" / "springer": ["../v2/refs.bib", "../mathematics/refs_extra.bib"],
          ROOT / "paper" / "bbbd": ["refs.bib"]}
OUTSIDE_LOG = {"cao2019": "10.1038/s41597-019-0027-4", "hinss2021zenodo": "5055046"}


def norm(text):
    return re.sub(r"[^a-z0-9]", "", re.sub(r"\\['\"`^~]|[{}]", "", text.lower()))


def bib_entries(paper, files):
    text = "\n".join((paper / f).read_text(encoding="utf-8") for f in files)
    entries = {}
    for block in re.split(r"\n(?=@)", text):
        m = re.match(r"@\w+\{(\w+),", block.strip())
        if m:
            field = lambda k: (re.search(rf"\b{k}\s*=\s*\{{(.+?)\}},?\s*\n", block, re.S) or [None, ""])[1]
            entries[m.group(1)] = {"title": field("title"), "doi": field("doi"), "note": field("note"), "raw": block}
    return entries


def log_paragraphs():
    text = (ROOT / "related_work_log.md").read_text(encoding="utf-8")
    return [p for p in re.split(r"\n\s*\n", text) if p.lstrip().startswith("**")]


def cited_keys(paper):
    keys = set()
    for tex in paper.rglob("*.tex"):
        for group in re.findall(r"\\cite[tp]?\*?(?:\[[^\]]*\])*\{([^}]*)\}", tex.read_text(encoding="utf-8")):
            keys.update(k.strip() for k in group.split(","))
    return keys


def unresolved_verify(paragraph):
    tags = [m.start() for m in re.finditer(r"\[VERIFY", paragraph)]
    return bool(tags) and "Resolved" not in paragraph[tags[-1]:]


def main():
    paras, failures, checked = log_paragraphs(), [], 0
    datasets = (ROOT / "DATASETS.md").read_text(encoding="utf-8")
    for paper, files in PAPERS.items():
        if paper.exists():
            checked += check(paper, files, paras, datasets, failures)
    print(f"{checked} cited keys checked")
    if failures:
        print("FAIL\n" + "\n".join(failures))
        sys.exit(1)
    print("all citations trace to a verified source")


def check(paper, files, paras, datasets, failures):
    bib, keys = bib_entries(paper, files), cited_keys(paper)
    where = paper.relative_to(ROOT).as_posix()
    for key in sorted(keys):
        if key not in bib:
            failures.append(f"{where}: {key}: cited but not in its bibliography")
            continue
        entry = bib[key]
        if "VERIFY" in entry["raw"]:
            failures.append(f"{key}: refs.bib entry contains [VERIFY]")
        if key in OUTSIDE_LOG:
            if OUTSIDE_LOG[key] not in datasets:
                failures.append(f"{key}: expected in DATASETS.md, not found")
            continue
        doi = entry["doi"].lower()
        title = norm(entry["title"])[:40]
        match = [p for p in paras if (doi and doi in p.lower()) or (title and title in norm(p))]
        if not match:
            failures.append(f"{key}: no matching entry in related_work_log.md")
        elif all(unresolved_verify(p) for p in match):
            failures.append(f"{key}: log entry carries an unresolved [VERIFY]")
    for key in sorted(set(bib) - keys):
        print(f"note: {where}: {key} is in the bibliography but not cited")
    return len(keys)


if __name__ == "__main__":
    main()
