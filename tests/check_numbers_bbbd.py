"""Number-consistency check for paper/bbbd. Run: python tests/check_numbers_bbbd.py

Fails if paper/bbbd/numbers.tex differs from what experiments/exp42_bbbd_paper.py generates
from the current result files, or if a literal decimal remains in the prose outside figure
and column widths and the float settings.
"""

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAPER = ROOT / "paper" / "bbbd"

before = (PAPER / "numbers.tex").read_text(encoding="utf-8")
subprocess.run([sys.executable, str(ROOT / "experiments" / "exp42_bbbd_paper.py")], check=True)
failures = [] if (PAPER / "numbers.tex").read_text(encoding="utf-8") == before else ["numbers.tex was stale"]
prose = re.sub(r"[\d.]+\\linewidth|\\includegraphics\[[^\]]*\]|\\usepackage\[[^\]]*\]\{[^}]*\}|\\url\{[^}]*\}|\\renewcommand\{\\\w+fraction\}\{[\d.]+\}",
               "", "\n".join((PAPER / f).read_text(encoding="utf-8") for f in ("main.tex", "supplement.tex")))
ALLOWED = {"4.0": "CC BY licence version"}
failures += [f"literal number in prose: {m}" for m in re.findall(r"(?<![\w\\])\d*\.\d+", prose) if m not in ALLOWED]
print("FAIL\n" + "\n".join(failures) if failures else "numbers consistent, no literal decimals in prose")
sys.exit(1 if failures else 0)
