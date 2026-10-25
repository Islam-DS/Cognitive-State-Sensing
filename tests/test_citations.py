"""Citation check for the manuscript draft. Run: python tests/test_citations.py

1. Every \\cite key in paper/v2 exists in paper/v2/refs.bib.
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
PAPER = ROOT / "paper" / "v2"
OUTSIDE_LOG = {"cao2019": "10.1038/s41597-019-0027-4", "hinss2021zenodo": "5055046"}


def norm(text):
    return re.sub(r"[^a-z0-9]", "", re.sub(r"\\['\"`^~]|[{}]", "", text.lower()))


def bib_entries():
    text = (PAPER / "refs.bib").read_text(encoding="utf-8")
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


def cited_keys():
    keys = set()
    for tex in PAPER.rglob("*.tex"):
        for group in re.findall(r"\\cite[tp]?\*?(?:\[[^\]]*\])*\{([^}]*)\}", tex.read_text(encoding="utf-8")):
            keys.update(k.strip() for k in group.split(","))
    return keys


def unresolved_verify(paragraph):
    tags = [m.start() for m in re.finditer(r"\[VERIFY", paragraph)]
    return bool(tags) and "Resolved" not in paragraph[tags[-1]:]


def main():
    bib, paras, failures = bib_entries(), log_paragraphs(), []
    datasets = (ROOT / "DATASETS.md").read_text(encoding="utf-8")
    keys = cited_keys()
    for key in sorted(keys):
        if key not in bib:
            failures.append(f"{key}: cited but not in refs.bib")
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
        print(f"note: {key} is in refs.bib but not cited")
    print(f"{len(keys)} cited keys checked")
    if failures:
        print("FAIL\n" + "\n".join(failures))
        sys.exit(1)
    print("all citations trace to a verified source")


if __name__ == "__main__":
    main()
