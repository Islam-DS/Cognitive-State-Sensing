# TMLR submission: what to upload and what to enter

Submit at https://openreview.net/group?id=TMLR (Submit button). Field names may differ slightly on the live form.
The earlier case-study version, never submitted, is kept in `v1_casestudy/`.

## Files

- **PDF:** `paper/tmlr/main.pdf`. It is anonymous ("Anonymous authors"), and its PDF metadata carry no author.
  - Build: `pdflatex main`, `bibtex main`, then `pdflatex main` twice, run inside `paper/tmlr`.
  - The sections are read from `paper/q1/sections`. Only the statements file is local (`sections/statements_anonymous.tex`).
- **Supplementary material:** `paper/tmlr/supplementary.zip` (about 12 MB; the limit is 100 MB).
  - Rebuild it with `python paper/tmlr/make_supplement.py`. The build stops if any identifying text survives.
  - Unzipped in an empty folder, `./reproduce.sh --outputs` reproduces all 21 tracked outputs bit for bit (checked 2026-11-22).

## Form fields

**Title**
When Pooled Evaluation Hides a Loss: Method-by-Protocol Interactions in Machine-Learning Evaluation, with a Preregistered Study of Euclidean Alignment in EEG Decoding

**Abstract** (plain text with inline LaTeX, 246 words)
Machine-learning models of physiological signals are often scored with cross-validation that pools correlated records from each person, while methods meant to help models generalise to new people are judged under one protocol at a time. Whether a method's benefit survives subject-disjoint evaluation is a question about the interaction between method and protocol, and it is rarely tested as one. We define the interaction contrast $\theta$, the change a method makes to the gap between pooled and subject-disjoint accuracy, and show that it equals the method's subject-disjoint effect minus its pooled effect, so its sign alone does not reveal which protocol moved. Building on classical results for pooled error terms, we show that a random-intercept mixed model returns the paired estimate exactly but that its interval is conservative or anti-conservative according to one variance ratio $\rho$, with closed-form limiting coverage and power. In all 25 dataset-method pairs from 6 EEG datasets (STEW under two labellings), $\rho$ lay on the conservative side, where the mixed model loses power. A simulation built from real data checks a preregistered decision rule (spurious widening in 2.9% of null replications at $n = 17$). In the preregistered application, Euclidean alignment before a band-power decoder widened the gap by 0.090 (95% CI 0.066 to 0.116) in 17 drivers: subject-disjoint balanced accuracy fell from .765 to .690 while pooled accuracy did not change. The loss recurred with logistic regression on the same features but not with a tangent-space decoder or EEGNet. A pooled-only evaluation would have missed it.

**Submission length**
Regular submission (12 pages or fewer of main content). The main text ends on page 12. The Broader Impact Statement, references and appendix follow.

**Keywords**
evaluation methodology; cross-validation; data leakage; subject-independent evaluation; interaction contrast; linear mixed model; sphericity; preregistration; Euclidean alignment; EEG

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
2. Open `main.pdf` once and check:
   - page 1, and pages 12 to 13;
   - that there is no name, e-mail or repository link anywhere.
3. While the paper is under review:
   - do not post a named version anywhere;
   - do not link to the GitHub repository from the submission;
   - do not submit it to any other journal.
4. The editor list above was copied from the board page for the earlier version. Check that each editor is still listed.
5. On acceptance:
   - switch to `\usepackage[accepted]{tmlr}`;
   - set `\month`, `\year` and `\openreview` in `main.tex`;
   - replace the supplementary sentence in the availability statement with the public repository URL.
