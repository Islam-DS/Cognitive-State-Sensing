# TMLR submission: what to upload and what to enter

Submit at https://openreview.net/group?id=TMLR (Submit button). Field names may differ slightly on the live form.

## Files

- **PDF:** `paper/tmlr/main.pdf`. It is anonymous ("Anonymous authors"), and its PDF metadata carry no author.
- **Supplementary material:** `paper/tmlr/supplementary.zip` (about 12 MB; the limit is 100 MB).
  - Rebuild it with `python paper/tmlr/make_supplement.py`. The build stops if any identifying text survives.
  - Unzipped in an empty folder, `./reproduce.sh --outputs` reproduces all 14 tracked outputs bit for bit.

## Form fields

**Title**
When Pooled Evaluation Hides a Loss: A Preregistered Case Study of Euclidean Alignment in EEG Vigilance and Workload Decoding

**Abstract** (plain text, 198 words)
EEG decoders of vigilance and workload are often scored with pooled splits that put each test person's data in training. Subject-alignment methods, meant to help decoders generalise to new people, are rarely judged under both protocols. In a preregistered protocol ladder, we evaluated a band-power gradient-boosted decoder with and without Euclidean alignment (EA), fitted transductively on unlabelled epochs, on band-passed EEG without artefact rejection. On a sustained-attention driving dataset (17 of 27 drivers, by a pre-declared inclusion rule), EA widened the pooled-minus-subject-disjoint gap by 0.090 (95% CI 0.066 to 0.116), contrary to prediction. Post hoc, accuracy on unseen subjects fell from .765 to .690 while pooled accuracy barely moved, so a pooled-only evaluation would have missed the loss. The widening persisted under three changes to the alignment reference, including a never-scored five-minute prefix that a deployed system could collect; it was smallest, 0.054, without high-variance epochs. Related workload data, partly sharing participants with an earlier release, showed a widening (0.086, CI 0.055 to 0.117; unadjusted) by another route, a pooled rise on block-design data. Three previously analysed datasets gave mixed results. The findings concern this pipeline; alignment effects should be reported per protocol, and no mechanism is claimed.

**Submission length**
Regular submission (12 pages or fewer of main content). The main text ends on page 12, with no appendix.

**Keywords**
EEG; evaluation methodology; data leakage; subject-independent evaluation; Euclidean alignment; domain adaptation; preregistration; reproducibility; vigilance; mental workload

**Recommended action editors**
Taken from the TMLR editorial board page, with each editor's listed expertise. Check each against your own conflicts before choosing.
- Olawale Elijah Salaudeen (Microsoft): distribution shifts, benchmarking, validity
- Bertrand Thirion: neuroscience, brain imaging, high-dimensional statistical inference
- Rémi Flamary (École Polytechnique): domain adaptation
- Sergey Plis (Georgia State University): deep learning, neuroimaging, signal processing
- Arto Klami (University of Helsinki): computational neuroscience, MEG
- Krikamol Muandet (CISPA): domain adaptation and generalisation

**Human subjects / IRB**
No new data were collected. The study analyses publicly released, de-identified EEG datasets, each collected under the ethical approval reported in its source publication. For COG-BCI and the 2021 passive-BCI competition data, this is the University of Toulouse ethics committee (CER 2021-342).

**Funding**
This research received no external funding.

**Competing interests**
The author declares no competing interests.

**Previous publication / preprint**
None. The work has not been published, posted as a preprint, or submitted elsewhere.

## Before you press submit

1. Your OpenReview profile must be complete, with your affiliation, publication history and conflicts. The profile is not shown to reviewers.
2. Open `main.pdf` once and check page 1 and pages 12 to 13: no name, no e-mail, no repository link.
3. Do not post a named version anywhere while the paper is under review, and do not link to the GitHub repository from the submission.
4. On acceptance:
   - switch to `\usepackage[accepted]{tmlr}`;
   - set `\month`, `\year` and `\openreview` in `main.tex`;
   - replace the supplementary sentence in the availability statement with the public repository URL.
