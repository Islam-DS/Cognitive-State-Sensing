"""Number-consistency check for the manuscript. Run: python tests/check_numbers.py

The prose quotes results only through macros in paper/v2/numbers.tex, and the tables are
generated files. The check fails if:
1. numbers.tex differs from what experiments/exp21_paper_numbers.py generates from the
   current results files;
2. any of the five generated tables differs from what experiments/exp19_paper_tables.py generates,
   or the Mathematics version's macros or simulation table differ from exp30's output;
3. any literal decimal number or percentage remains in the prose, other than the design
   constants listed below, each with its source.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))

import exp19_paper_tables as tables  # noqa: E402
import exp21_paper_numbers as numbers  # noqa: E402
import exp30_mathematics_outputs as extra  # noqa: E402

PAPER = ROOT / "paper" / "v2"
CONSTANTS = {  # literal values allowed in prose: design constants, not results
    "0.04": "equivalence margin (PREREG section 2)", "0.03": "RQ2 margin (PREREG section 8)",
    "0.5": "PERCLOS threshold (PREREG section 4)", ".5": "binary chance level",
    ".333": "three-class chance level", ".95": "ceiling threshold (Addendum B)",
    "0.25": "S3 bound (PREREG section 8)", "1.5": "Cui et al. alert multiplier",
    "2.5": "Cui et al. drowsy multiplier", "0.061": "planning SD (PREREG section 2)",
    "0.72": "power at n = 17 (Addendum A.2)", "0.44": "power at n = 17 (Addendum A.2)",
    "0.8": "figure width", ".0001": "resolution of a 10,000-flip permutation test",
    "11.25": "MNE default upper transition band at 45 Hz", "3.3": "MNE default FIR length factor",
    "1.65": "half the 3.3-s filter length",
    "0.6": "filter amplitude gain at 50 Hz (MNE design, computed)",
    "4.6": "table column width (cm)", "3.2": "table column width (cm)", "4.4": "table column width (cm)",
    "0.08": "Jeong audit README (accuracy gain from subject-mean centring)",
    # package versions named in the methods (requirements.txt)
    "3.14": "Python version", "1.13": "MNE version", "1.8": "scikit-learn version", "2.3": "NumPy and pandas versions",
    "1.16": "SciPy version", "0.14": "statsmodels version", "0.12": "pyRiemann version",
    "5.5": "software version named in the use-of-tools statement (Mathematics version)",
    "1.96": "standard normal 97.5% quantile (Mathematics version, Corollary 1)",
}
PERCENT_CONSTANTS = {"95": "CI level", "70": "Jeong audit README", "5": "alert-RT percentile",
                     "50": "Welch segment overlap (SciPy default)",
                     "90": "interval of two one-sided equivalence tests at the 5% level"}


def literal_failures():
    failures = []
    # the Mathematics and journal-neutral (q1) versions have their own prose but quotes the same macros
    sections = list((PAPER / "sections").glob("*.tex")) + list((ROOT / "paper" / "mathematics" / "sections").glob("*.tex")) + list((ROOT / "paper" / "q1" / "sections").glob("*.tex")) + list((ROOT / "paper" / "springer" / "sections").glob("*.tex"))
    for tex in sorted(sections):
        text = re.sub(r"(?<!\\)%.*", " ", tex.read_text(encoding="utf-8"))
        text = re.sub(r"\\(?:ref|label|cite[tp]?|texttt)\{[^}]*\}", " ", text)
        text = re.sub(r"DOI\s+\S+", " ", text)  # identifiers, not results
        for line_no, line in enumerate(text.splitlines(), 1):
            for m in re.finditer(r"(?<![\w.\\])(\d*\.\d+|\d+)(\\%)?", line):
                token, pct = m.group(1), bool(m.group(2))
                if pct:
                    if token not in PERCENT_CONSTANTS:
                        failures.append(f"{tex.name}:{line_no}: {token}% is a literal percentage")
                elif "." in token and token not in CONSTANTS:
                    failures.append(f"{tex.name}:{line_no}: {token} is a literal decimal")
    return failures


def generated_failures():
    failures = []
    if (PAPER / "numbers.tex").read_text(encoding="utf-8") != numbers.tex():
        failures.append("numbers.tex differs from what the results files generate")
    df = tables.master_rows()
    for fname, text in (("master_summary.tex", tables.master_tex(df)),
                        ("secondary_family.tex", tables.secondary_tex()),
                        ("replication.tex", tables.replication_tex()),
                        ("protocol_effects.tex", tables.protocol_effects_tex()),
                        ("section10.tex", tables.section10_tex())):
        if (PAPER / "tables" / fname).read_text(encoding="utf-8") != text:
            failures.append(f"tables/{fname} differs from what the results files generate")
    math = ROOT / "paper" / "mathematics"
    if (math / "numbers_extra.tex").read_text(encoding="utf-8") != extra.tex():
        failures.append("mathematics/numbers_extra.tex differs from what the results files generate")
    if (math / "tables" / "simulation.tex").read_text(encoding="utf-8") != extra.simulation_table():
        failures.append("mathematics/tables/simulation.tex differs from what the results files generate")
    return failures


def main():
    failures = generated_failures() + literal_failures()
    if failures:
        print("FAIL\n" + "\n".join(failures))
        sys.exit(1)
    print("numbers.tex and all tables match the results files; no literal result numbers in the prose")


if __name__ == "__main__":
    main()
