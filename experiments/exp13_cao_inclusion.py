"""PREREG.md Addendum A.2: apply section 4's inclusion rule to the Cao reaction-time labels.

Writes only which subjects are eligible and how many. Per-class counts are computed in memory
to apply the rule and are neither printed nor stored, so no class balance is seen before
modelling. No EEG sample is read.
"""

import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src import cao_data as cd, results_io as rio  # noqa: E402

MIN_PER_CLASS_SUBJECT = 10
MIN_PER_CLASS_DAY = 1


def main():
    per_day = defaultdict(lambda: [0, 0])  # (subject, day) -> [alert, drowsy]
    for rec in cd.list_recordings():
        labelled = cd.recording_labels(rec)
        key = cd.subject_and_day(rec)
        per_day[key][0] += int((labelled["label"] == cd.ALERT).sum())
        per_day[key][1] += int((labelled["label"] == cd.DROWSY).sum())

    per_subject = defaultdict(lambda: [0, 0])
    days_with_both = defaultdict(int)
    for (subject, _), (a, d) in per_day.items():
        per_subject[subject][0] += a
        per_subject[subject][1] += d
        days_with_both[subject] += a >= MIN_PER_CLASS_DAY and d >= MIN_PER_CLASS_DAY

    primary = sorted(s for s, (a, d) in per_subject.items()
                     if a >= MIN_PER_CLASS_SUBJECT and d >= MIN_PER_CLASS_SUBJECT)
    day_disjoint = sorted(s for s in primary if days_with_both[s] >= 2)
    out = {"n_subjects_total": len(per_subject), "n_primary": len(primary),
           "primary_subjects": primary, "n_day_disjoint": len(day_disjoint),
           "day_disjoint_subjects": day_disjoint}
    rio.write_json(ROOT / "results" / "cao_inclusion.json", out)
    print(out)


if __name__ == "__main__":
    main()
