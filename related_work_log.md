# Related Work Log

A verified literature record supporting the project described in `docs/project_plan.md`. Every entry
below was checked against a primary source before being listed: an arXiv abstract page, a
publisher page, a Crossref/DOI resolution, or (for a handful of items) the author's own
institutional listing when the publisher page was paywalled. Entries that could not be
confirmed this way are marked `[VERIFY]` with a note on exactly what was tried and what is
still missing. Nothing here is a references.bib entry; formatting, cross-checking against
the manuscript's actual citation needs, and resolving duplicate coverage with
`paper/references.bib` is a separate, later step.

A paper that spans more than one of this project's categories is listed once, under the
category where it does the most work, with a note pointing to the other relevance.

## 1. Subject-dependent vs. subject-independent evaluation and data leakage

This is the project's core methodological claim and the largest category.

**Siddhad, G., Singh, A., Saini, R., & Roy, P. P. (2026). Modified TSception for Analyzing
Driver Drowsiness and Mental Workload from EEG.** *Neural Computing and Applications*, 38(10),
article 360. DOI: 10.1007/s00521-026-12086-z; also arXiv:2512.21747. Reports 83.46% on
SEED-VIG and 95.93%/95.35% on STEW under a stratified 70/15/15 split with five-fold
cross-validation: a subject-dependent protocol in both cases. This is the paper this
project's RQ1 directly answers against, and the number this project's honest arm is compared
to. Verification: confirmed directly against the arXiv abstract (title, authors, reported
accuracy) and against the Crossref DOI registry record for the journal article (volume,
issue, article number, publication date). Already in `paper/references.bib`.

**Brookshire, G., Kasper, J., Blauch, N. M., Wu, Y. C., Glatt, R., Merrill, D. A., Gerrol, S.,
Yoder, K. J., Quirk, C., & Lucero, C. (2024). Data Leakage in Deep Learning Studies of
Translational EEG.** *Frontiers in Neuroscience*, 18, article 1373515. DOI:
10.3389/fnins.2024.1373515; preprint medRxiv 2024.01.16.24301366, PMC11099244. Surveyed the
translational EEG deep-learning literature and found roughly 65% of studies use epoch- rather
than subject-based splitting, with only about 27% unambiguously leakage-free; their own
re-analysis of an Alzheimer's and a seizure dataset showed a model reaching 99.8% under
segment-based holdout fall to 53.0% (95% CI 43.1–64.8%, at chance) under subject-based
holdout. This is the single closest methodological precedent for this project's whole
design. Verification: confirmed against the full published text on frontiersin.org (title,
all ten authors, volume, article number, and the specific 99.8%/53.0% and 65%/27% figures
used in this project's own framing). Already in `paper/references.bib`.

**Lim, W. L., Sourina, O., & Wang, L. P. (2018). STEW: Simultaneous Task EEG Workload Data
Set.** *IEEE Transactions on Neural Systems and Rehabilitation Engineering*, 26(11),
2106–2114. The original STEW paper, included here rather than only as a dataset citation
because its own reported figure (69% accuracy for three workload levels, Cohen's kappa
0.46) is the project's evidence that even the dataset's originators got a modest number,
and that the 90%+ figures common in later work are a product of evaluation choices rather
than a property of the signal. Verification: confirmed against the primary PDF (IEEE Xplore
author copy): authors, venue, pages, and the classification methodology and accuracy figure.
Already in `paper/references.bib`.

**Cui, J., Lan, Z., Sourina, O., & Müller-Wittig, W. (2023). EEG-Based Cross-Subject Driver
Drowsiness Recognition with an Interpretable Convolutional Neural Network.** *IEEE
Transactions on Neural Networks and Learning Systems*, 34(10), 7921–7933. DOI:
10.1109/TNNLS.2022.3147208; also arXiv:2107.09507. True leave-one-subject-out evaluation on
a drowsiness dataset comparable to SEED-VIG, reaching 78.35% with some baselines as low as
53.40%: direct evidence that honest cross-subject evaluation on this kind of task lands well
below pooled-split numbers, independent of SEED-VIG specifically. Verification: confirmed
against the arXiv abstract and the Crossref DOI registry record (volume 34, issue 10, pp.
7921–7933, October 2023 issue date, distinct from the 2022 early-access year in the DOI
string). Already in `paper/references.bib`.

**Del Pup, F., Zanola, A., Tshimanga, L. F., Bertoldo, A., Finos, L., & Atzori, M. (2025).
The Role of Data Partitioning on the Performance of EEG-Based Deep Learning Models in
Supervised Cross-Subject Analysis: A Preliminary Study.** *Computers in Biology and
Medicine*, 196(Part A), article 110608. Also arXiv:2505.13021. Compared over 100,000 trained
models across five cross-validation settings, three tasks and four architectures and
concluded that nested leave-N-subjects-out is the partitioning scheme that most reliably
avoids the leakage this project studies, with non-nested schemes prone to leakage and biased
toward larger, overfitting models. This is the paper docs/project_plan.md names as the source for the
project's own nested-LNSO design. Verification: confirmed against the ScienceDirect record
(article S001048252500959X): title, all six authors, journal, volume, part, article number.
Journal DOI not independently resolved; the arXiv DOI (10.48550/arXiv.2505.13021) is the
confirmed identifier. Already in `paper/references.bib`.

**Saeb, S., Lonini, L., Jayaraman, A., Mohr, D. C., & Kording, K. P. (2017). The Need to
Approximate the Use-Case in Clinical Machine Learning.** *GigaScience*, 6(5), gix019. DOI:
10.1093/gigascience/gix019. Showed that assigning a subject's repeated records to both
training and test sets under ordinary record-wise cross-validation drastically underestimates
error in clinical prediction, because the classifier partly learns to recognize individuals
rather than the condition of interest; argued for subject-wise (leave-subject-out)
cross-validation whenever a dataset has repeated per-subject observations. This is the
foundational statement of the leakage mechanism this project applies to EEG specifically, from
outside the EEG literature. Verification: title, authors, journal, and DOI confirmed via
Crossref-indexed search result (ecosyste.ms papers record for 10.1093/gigascience/gix019);
full text not independently read, so the specific numeric findings above are reported from
secondary summaries rather than the primary PDF; marked accordingly. `[VERIFY: DOI and
authorship confirmed via indexed record; full-text figures not independently read]`. Resolved 2026-10-13 for citation in the manuscript: cited only for the paper's central claim, which its abstract states; no figure from it is cited.

**Rasmussen, N. R., Rizk, R., Wang, L., Singh, A., & Santosh, KC (2025, rev. 2026). Channel
Selected Stratified Nested Cross Validation for Clinically Relevant EEG Based Parkinson's
Disease Detection.** arXiv:2601.05276. Introduces a nested cross-validation framework with
patient-level stratification, multi-layered windowing, and inner-loop channel selection,
tested across three independent Parkinson's EEG datasets, explicitly built to prevent the
same patient-level data leakage this project addresses on SEED-VIG and STEW. Relevant as a
contemporaneous, independent application of the identical nested-partitioning logic to a
different EEG classification problem. Verification: confirmed directly against the arXiv
abstract page (title, all five authors, submission and revision dates, abstract content).

**Alve, S. R. (2026). Beyond Participant-Level Cross-Validation: Reliable Inference for
Longitudinal Machine Learning.** arXiv:2608.26205. Argues that participant-level outcomes in
longitudinal ML require specialized statistical handling (ordinary window-level inference
rejects the null in 70–80% of replicates even when no true effect exists) and proposes an
analysis-matched permutation test that keeps error rates correctly calibrated. Relevant to
this project's own statistics section (Wilcoxon signed-rank at the subject level, bootstrap
CIs) as independent support for treating the subject, not the epoch, as the unit of
inference. Verification: confirmed against the arXiv abstract page. Single-author preprint,
not yet peer-reviewed; treated as a supporting methodological reference, not as established
consensus. `[VERIFY: preprint only, no peer-reviewed venue found]`.

**Korkmaz, S. (2026). bioLeak: Leakage-Aware Modeling and Diagnostics for Machine Learning in
R.** arXiv:2604.10965. An R package and accompanying paper for detecting and preventing data
leakage in biomedical ML generally (leakage-aware splits, train-fold-only preprocessing,
nested tuning, post hoc leakage audits), with a case study on multi-study transcriptomic
data. General biomedical-ML leakage tooling, cited here as evidence that the leakage concern
this project raises for EEG specifically is part of a broader, actively tooled concern across
biomedical ML. Verification: confirmed against the arXiv abstract page. `[VERIFY: preprint
only, no peer-reviewed venue found]`.

**Kapoor, S., Cantrell, E., Peng, K., Pham, T. H., Bail, C. A., Gundersen, O. E., Hofman,
J. M., Hullman, J., Lones, M. A., Malik, M. M., Nanayakkara, P., Poldrack, R. A., Raji, I. D.,
Roberts, M., Salganik, M. J., Serra-Garcia, M., Stewart, B. M., Vandewiele, G., & Narayanan,
A. (2023, rev. 2023). REFORMS: Reporting Standards for Machine Learning Based Science.**
arXiv:2308.07832. A 32-question reporting checklist for ML-based science developed by 19
researchers across disciplines, aimed at the general failure of validity, reproducibility
and generalizability that leakage-type errors are one instance of. Relevant as the broader
reporting-standards context this project's leakage checklist (docs/project_plan.md section 7) sits
inside. Verification: confirmed against the arXiv abstract page (title, all 19 authors,
submission and revision dates).

**Girard, M., Nahon, R., Tartaglione, E., & Nguyen, V.-T. (2023). Enhanced EEG-Based Mental
State Classification: A Novel Approach to Eliminate Data Leakage and Improve Training
Optimization for Machine Learning.** arXiv:2312.09379. Identifies and corrects data-leakage
shortcomings in prior EEG mental-state classification work via a validation set and refined
standardization procedure, establishing new benchmarks for random forests and deep networks
on the corrected protocol. A direct, recent example of a leakage correction exercise
structurally similar to this project's Experiment 1. Verification: confirmed against the
arXiv abstract page (title, all four authors, submission date, abstract content).

**Khan, N. N., Sweet, T., Harvey, C. A., Knapp, C., Krusienski, D. J., & Thompson, D. E.
(2025). The Role of Review Process Failures in Affective State Estimation: An Empirical
Investigation of DEAP Dataset.** arXiv:2508.02417. A review of 101 studies using the DEAP
emotion-EEG dataset found that roughly 87% contained at least one of: leakage from improper
segmentation, biased feature selection, flawed hyperparameter optimization, neglected class
imbalance, or insufficient reporting, and that such errors can inflate reported accuracy by
as much as 46 percentage points. This is the closest available analogue, on a different
dataset (DEAP, emotion rather than vigilance/workload) and a different label target, to this
project's own leakage-gap measurement: a field-wide audit rather than a single paired
comparison. Verification: confirmed against the arXiv abstract page (title, all six authors,
submission date, the 101-study/87%/46-point figures quoted in the abstract). `[VERIFY:
preprint; peer-reviewed venue not confirmed]`.

**Combrisson, E., & Jerbi, K. (2015). Exceeding Chance Level by Chance: The Caveat of
Theoretical Chance Levels in Brain Signal Classification and Statistical Assessment of
Decoding Accuracy.** *Journal of Neuroscience Methods*, 250, 126–136. Shows that the
theoretical chance level (e.g., 50% for binary classification) systematically understates the
chance level actually achievable under realistic sample sizes and class imbalance, and that
classification accuracy must be compared against an empirically computed chance level, not
an assumed one. Directly supports docs/project_plan.md's explicit instruction to compare against a
properly computed chance level rather than against 50%, and the project's own per-subject
chance-level handling in Experiment 1 (Subject 2's below-theoretical-chance raw accuracy).
Verification: title, authors, journal, volume and page range confirmed via an indexed
secondary summary (studylib.net record and repeated citation in later chance-level
methodology papers); the primary journal PDF was not independently opened. `[VERIFY: citation
details corroborated across multiple secondary sources but primary journal text not read
directly]`.

**Roy, Y., Banville, H., Albuquerque, I., Gramfort, A., Falk, T. H., & Faubert, J. (2019).
Deep Learning-Based Electroencephalography Analysis: A Systematic Review.** *Journal of
Neural Engineering*, 16(5), 051001. Also arXiv:1901.05498. Reviewed 156 EEG deep-learning
papers (2010–2018) across BCI, sleep, epilepsy and affective/cognitive monitoring; broader
methodological context for the model families this project uses (EEGNet, and by extension the
Braindecode ecosystem) and for how widespread evaluation inconsistency was already recognized
in this literature before the leakage-specific papers above sharpened the diagnosis.
Verification: confirmed against the arXiv abstract page (title, all six authors, abstract
content); journal page number taken from a secondary indexed record rather than the IOP
publisher page directly. `[VERIFY: journal pagination from a secondary index, not the
publisher page itself]`.

**Keshmiri Neghab, H., et al.: EEG fingerprinting via the aperiodic component of the power
spectrum.** arXiv:2001.09424 (title on the abstract page: "EEG fingerprinting: subject
specific signature based on the aperiodic component of power spectrum"). Shows the aperiodic
(1/f-like) component of the EEG power spectrum is itself a strong subject-identifying
signature, independent of canonical oscillatory bands. Directly relevant to this project's
Experiment 2 (99.3% subject-identity recoverability from band-power features) and Experiment
6 (stripping broadband spectral signature, which this paper's framing suggests is exactly an
aperiodic-component manipulation): it is independent evidence that a broadband, non-band-
specific signature is a generic property of EEG subject identity, not an artefact particular
to SEED-VIG. Verification: title and arXiv ID confirmed via search result snippet pointing
directly to the arXiv PDF and abstract mirror (export.arxiv.org); full author list not
independently re-derived from the abstract page in this pass. `[VERIFY: arXiv ID and title
confirmed; full author list not independently re-verified against the abstract page]`.

## B1: Leakage and cross-validation under dependence in EEG/biosignals

This section is the output of a dedicated literature batch (B1 of an eight-batch pass) run
specifically on subject-wise vs. record-wise cross-validation, segment/epoch-level leakage
from overlapping windows, blocked and temporal CV schemes, and how EEG/biosignal papers
report their split type. Section 1 above already covers a large share of this exact topic
(Siddhad et al.; Brookshire et al.; Lim, Sourina & Wang; Cui et al.; Del Pup et al.; Saeb et
al.; Rasmussen et al.; Alve; Korkmaz; Kapoor et al.; Girard et al.; Khan et al.; Combrisson &
Jerbi; Roy et al.; Keshmiri Neghab et al.) and those entries are not repeated here. What
follows are five further works located in this batch that were not already in the log: two
general statistical statements of the blocked/temporal-CV principle outside biosignals, one
direct methodological companion to the Saeb et al. citation already logged, and two biosignal
examples outside EEG's own vigilance/workload literature (ECG arrhythmia classification and
EEG seizure detection) showing the same leakage-and-correction pattern this project documents
for SEED-VIG and STEW. Combined with the fifteen section-1 entries, this gives well over ten
verified works bearing directly on this batch's topic.

**Roberts, D. R., Bahn, V., Ciuti, S., Boyce, M. S., Elith, J., Guillera-Arroita, G.,
Hauenstein, S., Lahoz-Monfort, J. J., Schröder, B., Thuiller, W., Warton, D. I., Wintle, B. A.,
Hartig, F., & Dormann, C. F. (2017). Cross-Validation Strategies for Data with Temporal,
Spatial, Hierarchical, or Phylogenetic Structure.** *Ecography*, 40(8), 913–929. DOI:
10.1111/ecog.02881. Shows that standard random k-fold cross-validation badly underestimates
prediction error whenever the data carry a dependence structure (temporal, spatial,
hierarchical or phylogenetic) that the model's residuals inherit, and recommends block
cross-validation (partitioning along the dependence structure rather than at random)
wherever such structure exists. This is the general statistical statement, from ecology
rather than biosignals, of exactly the principle this project's Experiment 7 (contiguous
temporal block assignment) implements for EEG specifically; it demonstrates the leakage
phenomenon is a property of dependent data generally, not an EEG-specific artefact.
Verification: confirmed via the paper's DOI and a corroborating institutional repository
record (title, all fourteen authors, journal, volume, issue, page range).

**Bergmeir, C., & Benítez, J. M. (2012). On the Use of Cross-Validation for Time Series
Predictor Evaluation.** *Information Sciences*, 191, 192–213. DOI: 10.1016/j.ins.2011.12.028.
Argues that blocked cross-validation, rather than ordinary random k-fold, should be the
standard for evaluating predictors on time-series data, because random folds let information
from temporally adjacent points leak across the train/test boundary. Predates and generalizes
the overlapping-window epoch leakage problem docs/project_plan.md names for SEED-VIG and STEW to the
general time-series-modeling literature. Verification: confirmed via the Monash University
research repository record (title, both authors, journal, volume, page range, DOI).

**Little, M. A., Varoquaux, G., Saeb, S., Lonini, L., Jayaraman, A., Mohr, D. C., & Kording,
K. P. (2017). Using and Understanding Cross-Validation Strategies: Perspectives on Saeb et
al.** *GigaScience*, 6(5), gix020. DOI: 10.1093/gigascience/gix020. PMC5441396. A peer-review-
linked companion commentary to the Saeb et al. (2017) paper already logged in section 1,
working through when record-wise, subject-wise, and other blocked cross-validation strategies
are and are not the right diagnostic, and what each one actually estimates about
generalization. Relevant as a caution against overstating what a single subject-wise or
nested-LOSO result establishes: directly bearing on how this project should frame its own
RQ1 comparison rather than treating subject-independent accuracy as a single unambiguous
ground truth. Verification: confirmed via the PMC full-text record PMC5441396 (title, all
seven authors, journal, volume, issue, article id, DOI).

**Silva, G. A. L., et al. (2025). A Systematic Review of ECG Arrhythmia Classification:
Adherence to Standards, Fair Evaluation, and Embedded Feasibility.** arXiv:2503.07276.
Reviewed 122 ECG arrhythmia classification papers published 2017–2024 and found that only 37
(30.3%) used the inter-patient (patient-wise/subject-wise) evaluation paradigm recommended by
the AAMI standard, and only 5 (4.1%) jointly satisfied patient-independence, standards
compliance and embedded feasibility. Direct quantitative evidence, in a biosignal domain
outside EEG, that most of a mature biosignal classification literature is evaluated under a
leakage-prone protocol: the same pattern this project documents for SEED-VIG and STEW, and a
useful point of comparison for how field-wide the problem is (30.3% subject-wise adherence in
ECG vs. the roughly 35% subject-based-splitting figure implied by Brookshire et al.'s EEG
survey in section 1). Verification: confirmed against the arXiv abstract page (title; lead
author and institutional affiliation; the 122/37/5-study figures). `[VERIFY: title, arXiv ID
and headline review figures confirmed against the arXiv abstract page; full author list
beyond the first author not independently re-derived in this pass]`.

**Ali, E., Angelova, M., & Karmakar, C. (2024). Epileptic Seizure Detection Using CHB-MIT
Dataset: The Overlooked Perspectives.** *Royal Society Open Science*, 11(5), 230601. DOI:
10.1098/rsos.230601. PMC11286169. Argues that most CHB-MIT seizure-detection literature
evaluates short, randomly split segments rather than whole seizure events under subject-wise
partitioning, inflating apparent sensitivity relative to the clinically meaningful
event-detection task; their corrected pipeline reports 72.63% (subject-wise 5-fold) and 75.34%
(leave-one-subject-out) sensitivity once this is fixed. A close domain analogue within EEG
itself: same general diagnosis (segment-vs-event evaluation, subject-wise correction) as
this project's SEED-VIG/STEW measurement, applied to a different EEG task (seizure detection
rather than vigilance/workload). Verification: confirmed via the PMC full-text record
PMC11286169 (title, all three authors, journal, volume, issue, article number 230601, DOI, and
the reported sensitivity figures).

## 2. Vigilance and drowsiness detection from EEG

**Zheng, W.-L., & Lu, B.-L. (2017). A Multimodal Approach to Estimating Vigilance Using EEG
and Forehead EOG.** *Journal of Neural Engineering*, 14(2), 026017. DOI:
10.1088/1741-2552/aa5a98. The original SEED-VIG paper: 23 recordings, 17-channel EEG plus
forehead EOG, PERCLOS-based continuous vigilance labels. This is the dataset's own source
paper and the baseline this project's dataset audit (`docs/dataset_audit.md`) was checked
against. Verification: confirmed directly against the IOPscience publisher page (title, both
authors, journal, volume, issue, article number).

**Wierwille, W. W., & Ellsworth, L. A. (1994). Research on Vehicle-Based Driver
Status/Performance Monitoring: Development, Validation, and Refinement of Algorithms for
Detection of Driver Drowsiness.** Final report DOT HS 808 247, National Highway Traffic Safety
Administration / Virginia Polytechnic Institute and State University. The foundational
driving-simulator study establishing PERCLOS (percentage of time the eyes are at least 80%
closed) as a drowsiness measure, underlying the label used throughout SEED-VIG and this
project's own PERCLOS-binarization decision. Verification: title, authors, and report number
confirmed via the National Transportation Library repository (rosap.ntl.bts.gov) listing;
the report itself is a technical report rather than a peer-reviewed journal article, so no
DOI exists to cross-check. `[VERIFY: government technical report confirmed via repository
listing, not read in full]`.

**Massoz, Q., Langohr, T., François, C., & Verly, J. G. (2016). The ULg Multimodality
Drowsiness Database (called DROZY) and Examples of Use.** 2016 IEEE Winter Conference on
Applications of Computer Vision (WACV). DOI: 10.1109/WACV.2016.7477715. Introduces DROZY, a
multimodal (EEG, EOG, ECG, EMG, video) drowsiness database comparable in purpose to SEED-VIG,
included here as the comparison dataset docs/project_plan.md's drowsiness-literature context implicitly
invokes. Verification: confirmed via the ML Anthology listing (title, all four authors, venue,
year) and corroborated by a second independent search result giving the same DOI;
publisher page itself (IEEE Xplore) not directly opened. `[VERIFY: DOI corroborated by two
independent secondary listings, IEEE Xplore page not opened directly]`.

**Zhou, X., Lin, D., Jia, Z., Xiao, J., Liu, C., Zhai, L., & Liu, Y. (2023). An EEG Channel
Selection Framework for Driver Drowsiness Detection via Interpretability Guidance.**
arXiv:2304.14920. Proposes an interpretability-guided channel-selection framework (teacher
network plus class-activation-mapping-based channel voting, then a student network on the
reduced channel set) that improves cross-subject driver-drowsiness detection with fewer
channels. The closest available prior-art comparison for this project's RQ2: it is a
channel-reduction study for the same task family (EEG drowsiness), but selects channels by a
data-driven interpretability criterion rather than by an a priori earable-plausibility
constraint, and does not test an ear-adjacent-specific subset. Verification: confirmed against
the arXiv abstract page (title, all seven authors, submission date, abstract content).

**Ding, N., Zhang, C., & Eskandarian, A. (2022, rev. 2023). EEG-Fest: Few-Shot Based
Attention Network for Driver's Vigilance Estimation with EEG Signals.** arXiv:2211.03878.
Evaluated directly on SEED-VIG (and on the SADT dataset), this network performs subject-
independent few-shot classification of drowsiness, reporting 92%/94% accuracy for the drowsy
class with 1-shot/5-shot support on SEED-VIG and 62%/78% on SADT. This is the single closest
piece of prior art to this project's deferred RQ3 (calibration-budget curves) specifically on
SEED-VIG: see the closing section below. Verification: confirmed against the arXiv abstract
page (title, all three authors, both submission dates, the specific 1-shot/5-shot accuracy
figures, both datasets evaluated).

**Kaveh, R., Schwendeman, C., Pu, L., Arias, A. C., & Muller, R. (2024). Wireless Ear EEG to
Monitor Drowsiness.** *Nature Communications*, 15, article 6914. DOI:
10.1038/s41467-024-48682-7; PMC11297174. A hardware-and-classification study (not a scalp-EEG
channel-reduction simulation) using dry, in-ear electrodes to classify drowsiness, reporting
93.3% leave-one-user-out accuracy on a never-before-seen user versus 93.2% on familiar users,
across 35 hours of data from nine subjects. This is the closest located instance of real
ear-EEG hardware validated specifically for drowsiness/vigilance with a genuine subject-held-
out protocol: directly relevant to this project's closing honesty check on the earable
framing (category 5 and the closing section below). Verification: confirmed against the PMC
full-text record (title, all five authors, journal, DOI, year, the leave-one-user-out
accuracy figures and the nine-subject/35-hour sample description).

*(Cui et al. 2023, listed under category 1, is equally a drowsiness-detection paper; Siddhad
et al. 2026, also under category 1, directly targets SEED-VIG; cross-referenced rather than
duplicated.)*

## 3. Mental workload detection from EEG

**Lim, Sourina & Wang 2018 (STEW)**: listed in full under category 1.

**Hinss, M. F., Jahanpour, E. S., Somon, B., Pluchon, L., Dehais, F., & Roy, R. N. (2023).
COG-BCI Database: A Multi-Session and Multi-Task EEG Cognitive Dataset for Passive
Brain-Computer Interfaces.** *Scientific Data*, 10, 85. DOI: 10.1038/s41597-022-01898-y. 29
participants, 3 sessions, 4 tasks (MATB, N-Back, PVT, Flanker) designed to elicit varying
mental states including workload and vigilance, over 100 hours of BIDS-formatted EEG with
subjective, behavioral and physiological validation. A second open workload/vigilance dataset
of the same general kind as SEED-VIG/STEW, not currently used by this project but a natural
comparison point if cross-dataset work (deferred RQ5) is ever taken up. Verification:
confirmed against the PMC full-text record and corroborated DOI (title, all six authors,
journal, article number).

**Angkan, Behinaein, Mahmud, Bhatti, Rodenburg, Hungler & Etemad 2024 (CL-Drive)**: already
in `paper/references.bib`; listed here for completeness since docs/project_plan.md names it as a Future
directions (RQ5) dataset. DOI: 10.1109/TITS.2023.3345846; also arXiv:2304.04273.

**Bhatti, A., Angkan, P., Behinaein, B., Mahmud, Z., Rodenburg, D., Braund, H., Mclellan,
P. J., Ruberto, A., Harrison, G., Wilson, D., Szulewski, A., Howes, D., Etemad, A., &
Hungler, P. (2024). CLARE: Cognitive Load Assessment in Realtime with Multimodal Data.**
arXiv:2404.17098. The CLARE dataset paper: four modalities (ECG, EDA, EEG via Muse, gaze)
from participants self-reporting cognitive load every 10 seconds on MATB-II-based tasks,
with benchmark binary-classification results under both 10-fold and leave-one-subject-out
evaluation. Confirms the "24 participants" figure docs/project_plan.md's dataset table cites for
CLARE's own README, and reports (consistent with this project's broader thesis) that LOSO
and pooled 10-fold evaluation give different best-performing modality combinations.
Verification: confirmed against the arXiv HTML/abstract page (title, all 14 authors,
abstract content, the 10-fold vs. LOSO evaluation detail).

**Jo, W., Wang, R., Sun, S., Senthilkumaran, R. K., Foti, D., & Min, B.-C. (2022, rev. 2024).
MOCAS: A Multimodal Dataset for Objective Cognitive Workload Assessment on Simultaneous
Tasks.** arXiv:2210.03065. 21 participants in a realistic CCTV-surveillance workload task
(rather than a game-based paradigm), with physiological and behavioral data plus NASA-TLX
and ISA subjective workload scores. A third workload dataset, useful context for how varied
the task paradigms behind "mental workload" labels are across the literature this project
positions itself within. Verification: confirmed against the arXiv abstract page (title, all
five authors, both submission dates, abstract content).

**Pušica, M., Kartali, A., Bojović, L., Gligorijević, I., Jovanović, J., Leva, M. C., &
Mijović, B. (2024). Mental Workload Classification and Tasks Detection in Multitasking: Deep
Learning Insights from EEG Study.** *Brain Sciences*, 14(2), 149. DOI:
10.3390/brainsci14020149. A CNN-based classification of NASA MATB-II task-load level and
subtask identity from EEG in 50 participants: a recent, large-sample example of the
MATB-II-based EEG workload literature docs/project_plan.md's category 3 asks for. Verification:
confirmed against the PMC record (PMC10887222) and the MDPI publisher page (title, all seven
authors, journal, volume, issue, article number, DOI).

*(COG-BCI and CLARE both also test leave-one-subject-out vs. pooled evaluation and so are
equally relevant to category 1; cross-referenced rather than duplicated.)*

## 4. Model architectures used or comparable

**Lawhern, V. J., Solon, A. J., Waytowich, N. R., Gordon, S. M., Hung, C. P., & Lance, B. J.
(2018). EEGNet: A Compact Convolutional Neural Network for EEG-Based Brain-Computer
Interfaces.** *Journal of Neural Engineering*, 15(5), 056013. Also arXiv:1611.08024.
Introduces the compact depthwise/separable-convolution architecture this project uses as its
second model family (docs/project_plan.md section 7, and Experiment 4). Verification: confirmed against
the IOPscience publisher-indexed record and the arXiv abstract page (title, authors, journal,
volume, article number, year).

**Ding, Y., Robinson, N., Zhang, S., Zeng, Q., & Guan, C. (2023). TSception: Capturing
Temporal Dynamics and Spatial Asymmetry from EEG for Emotion Recognition.** *IEEE
Transactions on Affective Computing*. arXiv:2104.02935. The journal version of TSception,
the architecture this project's methods section names as a planned reimplementation target.
Note: a distinct, earlier conference paper by an overlapping but not identical author set;
Ding, Y., Robinson, N., Zeng, Q., Chen, D., Wai, A. A. P., Lee, T.-S., & Guan, C. (2020),
"TSception: A Deep Learning Framework for Emotion Detection Using EEG," 2020 International
Joint Conference on Neural Networks (IJCNN), arXiv:2004.02965; exists under a very similar
title and should not be conflated with the journal version when citing. Verification: both
papers confirmed independently against their respective arXiv abstract pages; the
author-list and venue difference between the two was confirmed directly rather than assumed.

**Schirrmeister, R. T., Springenberg, J. T., Fiederer, L. D. J., Glasstetter, M.,
Eggensperger, K., Tangermann, M., Hutter, F., Burgard, W., & Ball, T. (2017). Deep Learning
with Convolutional Neural Networks for EEG Decoding and Visualization.** *Human Brain
Mapping*, 38(11), 5391–5420. DOI: 10.1002/hbm.23730. Also arXiv:1703.05051. The foundational
Braindecode paper, underlying the library this project's Rule 2 names as preferred over
hand-rolled implementations. Verification: confirmed against the arXiv abstract page and a
corroborating DOI record (title, all nine authors, journal, year, DOI).

**Jiang, W.-B., Zhao, L.-M., & Lu, B.-L. (2024). Large Brain Model for Learning Generic
Representations with Tremendous EEG Data in BCI.** ICLR 2024 (conference paper).
arXiv:2405.18765. LaBraM: pretrained on roughly 2,500 hours of EEG across around 20 datasets
via vector-quantized masked-patch prediction, evaluated with a linear probe on downstream BCI
tasks. docs/project_plan.md names this as an optional frozen-foundation-model probe. Verification:
confirmed against the ICLR proceedings page and the arXiv abstract page (title, all three
authors, venue, year).

**Wang, J., Zhao, S., Luo, Z., Zhou, Y., Jiang, H., Li, S., Li, T., & Pan, G. (2024, rev.
2025). CBraMod: A Criss-Cross Brain Foundation Model for EEG Decoding.** ICLR 2025
(conference paper). arXiv:2412.07236. A criss-cross transformer EEG foundation model,
pretrained via patch-based masked reconstruction and evaluated across 12 public downstream
datasets; the second named option in docs/project_plan.md for a frozen-representation probe.
Verification: confirmed against the arXiv abstract page and the ICLR 2025 virtual proceedings
listing (title, all eight authors, venue, year).

**Schneider, T., Wang, X., Hersche, M., Cavigelli, L., & Benini, L. (2020). Q-EEGNet: An
Energy-Efficient 8-bit Quantized Parallel EEGNet Implementation for Edge Motor-Imagery
Brain-Machine Interfaces.** arXiv:2004.11690. The 8-bit quantized EEGNet reference point
docs/project_plan.md's deferred RQ4 names for latency/energy figures (5.82 ms, 0.627 mJ per inference),
tested on the Mr. Wolf PULP SoC. Verification: confirmed against the arXiv abstract page
(title, all five authors, the specific latency and energy figures, hardware platform).

## 5. Ear-EEG, earable and cEEGrid sensing

**Bleichner, M. G., & Debener, S. (2017). Concealed, Unobtrusive Ear-Centered EEG
Acquisition: cEEGrids for Transparent EEG.** *Frontiers in Human Neuroscience*, 11, article
163. DOI: 10.3389/fnhum.2017.00163. The foundational cEEGrid paper: a flex-printed
around-the-ear electrode array validated for continuous EEG, ERPs and oscillations. The
primary real-hardware reference for the "earable-plausible, not an earbud simulation"
distinction docs/project_plan.md insists on in section 5. Verification: confirmed against the Frontiers
publisher page (title, both authors, journal, volume, article number, DOI).

**Looney, D., Park, C., Kidmose, P., Rank, M. L., Ungstrup, M., Rosenkranz, K., & Mandic,
D. P. (2011). An In-the-Ear Platform for Recording Electroencephalogram.** 33rd Annual
International Conference of the IEEE Engineering in Medicine and Biology Society (EMBC),
6882–6885. The original in-ear EEG platform paper, benchmarked directly against scalp EEG.
Verification: title, full author list, conference, year and page range confirmed via the
author's own institutional copy (commsp.ee.ic.ac.uk) hosting the exact PDF; the IEEE Xplore
DOI itself was not independently resolved. `[VERIFY: full citation details confirmed via the
author's self-hosted PDF; IEEE DOI not independently resolved]`.

**Looney, D., Kidmose, P., Park, C., Ungstrup, M., Rank, M. L., Rosenkranz, K., & Mandic,
D. P. (2012). The In-the-Ear Recording Concept: User-Centered and Wearable Brain
Monitoring.** *IEEE Pulse*, 3(6), 32–42. The companion, more expository statement of the
in-ear EEG concept from the same group, benchmarking standard EEG paradigms against on-scalp
recordings. Verification: confirmed via corroborating secondary listings (volume, issue,
page range, year) rather than the IEEE Xplore page directly. `[VERIFY: volume/issue/pages
corroborated via secondary listing, publisher page not opened directly]`.

**Mikkelsen, K. B., Villadsen, D. B., Otto, M., & Kidmose, P. (2017). Automatic Sleep Staging
Using Ear-EEG.** *BioMedical Engineering OnLine*, 16, 111. DOI: 10.1186/s12938-017-0400-5.
Automatic sleep scoring from in-concha/ear-canal electrodes into up to five stages, kappa
0.5–0.8 against manual scoring. Verification: confirmed via the DOAJ-indexed record and the
publisher's own article page (title, all four authors, journal, volume, year, DOI).

**Mikkelsen, K. B., Ebajemito, J. K., Bonmati-Carrion, M. A., Santhi, N., Revell, V. L.,
Atzori, G., della Monica, C., Debener, S., Dijk, D.-J., Sterr, A., & de Vos, M. (2019).
Machine-Learning-Derived Sleep-Wake Staging from Around-the-Ear Electroencephalogram
Outperforms Manual Scoring and Actigraphy.** *Journal of Sleep Research*, 28(2), e12786. DOI:
10.1111/jsr.12786. Shows ML-scored cEEGrid-style around-the-ear EEG beats actigraphy for sleep
onset and total sleep time, and is competitive with manual PSG scoring: the strongest
available real-hardware evidence that a reduced, ear-located montage retains useful signal for
an adjacent, well-studied vigilance-related task (sleep/wake), separate from and stronger than
this project's own SEED-VIG channel-reduction simulation. Verification: confirmed against the
PMC full-text record (PMC6446944): title, all eleven authors, journal, DOI, year, and the
core comparative finding.

**Fu, So, Wu, Khotsaenlee, Wong, Tin & Chan 2026 (in-ear EEG stress/workload)**: already in
`paper/references.bib`. DOI: 10.3390/s26020442.

**Kaveh, Schwendeman, Pu, Arias & Muller 2024 (Nature Communications wireless ear-EEG
drowsiness)**: listed in full under category 2; the single strongest real-hardware
ear-EEG-for-vigilance result found in this search, discussed further in the closing section.

**Nasri, F., et al.: Sensing with Earables: A Systematic Literature Review and Taxonomy of
Phenomena.** *Proceedings of the ACM on Interactive, Mobile, Wearable and Ubiquitous
Technologies (IMWUT)*, 2022. A systematic review of 271 earable publications organized into
47 sensed phenomena across physiological monitoring, movement, interaction, and
authentication. Useful as the broad survey context for how crowded and how hardware-centric
the earable literature already is outside EEG specifically. Verification: confirmed via
corroborating search results giving title, venue, publication date and the 271-paper/47-
phenomenon figures; the exact full author list was not independently re-derived from the ACM
Digital Library page in this pass. `[VERIFY: title, venue and key figures corroborated; full
author list not independently confirmed against the publisher page]`.

**A Survey of Earable Technology: Trends, Tools, and the Road Ahead.** arXiv:2506.05720;
*Proceedings of the ACM on Interactive, Mobile, Wearable and Ubiquitous Technologies
(IMWUT)*, forthcoming. A follow-up survey covering earable research since 2022. Listed for
completeness as the most current earable survey located; full author list not independently
confirmed in this pass. `[VERIFY: title, arXiv ID and venue confirmed; full author list not
independently re-derived]`.

## 6. Calibration and few-shot personalization for EEG-BCI subject adaptation

(Relevant to this project's deferred RQ3.)

**Ding, Zhang & Eskandarian 2022/2023 (EEG-Fest)**: listed in full under category 2; this
is the most directly relevant item in this entire log to RQ3, since it reports few-shot
subject-independent accuracy specifically on SEED-VIG.

**Özdenizci, O., Wang, Y., Koike-Akino, T., & Erdoğmuş, D. (2020). Learning Invariant
Representations from EEG via Adversarial Inference.** *IEEE Access*, 8, 27074–27085.
Jointly trains a conditional variational autoencoder and an adversarial network to learn
subject-invariant EEG representations, transferring the encoder to decode unseen subjects'
motor-imagery data without per-subject retraining. Relevant to both calibration (category 6)
and subject-invariant representation learning (category 7); listed here as the
higher-effort, representation-learning end of the calibration spectrum. A shorter conference
precursor: Özdenizci, O., Wang, Y., Koike-Akino, T., & Erdoğmuş, D. (2019), "Transfer
Learning in Brain-Computer Interfaces with Adversarial Variational Autoencoders," 9th IEEE
EMBS Conference on Neural Engineering (NER), arXiv:1812.06857; is the same idea in its
earlier form and should not be conflated with the journal version when citing. Verification:
the conference precursor confirmed directly against its arXiv abstract page (title, all four
authors, submission date, venue); the IEEE Access journal version's volume/page range
confirmed via a corroborating secondary record rather than the IEEE Xplore page directly.
`[VERIFY: journal version's volume/pages corroborated via secondary record, IEEE Xplore page
not opened directly]`.

**Klein, T., Minakowski, P., & Sager, S. (2025). Mitigating Subject Dependency in EEG
Decoding with Subject-Specific Low-Rank Adapters.** NeurIPS 2025. Introduces a
"Subject-Conditioned Layer" decomposing network weights into a shared component and a
compact per-subject low-rank correction, reported to outperform both pooled-data training and
per-subject ensembles for cross-subject EEG foundation models. This is close prior art for a
lightweight, parameter-efficient calibration mechanism, not quite docs/project_plan.md's deferred RQ3
framing (which asks for a performance-vs-labeled-epochs curve starting from zero), but
directly adjacent: it is calibration via a small number of added parameters rather than via a
small number of added labeled examples. Verification: confirmed against the NeurIPS 2025
virtual proceedings page (title, all three authors, abstract content).

**A subject-transfer framework for obviating inter- and intra-subject variability in EEG-based
drowsiness detection** (UTS ePress record, opus.lib.uts.edu.au/handle/10453/129523). Builds a
model pool from other subjects plus a small amount of alert-baseline calibration data from a
new user, cutting required calibration time by 90% (from 18.00 to 1.72±0.36 minutes) without
a reported accuracy cost, on an EEG drowsiness task. Directly relevant to RQ3's calibration-
budget framing, on a drowsiness task comparable to SEED-VIG's, though not run on SEED-VIG
itself. Verification: confirmed via the UTS institutional repository record (title inferred
from the repository entry, calibration-time figures matched across two independent search
results); full author list and journal of record not independently confirmed in this pass.
`[VERIFY: UTS repository record and calibration-time figures corroborated across two
searches; full author list and publication venue not independently confirmed]`.

**Calibration-Free EEG-Based Driver Drowsiness Detection with Online Test-Time Adaptation.**
arXiv:2511.22030. Addresses the same calibration problem from the opposite direction: no
labeled calibration data at all, using test-time batch-normalization adaptation instead.
Relevant as the zero-shot end of the calibration spectrum RQ3 would need to bound. Verification:
confirmed against the arXiv abstract listing (title, submission implied by arXiv ID date);
full author list not independently re-derived in this pass. `[VERIFY: title and arXiv ID
confirmed via search result; full author list not independently re-derived from the abstract
page]`.

## 7. Subject-invariant representation learning for EEG

(Relevant to this project's deferred RQ3/N3 framing and to understanding Experiment 6's
confound.)

**Özdenizci et al. 2019/2020**: listed in full under category 6; the clearest adversarial
subject-invariant representation paper located.

**Ma, B.-Q., Li, H., Zheng, W.-L., & Lu, B.-L. (2019). Reducing the Subject Variability of EEG
Signals with Adversarial Domain Generalization.** ICONIP 2019. Proposes DResNet, decomposing
network weights into subject-common ("unbiased") and subject-specific ("biased") components
trained adversarially, without requiring any data from the unseen target subject: a domain
generalization rather than domain adaptation approach. Notable because it comes from the same
research group (Zheng and Lu) that produced SEED-VIG itself, making it the most directly
relevant subject-invariance method to check against if this project's deferred N3 is ever
taken up. Verification: title and authorship confirmed via the paper's own listing on the
authors' institutional site (bcmi.sjtu.edu.cn) and corroborated by an independent search
result citing the identical title and author order; the PDF's own text was not successfully
parsed in this pass, so page numbers and the exact ICONIP proceedings citation are unconfirmed.
`[VERIFY: title and author order confirmed via the authors' own institutional listing and a
corroborating search snippet; proceedings page numbers and full bibliographic detail not
independently confirmed]`.

**Zhao, H., Zheng, Q., Ma, K., Li, H., & Zheng, Y. (2021). Deep Representation-Based Domain
Adaptation for Nonstationary EEG Classification.** *IEEE Transactions on Neural Networks and
Learning Systems*, 32(2), 535–545. Jointly optimizes a feature extractor, classifier, and
domain discriminator to align feature distributions between source and target subjects/
sessions under adversarial training, addressing EEG nonstationarity across subjects and time.
Verification: title, author list, journal, volume and issue confirmed via a corroborating
secondary listing (a cached copy hosted by one of the authors' past collaborators); the IEEE
Xplore DOI was not independently resolved. `[VERIFY: bibliographic details corroborated via a
secondary-hosted PDF listing, IEEE DOI not independently resolved]`.

**Klein, Minakowski & Sager 2025 (Subject-Conditioned Layer / low-rank adapters)**: listed
in full under category 6; equally a subject-invariant (or more precisely subject-adaptive)
representation method.

## 8. Cross-dataset transfer in EEG workload/vigilance

(Relevant to this project's deferred RQ5.)

**Mahapatra, C. (2026). Cross-Dataset EEG Workload Decoding Using Riemannian Deep Learning
and Self-Supervised Representation Learning.** Conference contribution, South African
Institute of Physics (SAIP) 2026 annual conference. Trains on the ds007262 arithmetic-EEG
workload dataset and tests on STEW, reporting "substantial performance degradation caused by
domain shift, recording variability, and montage mismatch across datasets," with a proposed
hybrid Riemannian/self-supervised model reaching roughly 61% mean cross-dataset accuracy
under leave-one-subject-out evaluation on the target side. This is the closest located
instance of cross-dataset transfer testing that specifically includes STEW: see the closing
section below; it is not docs/project_plan.md's exact proposed RQ5 (STEW to CL-Drive/CLARE), since the
other dataset is ds007262 rather than CL-Drive or CLARE, but it is the same question asked of
STEW from the opposite direction. Verification: confirmed via the SAIP 2026 conference
contribution listing page (events.saip.org.za), which gives the exact title, presenting
author and institutional affiliation, and the datasets and headline degradation finding
quoted above. No arXiv preprint or published-journal version was located, so the finding is
known only from the conference abstract/contribution page rather than a full peer-reviewed
text. `[VERIFY: confirmed as a real, identifiable conference contribution via the SAIP 2026
programme page; no preprint or full paper text located, so only the contribution-page summary
could be checked, not the complete methodology]`.

**Albuquerque, I., Monteiro, J., Rosanne, O., Tiwari, A., Gagnon, J.-F., & Falk, T. H. (2019,
rev. 2021). Cross-Subject Statistical Shift Estimation for Generalized Electroencephalography-
Based Mental Workload Assessment.** arXiv:1906.08823. Quantifies marginal and conditional
distribution shift between subjects' EEG and relates it to how well a workload classifier
trained on some subjects predicts an unseen one, tested on treadmill-running and
stationary-cycling EEG. Methodologically adjacent to cross-dataset transfer (it is
cross-subject rather than cross-dataset, but the statistical-shift-estimation machinery is the
same tool a cross-dataset study like RQ5 would need). Verification: confirmed against the
arXiv abstract page (title, all six authors, submission and revision dates, abstract content).

**Estimating Distribution Shifts for Predicting Cross-Subject Generalization in
Electroencephalography-Based Mental Workload Assessment.** *Frontiers in Artificial
Intelligence*, 5, article 992732 (2022). DOI: 10.3389/frai.2022.992732. An extension of the
Albuquerque et al. line of work (shared senior author, Tiago H. Falk) into a full
distribution-shift-estimation framework for predicting whether a workload classifier will
transfer to a new subject. Verification: confirmed against the Frontiers publisher PDF
(title, DOI, journal, volume, article number); the complete author list beyond the senior
author was not independently re-extracted from the PDF in this pass, since the fetched
content returned only partial author attribution. `[VERIFY: title, DOI and journal confirmed
directly from the publisher PDF; full author list beyond the senior author (Falk) not
independently re-confirmed]`.

**Mahapatra 2026** is listed here rather than duplicated under category 3, since its main
contribution is specifically the cross-dataset test, not the workload task itself.

---

## Closest prior work to this project's planned novelty directions

This section is written to be read skeptically. Each sub-question below is answered plainly,
including where the honest answer narrows this project's claim to novelty rather than
supporting it.

**(a) A systematic decomposition of how much of the leakage gap on SEED-VIG/STEW specifically
is attributable to subject identity vs. temporal adjacency (this project's Experiments 6–7).**
Nothing found in this search does this, on these datasets or on any other EEG dataset, as a
deliberately designed decomposition. The closest adjacent idea is the EEG-fingerprinting
literature (the aperiodic-component paper, arXiv:2001.09424, and the broader EEG-biometrics
literature it belongs to) which independently establishes that subject identity is broadly
recoverable from EEG spectral content; supporting evidence for half of this project's
mechanism, not a decomposition against temporal adjacency. Brookshire et al. (2024) names
subject-level leakage as the mechanism but does not test temporal adjacency as a competing
explanation or attempt to separate the two; neither does Del Pup et al. (2025), whose nested-
LNSO framework controls for subject leakage but is not designed to isolate temporal adjacency
as a distinct contribution. No paper located here runs this project's specific contiguous-
block-assignment design (Experiment 7) or anything resembling it. This appears to be a
genuinely open question, and this project's Experiments 6–7 are, as far as this search can
determine, the first attempt to answer it directly on these two datasets, or arguably on any
EEG vigilance/workload dataset. This is the strongest and cleanest novelty claim available to
the project; it should be stated with the same confidence the evidence supports and no more.

**(b) Calibration-budget curves (performance vs. amount of target-subject labeled data) for
EEG vigilance/workload specifically.** This is the direction where the closest prior art was
found, and it meaningfully narrows the novelty claim. Ding, Zhang & Eskandarian's EEG-Fest
(arXiv:2211.03878) reports exactly this shape of result, subject-independent accuracy as a
function of support-set size (1-shot vs. 5-shot), directly on SEED-VIG. It is not identical
to docs/project_plan.md's RQ3 framing (it does not sweep 0/1/5/10/30 epochs, does not address how
calibration data would be drawn from a held-out subject without leaking into the
subject-independent score, and uses a few-shot meta-learning architecture rather than a
calibration step layered on top of an otherwise-fixed honest baseline), but the core
quantity (SEED-VIG accuracy as a function of a small number of target-subject labeled
examples) has been published. A project pursuing RQ3 as currently scoped would need to
position itself explicitly against this paper, not merely cite it as background. The
UTS subject-transfer calibration-time paper and the Klein/Minakowski/Sager 2025 low-rank
adapter paper are further along the same spectrum on other EEG tasks. This direction should
not be presented as unaddressed; it should be presented as addressed once, adjacently, and
open to a sharper version of the same question specifically on these two datasets under this
project's leakage-aware partitioning discipline.

**(c) Subject-invariant representation learning evaluated specifically on SEED-VIG/STEW.**
Not found. The subject-invariant representation learning located here (Özdenizci et al.;
Ma, Li, Zheng & Lu's DResNet; Zhao et al.'s domain-adaptation paper; Klein, Minakowski &
Sager's low-rank adapters) is evaluated on motor-imagery BCI datasets or on general EEG
foundation-model benchmarks, not on SEED-VIG or STEW. The Ma/Li/Zheng/Lu DResNet paper is the
closest in spirit (same originating lab as SEED-VIG) but tests on a different task.
This remains open for these two specific datasets, though the general technique is well
established elsewhere, so the novelty here would be in the application and the leakage-aware
evaluation discipline, not in the representation-learning method itself.

**(d) Real ear-EEG hardware validation for vigilance/workload (not just scalp-EEG reduced-
channel simulation).** This exists, and existing work here is strong enough that this project
should not overstate what its own channel-reduction experiment (Experiment 3) shows relative
to it. Kaveh et al.'s Nature Communications paper (2024) is real in-ear hardware, validated
for drowsiness specifically, with a genuine leave-one-user-out protocol showing no accuracy
cost for an unseen user (93.3% vs. 93.2%). Mikkelsen et al.'s cEEGrid sleep-staging work
(2017, 2019) is real around-the-ear hardware validated against polysomnography and
actigraphy for the adjacent sleep/wake task. Neither of these specifically reproduces
SEED-VIG's FT7/FT8/T7/T8/TP7/TP8 montage or STEW's workload task, and neither addresses this
project's RQ1 leakage question in the same breath as the channel question, so there remains
a real gap between "real ear-EEG hardware works for drowsiness" (established) and "a
subject-independent, leakage-audited evaluation of the specific six-channel earable-plausible
subset of SEED-VIG performs comparably to the full montage" (this project's RQ2, not
previously answered this way). But docs/project_plan.md's own section 5 caution (that a reduced
scalp-EEG subset is earable-plausible, not an earbud simulation) is, if anything,
underlined rather than undermined by this search: real hardware validation for this exact
application already exists, so this project's RQ2 result is a methodological complement to
it (what survives under honest partitioning), not a replacement for the engineering validation
step, and should not be framed as if it closes that gap.

**(e) Cross-dataset transfer between STEW and CL-Drive/CLARE or similar.** Not found for this
exact pairing. Mahapatra's 2026 SAIP conference contribution is the closest located work: it
specifically trains on one EEG workload dataset and tests on STEW, reporting substantial
degradation from domain shift, recording variability and montage mismatch; essentially the
"negative answer would be a legitimate result" outcome docs/project_plan.md's RQ5 description already
anticipates, obtained on a different dataset pair (ds007262, not CL-Drive or CLARE) and without
the channel-mapping, label-harmonization, and participant-exclusion decisions docs/project_plan.md flags
as still open for STEW↔CL-Drive/CLARE specifically. The TCA-based 4-class cross-dataset result
noted in passing during this search (around 30% accuracy, essentially at chance for four
classes) points the same direction. No paper located tests the specific STEW to CL-Drive or
STEW to CLARE direction docs/project_plan.md names. This remains open, but the prior art that exists all
points toward a negative transfer result being the likely and unsurprising outcome rather than
a genuine unknown, which matches docs/project_plan.md's own framing that a negative answer here would
be legitimate rather than disappointing.

**Overall assessment for the upcoming novelty gate-check.** Of the five directions, (a) is
the cleanest and least anticipated: nothing found here comes close to this project's
Experiments 6–7 design, and it is this project's strongest standalone claim. (d) is well
covered by real hardware elsewhere, which argues for keeping RQ2's claim narrow (consistent
with how docs/project_plan.md already scopes it) rather than for abandoning it: the earable framing is
earned by this project's leakage-aware evaluation angle, not by being first to touch the
channels. (b) has a direct, if non-identical, precedent (EEG-Fest on SEED-VIG specifically)
and should not be pursued without explicitly differentiating from it. (c) and (e) are open on
the exact dataset pairings named but sit inside well-trodden general problems (subject-
invariant EEG representation learning; cross-dataset EEG transfer), so any future pursuit of
them should expect to be positioned as an application of known techniques to a new pairing,
not as a new technique.

## B2: Temporal and block-design confounds in EEG classification

This section is the output of a dedicated literature batch (B2 of an eight-batch pass) run
specifically on slow drift and nonstationarity within and across recording sessions, session-
and recording-day effects as confounds distinct from subject identity, leave-one-session-out
and leave-one-recording-out evaluation designs, and any work that explicitly separates "who"
(subject identity) from "when" (temporal or session proximity) as a source of apparent
decoding skill. This is the batch most directly adjacent to this project's own Experiments 6
and 7, so the closing note below revisits sub-question (a) from the section above with the
new evidence this batch turned up.

**Li, R., Johansen, J. S., Ahmed, H., Ilyevsky, T. V., Wilbur, R. B., Bharadwaj, H. M., &
Siskind, J. M. (2020). The Perils and Pitfalls of Block Design for EEG Classification
Experiments.** *IEEE Transactions on Pattern Analysis and Machine Intelligence.* DOI:
10.1109/TPAMI.2020.2973153. Shows that a widely cited line of EEG-to-image decoding work
achieved its reported accuracy only because stimuli were presented in blocks (all trials of
one class together) so that train and test samples drawn from the same block share
block-level temporal correlations present in all EEG data; accuracy collapses when stimuli
are instead randomly intermixed (a rapid-event design). This is a block/time confound rather
than a subject-identity confound: the same single subject's own recording is misread as
"decoding the stimulus" when it is really decoding where in time, within that recording, the
epoch was drawn from. It is the closest located precedent for treating temporal proximity
within a recording as a distinct leakage channel from subject identity, which is exactly the
distinction this project's Experiment 7 isolates by assigning contiguous blocks rather than
random epochs to train or test. Verification: title, full author list, journal and DOI
confirmed directly against the Crossref works record for 10.1109/TPAMI.2020.2973153.

**Palazzo, S., Spampinato, C., Schmidt, J., Kavasidis, I., Giordano, D., & Shah, M. (2020).
Correct Block-Design Experiments Mitigate Temporal Correlation Bias in EEG Classification.**
arXiv:2012.03849; cross-posted to bioRxiv, DOI: 10.1101/2020.12.05.403402. A direct rebuttal
of Li et al. above, arguing their critique is overstated: when the original block-designed
experiment is properly run at sufficient duration and inter-block structure is examined
(including blank-screen periods between blocks), classification accuracy falls to chance,
and the Li et al. result could only be reproduced by deliberately introducing temporal
contamination beyond what the original block design contains. Included alongside Li et al.
rather than instead of it because the dispute itself is the relevant fact for this project:
it establishes that isolating a temporal/block confound from genuine signal is contested and
methodologically delicate even in a literature that has been arguing about it since 2020,
which is a caution this project's own Experiment 7 write-up should take seriously rather than
treating the identity-vs-adjacency separation as self-evidently clean. Verification: title,
full author list and submission date confirmed against the arXiv abstract page; the bioRxiv
DOI corroborated via Crossref.

**Xu, X., Wang, B., Xiao, B., Niu, Y., Wang, Y., Wu, X., & Chen, J. (2024). Beware of
Overestimated Decoding Performance Arising from Temporal Autocorrelations in
Electroencephalogram Signals.** arXiv:2405.17024. Records EEG-format signals from a
watermelon (a system with no neural activity at all) and shows that an arbitrary label
can still be decoded above chance purely because continuous data sharing a label were split
into training and test sets, so that temporal autocorrelation alone, with no subject and no
brain in the loop, suffices to produce an apparently successful classifier; the paper
explicitly recommends experimental designs and data splits that break this temporal
continuity across the train/test boundary. This is the single cleanest evidence located in
this batch that temporal adjacency is a leakage mechanism fully independent of subject
identity (it cannot be subject-specific, because there is no subject) which is useful
independent support for treating identity and adjacency as the two logically distinct
candidate mechanisms this project's Experiments 6 and 7 were designed to tell apart.
Verification: title, full author list and submission date confirmed against the arXiv
abstract page.

**Han, D.-K., & Jeong, J.-H. (2020). Domain Generalization for Session-Independent
Brain-Computer Interface.** arXiv:2012.03533. Tests deep-learning models and domain
generalization algorithms under leave-one-session-out evaluation on multi-subject,
multi-session EEG, finding that larger capacity alone improved cross-session generalization
more than explicit domain generalization methods did. A direct instance of
leave-one-session-out as an evaluation protocol distinct from leave-one-subject-out,
confirming the protocol has independent precedent in the BCI literature, though this paper
treats session variability as a nuisance to generalize across rather than as a tool for
decomposing identity from adjacency the way this project's Experiment 7 does. Verification:
title, both authors' names and submission date confirmed against the arXiv abstract page.
`[VERIFY: no peer-reviewed publication venue independently located beyond the arXiv
preprint]`.

**Jayaram, V., Alamgir, M., Altun, Y., Schölkopf, B., & Grosse-Wentrup, M. (2016). Transfer
Learning in Brain-Computer Interfaces.** *IEEE Computational Intelligence Magazine*, 11(1),
20–31. DOI: 10.1109/MCI.2015.2501545. Introduces a Bayesian multi-task learning framework
that decomposes EEG structure into components shared across subjects and sessions versus
components specific to a given subject or session, enabling transfer both across subjects
and across sessions for the same subject without full recalibration. Relevant as an early,
explicit statement that "subject" and "session" are separable sources of variance in EEG
decoding rather than a single undifferentiated nuisance factor: the same conceptual
separation this project's Experiments 6 and 7 test empirically rather than model
generatively. Verification: title, full author list, journal, volume, issue and page range
confirmed via the Crossref works record for DOI 10.1109/MCI.2015.2501545.

**Lee, M.-H., Kwon, O.-Y., Kim, Y.-J., Kim, H.-K., Lee, Y.-E., Williamson, J., Fazli, S., &
Lee, S.-W. (2019). EEG Dataset and OpenBMI Toolbox for Three BCI Paradigms: An Investigation
into BCI Illiteracy.** *GigaScience*, 8(5), giz002. DOI: 10.1093/gigascience/giz002. A
54-subject, two-session (different days), three-paradigm (motor imagery, ERP, SSVEP) EEG
dataset and toolbox, built explicitly so that session 1 and session 2 for the same subject
can be compared and so that between-session performance degradation can be measured
separately from between-subject variation. Relevant as a widely used dataset design built
specifically to support the subject-vs-session distinction this batch is organized around,
and as a concrete precedent for a two-session-per-subject design that a future extension of
this project's Experiment 7 logic (a genuine recording-day split, as opposed to a
within-recording contiguous-block split) would need. Verification: title, full author list,
journal, volume, issue, article number and DOI confirmed via the Crossref works record for
10.1093/gigascience/giz002, corroborated by the PMC record (PMC6501944).

**Arnau-González, P., Katsigiannis, S., Arevalillo-Herráez, M., & Ramzan, N. (2020). EEG-
Based Biometrics: Effects of Template Ageing.** In *AI for Emerging Verticals: Human-Robot
Computing, Sensing and Networking* (M. Z. Shakir & N. Ramzan, eds.), IET. DOI:
10.1049/PBPC034E_CH11. Reports that single-session EEG-based person identification reaches
roughly 93% accuracy with conventional classifiers, but cross-session identification of the
same subjects collapses to roughly 10–11%, showing that the subject-identifying signature
EEG carries is itself strongly session-dependent rather than a fixed per-person fingerprint.
This bears directly on how this project should interpret the finding (docs/project_plan.md, Experiment
7) that the pooled-vs-honest gap survived contiguous-block assignment almost entirely
intact: it is evidence, from an entirely different task (biometric identification rather
than vigilance/workload decoding), that "subject-specific" signal and "session-specific"
signal are not as cleanly separable as a single within-recording block split can
demonstrate, since this paper's cross-session result shows subject identity itself degrading
across sessions in a way a single-recording contiguous-block design cannot detect. Book
chapter rather than a journal article, so no independent peer review beyond the volume
editors; the finding itself has not been located replicated elsewhere in this search.
Verification: title, full author list, venue, publisher, year and DOI confirmed via the
University of the West of Scotland research portal record. `[VERIFY: single data point for
the 93%/10-11% figures, not independently corroborated by a second source; book chapter, not
a peer-reviewed journal article]`.

**Tran, X.-T., Vo, T.-N., Vu, S.-T., Tran, T.-T., Nguyen, M.-D., Do, T., & Lin, C.-T. (2026).
Inter- and Intra-Subject Variability in EEG: A Systematic Survey.** arXiv:2602.01019. A
systematic review of how EEG measurements vary both between individuals and within the same
individual over time, across paradigms, concluding that inter-subject differences are
typically larger than within-subject (temporal) fluctuations but that both affect model
generalization, and that stability is itself feature-dependent (alpha-band and peak
frequency measures are comparatively stable; higher-frequency and connectivity measures are
not). The most directly relevant general framing located in this batch for stating, at a
survey level, that "subject" and "time/session" are two distinct, separately measurable
sources of variability in EEG rather than one confound: useful context for this project's
own Experiments 6–7 framing, though the survey itself does not attempt the kind of controlled
decomposition (holding identity fixed while varying temporal adjacency) those experiments
carry out. Verification: title, full author list, submission date and the specific framing
quoted above confirmed against the arXiv abstract page. `[VERIFY: preprint only; no
peer-reviewed venue located]`.

**Kilgallen, J. A., Pearlmutter, B. A., & Siskind, J. M. (2025). The Repeated-Stimulus
Confound in Electroencephalography.** arXiv:2508.00531. Identifies a distinct confound from
the block-design one above: when the same physical stimuli are repeated multiple times to
each participant to enlarge the training set, and a model is trained and evaluated on
responses to the same repeated stimuli (rather than held-out stimuli), stimulus identity
itself becomes a decodable confound independent of the intended cognitive or perceptual
label; the authors identify 16 affected publications and estimate reported accuracies were
inflated by 4.46–7.42 percentage points as a result. Relevant to this batch as a third,
clearly distinct confound family, repeated-stimulus leakage, as opposed to block/temporal
leakage (Li et al., Palazzo et al.) and subject-identity leakage (this project's main
thesis and category 1), useful for this project to name explicitly as a confound it does
not have (SEED-VIG and STEW do not present repeated discrete stimuli in the relevant sense)
rather than leaving the taxonomy of EEG leakage mechanisms implicit. Verification: title,
full author list, submission date and the 4.46–7.42 percentage-point figure confirmed
against the arXiv abstract page.

**Note on sub-question (a), revisited.** The closing section above concluded that nothing
located in the first search batch attempts a deliberate decomposition of subject-identity
leakage from temporal-adjacency leakage on these or comparable datasets, and that this
project's Experiments 6–7 were, as far as that search could tell, the first such attempt.
This batch does not overturn that conclusion, but it narrows the margin slightly and adds
one real complication worth naming rather than smoothing over. Li et al. (2020) and the
Palazzo et al. (2020) response establish that a temporal/block confound distinct from
subject identity is a recognized, actively litigated failure mode in EEG classification,
but their design holds the dataset's number of subjects fixed and compares block versus
randomized splits within the same subjects' data, which identifies that temporal structure
alone can produce leakage, not how much of a separately measured subject-identity gap
survives once temporal adjacency is removed; it is evidence for one half of the phenomenon,
not a decomposition against the other half, which is the same gap this project's existing
assessment already noted applies to the aperiodic-component fingerprinting literature. Xu et
al.'s watermelon-EEG result (2024) is the cleanest demonstration anywhere in this search that
temporal autocorrelation alone, with no subject whatsoever, produces leakage: strong
support for treating adjacency as a real, independent mechanism worth ruling out, which is
exactly what this project's Experiment 7 does. The one finding that complicates this
project's own framing is Arnau-González et al.'s cross-session biometric result: it shows
that even "subject identity" as a recoverable EEG signature is itself session-dependent,
degrading sharply across recording sessions. This project's Experiment 7 holds subject
identity fixed within a single recording and varies only within-recording temporal adjacency
(contiguous blocks of the same recording assigned to train or test); it does not test
whether the subject-specific signal that survives block-wise assignment would also survive a
genuine across-session or across-day split, since SEED-VIG and STEW are (so far as the
dataset audit establishes) single-session recordings per subject. The project's own language
in docs/project_plan.md ("something tied to the subject specifically is" the surviving mechanism,
with "what exactly that something is... remains open") is consistent with this batch's
findings and should stay exactly that cautious: this batch gives no reason to claim the
surviving signal is a stable, session-independent subject fingerprint, only that it is not
explained by near-epoch temporal adjacency within one recording. No paper located in either
batch runs the specific contiguous-block design of Experiment 7 itself; that remains a
genuine, if narrower than first stated, novelty claim.

## B3: Vigilance/drowsiness EEG: SEED-VIG lineage, PERCLOS, posterior alpha physiology, and
ocular/muscle contamination

This section is the output of a dedicated literature batch (B3 of an eight-batch pass) run
specifically on the SEED-VIG dataset's own source paper and direct follow-ups, other
driver-drowsiness EEG datasets, PERCLOS label-construction methodology and its validation
against subjective or behavioral drowsiness measures, posterior alpha-band physiology and
its relationship to wakefulness, and ocular (EOG) or muscle (EMG) contamination specific to
vigilance-EEG recordings. Category 2 above (Vigilance and drowsiness detection from EEG)
already covers a large share of this exact topic: the Zheng & Lu (2017) SEED-VIG source
paper itself, Wierwille & Ellsworth (1994) on PERCLOS, the DROZY database, a channel-selection
drowsiness study, EEG-Fest on SEED-VIG, and the Kaveh et al. wireless ear-EEG drowsiness
study, and none of that is repeated here.

The Zheng & Lu (2017) SEED-VIG citation already in category 2 was independently re-verified
in this batch directly against the Crossref works record for DOI 10.1088/1741-2552/aa5a98:
title "A multimodal approach to estimating vigilance using EEG and forehead EOG," authors
Wei-Long Zheng and Bao-Liang Lu, *Journal of Neural Engineering*, volume 14, issue 2, article
026017, 2017, IOP Publishing. This matches the existing category-2 entry exactly: venue,
year, article number and DOI all agree, with no sign of an IEEE Transactions on Autonomous
Mental Development citation anywhere in the indexed record. The paper is not currently
present in `paper/references.bib` at all (checked directly against the file), so there is no
discrepancy to flag between the log and the bib file, only an absence, which is a separate,
later step for whoever reconciles the two.

**Ko, W., Oh, K., Jeon, E., & Suk, H.-I. (2020). VIGNet: A Deep Convolutional Neural Network
for EEG-Based Driver Vigilance Estimation.** 2020 8th International Winter Conference on
Brain-Computer Interface (BCI), article 9061668. DOI: 10.1109/BCI48061.2020.9061668. A compact
CNN operating on differential-entropy features extracted per channel and per band, evaluated
on SEED-VIG; one of the more widely cited SEED-VIG follow-ups and a concrete point of
comparison for this project's own feature-based (band-power/differential-entropy) baseline.
Verification: confirmed directly against the Korea University institutional repository record
(pure.korea.ac.kr): all four authors, venue, article number, year, and DOI.

**Siddhad, G., Dey, S., Roy, P. P., & Iwamura, M. (2024, published 2025). Awake at the Wheel:
Enhancing Automotive Safety through EEG-Based Fatigue Detection.** In *Pattern Recognition;
ICPR 2024*, Lecture Notes in Computer Science, part 11, pp. 340–353. DOI:
10.1007/978-3-031-78195-7_23; also arXiv:2408.13929. Introduces NLMDA-Net, a lightweight
network combining EEGNet- and ConvNet-style feature extraction with channel- and
depth-attention modules, reporting 83.71% on SEED-VIG: marginally above the 83.46%/83.15%
figures from TSception variants reported elsewhere in this project's category-1 literature.
Notable because two of its four authors (Siddhad, Roy) are also authors of the Modified
TSception paper already logged under category 1 as the paper this project's RQ1 answers
against; this is the same research group's own earlier SEED-VIG benchmark, under what the
abstract and category-1 entry both describe as a subject-dependent/stratified split protocol,
so it is best read as internal supporting evidence for that group's reported accuracy range
rather than as an independent replication. Verification: confirmed directly against the
Crossref works record for DOI 10.1007/978-3-031-78195-7_23 (title, all four authors,
container title, page range, 2024 conference held in Kolkata with online publication in
2025) and against the arXiv abstract page for the preprint.

**Ma, B.-Q., Li, H., Luo, Y., & Lu, B.-L. (2019). Depersonalized Cross-Subject Vigilance
Estimation with Adversarial Domain Generalization.** 2019 International Joint Conference on
Neural Networks (IJCNN). DOI: 10.1109/IJCNN.2019.8852347. Proposes DG-DANN and a Domain
Residual Network (DResNet) for vigilance estimation on SEED-VIG without using any data from
the unseen target subject, reporting accuracy comparable to methods that do use
target-subject information but with greater stability across subjects. This is a distinct
paper from the Ma, Li, Zheng & Lu (2019) ICONIP "Reducing the Subject Variability of EEG
Signals with Adversarial Domain Generalization" entry already logged under category 7: same
first author and same DResNet architecture name, but a different third author (Yun Luo here,
not Wei-Long Zheng), a different venue (IJCNN vs. ICONIP), a different title, and crucially a
different target task: this one is run directly on SEED-VIG vigilance estimation by the
dataset's own originating lab, making it the most directly relevant subject-independent prior
result on SEED-VIG itself located in this entire literature pass, closer even than the
already-logged EEG-Fest or the category-7 ICONIP paper. Verification: confirmed directly
against the OpenAlex works record for DOI 10.1109/ijcnn.2019.8852347 (title, all four
authors, venue, year), corroborated by the paper's own listing on the BCMI SJTU lab site.

**Zhang, G., & Etemad, A. (2021). Capsule Attention for Multimodal EEG-EOG Representation
Learning with Application to Driver Vigilance Estimation.** *IEEE Transactions on Neural
Systems and Rehabilitation Engineering*, 29, 1138–1149. DOI: 10.1109/TNSRE.2021.3089594; also
arXiv:1912.07812. An LSTM-plus-capsule-attention architecture evaluated on SEED-VIG, using
both EEG and EOG as explicit joint inputs rather than treating EOG only as an artifact to be
removed from EEG: the paper's own text (confirmed directly from the arXiv HTML rendering)
states it uses data from 23 SEED-VIG participants with 17 EEG channels and describes 4 EOG
channels, a different EOG channel count from the 7-channel EOG this project's docs/project_plan.md
records for the raw SEED-VIG release; this is most likely because the 4 figure refers to
processed ocular features (e.g., horizontal/vertical movement and blink components) derived
from the raw EOG rather than a smaller raw channel count, but the discrepancy was not
resolved from the paper text alone and is noted rather than explained away. Directly relevant
to this project's own EOG handling given docs/project_plan.md's methods section discusses artefact
handling for the 7-channel EOG recorded alongside SEED-VIG's EEG. Verification: confirmed
against the Crossref works record for DOI 10.1109/tnsre.2021.3089594 (title, both authors,
journal, volume, pages, year) and the paper's own text via the ar5iv rendering of the arXiv
preprint (dataset description, EOG channel count as stated in the paper).

**Dinges, D. F., Mallis, M. M., Maislin, G., & Powell, J. W. (1998). Evaluation of Techniques
for Ocular Measurement as an Index of Fatigue and as the Basis for Alertness Management.**
Report DOT-HS-808-762, National Highway Traffic Safety Administration, U.S. Department of
Transportation. A controlled 42-hour sleep-deprivation study in which PERCLOS was validated
against the Psychomotor Vigilance Task (PVT) and found to be the single most valid and
reliable of the ocular/behavioral drowsiness measures tested: the specific validation study
behind the "PERCLOS is a valid psychophysiological measure of alertness" claim that underlies
PERCLOS's adoption as the SEED-VIG label, distinct from the already-logged Wierwille &
Ellsworth (1994) report, which developed the PERCLOS algorithm itself rather than validating
it against an independent behavioral measure. Verification: confirmed directly against the
National Transportation Library repository record (rosap.ntl.bts.gov, record dot/2518): title,
all four authors, report number, sponsoring agency, and date. Technical report rather than a
peer-reviewed journal article, so no DOI exists to cross-check. `[VERIFY: government technical
report confirmed via its own repository record, full report text not independently read line
by line]`.

**Simon, M., Schmidt, E. A., Kincses, W. E., Fritzsche, M., Bruns, A., Aufmuth, C., Bogdan,
M., Rosenstiel, W., & Schrauf, M. (2011). EEG Alpha Spindle Measures as Indicators of Driver
Fatigue under Real Traffic Conditions.** *Clinical Neurophysiology*, 122(6), 1168–1178. DOI:
10.1016/j.clinph.2010.10.044. Shows that narrowband alpha-spindle bursts, which are most
prevalent over posterior/occipital scalp regions, increase in several parameters across a
real (not simulated) driving session and give larger effect sizes and better sensitivity and
specificity for fatigue than raw alpha-band power alone. Directly supports docs/project_plan.md's
posterior alpha-band physiology framing, with the caveat that it argues a finer-grained
spindle-based measure outperforms the plain alpha-power summary this project's feature-based
baseline is likelier to compute. Verification: confirmed directly against the Crossref works
record for DOI 10.1016/j.clinph.2010.10.044 (title, all nine authors, journal, volume, issue,
page range, year).

**Santamaria, J., & Chiappa, K. H. (1987). The EEG of Drowsiness.** Demos, New York. ISBN
0939957094. The standard clinical-neurophysiology reference describing the classic scalp
topography of drowsiness onset: occipital alpha decreasing in amplitude and becoming less
regular before disappearing, with residual alpha activity, where present, shifting toward
central and temporal regions rather than remaining purely occipital. This is the foundational
physiological statement, independent of any single dataset, for why posterior/occipital
channels carry the vigilance-relevant alpha signal that SEED-VIG's montage (and this
project's channel-reduction question, RQ2) depends on. Verification: confirmed directly
against the University of Pennsylvania library catalog bibliographic record: title, both
authors, publisher, place, year, page count, and ISBN. A book rather than a peer-reviewed
article; its specific topographic claims are reported here from a secondary search summary
of the catalog listing rather than from having read the book's own text. `[VERIFY: catalog
record (title/authors/publisher/year/ISBN) confirmed directly; the book's internal content
describing alpha topography during drowsiness is reported from a secondary summary, not from
reading the primary text]`.

**Mohammedi, M., Omar, M., & Bouabdallah, A. (2022). Methods for Detecting and Removing
Ocular Artifacts from EEG Signals in Drowsy Driving Warning Systems: A Survey.** *Multimedia
Tools and Applications*, 82(12), 17687–17714. DOI: 10.1007/s11042-022-13822-y. A survey
specifically of EOG/ocular-artifact detection and removal techniques (regression, ICA,
wavelet, blind source separation, and hybrid methods) in the particular context of
drowsy-driving EEG systems, rather than EEG artifact removal generally. The single most
directly on-topic located reference for docs/project_plan.md's point that SEED-VIG records a full
7-channel EOG alongside its 17-channel EEG and that this project's methods section must
address artefact handling explicitly rather than assume it away. Verification: confirmed
directly against the OpenAlex works record for DOI 10.1007/s11042-022-13822-y (title, all
three authors, journal, volume, issue, page range, year).

**Knaut, P., von Wegner, F., Morzelewski, A., & Laufs, H. (2019). EEG-Correlated fMRI of
Human Alpha (De-)Synchronization.** *Clinical Neurophysiology*, 130(8), 1375–1386. DOI:
10.1016/j.clinph.2019.04.715. Already present in `paper/references.bib` (key
`knaut2019alpha`) but absent from this log until now. Reports that alpha oscillation changes
track different levels of wakefulness with a parieto-occipital spatial pattern specifically
linked to drowsiness, using simultaneous EEG-fMRI to localize the alpha desynchronization
response. This is the project's own existing citation for posterior alpha-band physiology and
belongs in this batch's topic area; it is added to the log here for completeness rather than
left to exist only in the bib file. Verification: per the existing bib entry, confirmed
against the PubMed record (title, authors, venue, volume/pages, DOI); full text not
independently re-read in this pass. `[VERIFY: carried from the existing references.bib
verification note: PubMed record confirmed, full text not independently read]`.

**Note on SEED-VIG discrete label thresholds.** Several of the SEED-VIG follow-up papers
surfaced in this batch (the WebSearch summaries behind VIGNet, NLMDA-Net, and others)
describe SEED-VIG's PERCLOS label as already discretized into three classes, alert,
semi-fatigue (or "tired"), and fatigue (or "drowsy"), typically at PERCLOS thresholds of 0.35
and 0.7. This is a downstream convention used by papers built on top of the dataset, not a
property of the raw PERCLOS label itself, which `docs/dataset_audit.md` should be the
authority on for whether SEED-VIG's own released label is continuous or pre-discretized; this
note flags the convention for cross-checking against that audit rather than asserting which
is correct.

## B4: Mental workload EEG: STEW follow-ups, MATB-II/multitasking datasets, and self-report
workload-rating validity

This section is the output of a dedicated literature batch (B4 of an eight-batch pass) run
specifically on the STEW dataset's own source paper and its direct follow-ups, MATB-II and
other multitasking-based EEG workload datasets (COG-BCI and comparable public releases),
the validity of self-report workload ratings (NASA-TLX and similar subjective scales) as
ground truth (including the between-subject scale-use inconsistency problem this project's
own rating-vs-lo/hi framing comparison bears on directly) and EEG mental-workload
classification benchmark/survey papers.

The STEW source paper (Lim, W. L., Sourina, O., & Wang, L. P. (2018). STEW: Simultaneous
Task EEG Workload Data Set. *IEEE Transactions on Neural Systems and Rehabilitation
Engineering*, 26(11), 2106–2114) and the COG-BCI database paper (Hinss, M. F., Jahanpour,
E. S., Somon, B., Pluchon, L., Dehais, F., & Roy, R. N. (2023). COG-BCI Database: A
Multi-Session and Multi-Task EEG Cognitive Dataset for Passive Brain-Computer Interfaces.
*Scientific Data*, 10, 85) were both checked against this exact batch's search results and
confirmed already present in the log, in full, under category 1 and category 3 respectively
(the STEW entry carrying the 69%/kappa-0.46 figure this project treats as evidence of a modest
honest baseline; the COG-BCI entry carrying its 29-participant, 3-session, 4-task BIDS
design). Neither is repeated here.

**Hart, S. G., & Staveland, L. E. (1988). Development of NASA-TLX (Task Load Index): Results
of Empirical and Theoretical Research.** In P. A. Hancock & N. Meshkati (Eds.), *Human
Mental Workload*, Advances in Psychology, vol. 52, pp. 139–183. North-Holland/Elsevier. DOI:
10.1016/S0166-4115(08)62386-9. The original NASA-TLX paper: a multi-year program across 16
experiments (simple cognitive and manual-control tasks through aircraft simulation) deriving
a six-dimension weighted workload rating, explicitly designed so that each rater's own
weighting of the six dimensions (mental demand, physical demand, temporal demand, own
performance, effort, frustration) differs from every other rater's; meaning NASA-TLX was
built from the outset to let each person define workload on their own terms rather than
against a shared external anchor. This is the foundational source for every subsequent
self-report workload scale discussion in this batch, including the already-logged STEW
paper's own 1–9 self-rating procedure. Verification: confirmed via multiple corroborating
bibliographic listings (Wikipedia's NASA-TLX page, the NASA Ames Human Systems Integration
publications page hosting the original PDF, and several independent citation-index records)
giving identical title, authors, volume, page range and DOI; the Crossref API itself did not
return a resolvable record for this specific legacy Elsevier DOI string in this pass, so the
DOI is reported as the one universally cited rather than independently resolved against
Crossref. `[VERIFY: DOI and full citation corroborated across several independent secondary
listings including the publisher's own Advances in Psychology series record and the
author's host institution; not independently resolved via the Crossref API directly]`.

**de Winter, J. C. F. (2014). Controversy in Human Factors Constructs and the Explosive Use
of the NASA-TLX: A Measurement Perspective.** *Cognition, Technology & Work*, 16(3),
289–297. Argues that NASA-TLX's near-universal adoption (de Winter counts an "explosive"
citation trajectory) outpaced critical scrutiny of what it actually measures, that workload
is better treated as an operational, predictive construct than as a directly observable
empirical quantity, and that the field has not iteratively corrected the measure's known
validity problems the way a mature measurement practice would. Directly relevant to this
project's own caution (docs/project_plan.md section 5: "it measures correlates of self-reported... states")
about not overclaiming what a self-report workload label actually licenses a model to learn;
provoked a published response (Eichinger & Bengler, same volume and issue, pp. 307–310) that
this entry notes but does not log separately, since it is a commentary rather than independent
evidence. Verification: title, author, journal, volume, issue and page range confirmed via
corroborating institutional listings (TU Delft research repository record and TUM's FIS
publication portal, both giving identical bibliographic detail); the Springer DOI
(10.1007/s10111-014-0303-7, the pattern consistent with the volume/issue) was not
independently resolved against the publisher page in this pass. `[VERIFY: bibliographic
detail confirmed via two independent institutional repository records; Springer DOI inferred
from the standard series pattern and volume/issue, not independently resolved against the
publisher page]`.

**King, G., Murray, C. J. L., Salomon, J. A., & Tandon, A. (2003). Enhancing the Validity and
Cross-Cultural Comparability of Measurement in Survey Research.** *American Political
Science Review*, 97(4), 567–583. The canonical general statement, from survey methodology
rather than EEG or ergonomics, of exactly the problem this project's docs/project_plan.md names in
passing for workload ratings: that respondents interpret and use identical ordinal
self-report scales differently from one another, so that a given numeric response is not
directly comparable across people, and that this incomparability can be measured and
partially corrected using anchoring vignettes (fixed hypothetical scenarios rated on the same
scale, whose true severity is invariant across respondents even though reported severity is
not). This is outside the EEG/workload literature entirely but is the most rigorous and most
cited treatment located anywhere in this search of the specific mechanism behind "one
person's 7 may not equal another's 7": directly relevant to how this project should frame
STEW's 1–9 self-rating as a label, and to why a coarser lo/hi split of the same rating might
be more robust to exactly this kind of between-subject miscalibration than using the raw
1–9 value as a regression target or a finely stratified class boundary. Verification:
confirmed via the Cambridge Core abstract page (matching title, all four authors, journal,
and the vignette methodology described in the abstract) and independently corroborated by an
IDEAS/RePEc bibliographic record giving identical volume, issue and page range (97(4),
567–583, 2003); the exact DOI was not independently resolved against Crossref in this pass,
and one secondary source miscited the issue/page as 98(1):191–207, which this entry does not
use, having found the Cambridge/RePEc pairing more directly corroborated. `[VERIFY: title,
authors, journal, volume, issue and pages confirmed via two independent corroborating
records; DOI not independently resolved, and a conflicting secondary citation to a different
issue/page range was found and deliberately rejected in favor of the better-corroborated one]`.

**Raufi, B., & Longo, L. (2022). An Evaluation of the EEG Alpha-to-Theta and Theta-to-Alpha
Band Ratios as Indexes of Mental Workload.** *Frontiers in Neuroinformatics*, 16, article
861967. DOI: 10.3389/fninf.2022.861967; also arXiv:2202.12937. Uses the STEW dataset
directly (the same 48-subject, rest-versus-SIMKAP raw EEG release this project uses) to
test whether frontal/parietal alpha-to-theta and theta-to-alpha band-power ratios can
discriminate self-reported workload, training logistic regression, SVM and decision-tree
classifiers on band-ratio-derived features. This is a direct STEW follow-up of the kind this
batch's topic specifically asks for, and a useful point of comparison for this project's own
feature-based baseline (band power plus gradient-boosted tree) since it works from a closely
related feature family on the identical dataset. The paper's own evaluation protocol (random
train/test split over pooled epochs, not stated as subject-independent) was not independently
re-verified in this pass beyond what the abstract states, so whether it shares the pooled-split
leakage this project's RQ1 targets is noted as likely but unconfirmed. Verification: confirmed
directly against the Frontiers publisher page and the arXiv abstract page (title, both
authors, journal, volume, article number, DOI, submission date).

**Roy, R. N., Hinss, M. F., Darmet, L., Ladouce, S., Jahanpour, E. S., Somon, B., Xu, X.,
Drougard, N., Dehais, F., & Lotte, F. (2022). Retrospective on the First Passive
Brain-Computer Interface Competition on Cross-Session Workload Estimation.** *Frontiers in
Neuroergonomics*, 3, article 838342. DOI: 10.3389/fnrgo.2022.838342; PMC10790860. Reports on
a public competition built around MATB-II mental-workload EEG recorded from 15 participants
across three sessions seven days apart, three workload levels per session, with training and
test splits released on Zenodo together with example code: a direct precedent for
cross-session (rather than cross-subject) evaluation of a workload classifier. Four of this
paper's ten authors (Hinss, Jahanpour, Somon, Dehais, Roy: specifically Hinss, Jahanpour,
Somon, Dehais and the shared senior author R. N. Roy) overlap with the already-logged COG-BCI
Scientific Data paper, and the competition's underlying recordings are an earlier public
release from the same MATB-II/N-Back/PVT/Flanker research program that was later consolidated
and expanded into the COG-BCI database; this entry is kept separate from the COG-BCI log entry
because its contribution is the competition and its cross-session evaluation design, not the
dataset release itself, and because the participant count (15 competition participants versus
COG-BCI's 29) and session structure described here do not line up with COG-BCI's own numbers
closely enough to treat them as simply the same release under two citations without having
reconciled that directly. Relevant to this project both as a second MATB-II-based workload
dataset lineage and as a rare instance of a published, intentionally cross-session (not
cross-subject) partitioning benchmark in this literature: a partitioning axis this project's
own design does not test, since SEED-VIG and STEW are single-session recordings per subject.
Verification: confirmed directly against the Frontiers full-text article page (title, all ten
authors, journal, volume, article number, DOI) and the PMC record.

**Kingphai, K., & Moshfeghi, Y. (2025). Mental Workload Assessment Using Deep Learning Models
from EEG Signals: A Systematic Review.** *IEEE Transactions on Cognitive and Developmental
Systems*, 17(1), 40–60. DOI: 10.1109/TCDS.2024.3460750. A systematic review of deep-learning
approaches to EEG-based mental workload classification, organizing the literature by five
distinct evaluation types (within-subject, cross-subject, cross-session, cross-task, and
combined cross-task-and-subject) which is itself a useful external confirmation that this
project's subject-dependent-versus-subject-independent axis is one of several evaluation
dimensions this field has started to name explicitly rather than one this project invented.
The most directly relevant benchmark/survey paper located in this batch. Verification:
confirmed via the OpenAlex works record for DOI 10.1109/TCDS.2024.3460750 (title, both
authors, journal, and publication year) and the open-access University of Strathclyde
repository copy (Strathprints record 90686, giving the identical title and author names,
Kunjira... corrected to Kingphai, and Yashar Moshfeghi, both of the NeuraSearch Laboratory,
University of Strathclyde); the exact volume/issue/page range (17(1), 40–60) was reported by
a search summary rather than read directly off the IEEE Xplore page. `[VERIFY: title,
authors, journal and DOI confirmed via OpenAlex and the authors' own institutional
repository; volume/issue/page numbers not independently confirmed against the IEEE Xplore
page itself]`.

**Pušica, M., Mijović, B., Leva, M. C., & Gligorijević, I. (2025). Machine Learning
Performance in EEG-Based Mental Workload Classification Across Task Types: A Systematic
Review.** *Frontiers in Neuroergonomics*, article 1621309. DOI: 10.3389/fnrgo.2025.1621309;
PMC12477150. The first systematic review specifically comparing ML model performance across
task-type categories (single-task subjectively rated, single-task objectively rated,
multitasking) rather than across architectures, and reports that classification accuracy
drops specifically for multitasking studies using quantitative task-load ground truth
compared to studies using subjective workload ratings: a finding that bears directly on this
project's own comparison of STEW's rating-based versus lo/hi label framings, since it suggests
the choice of ground-truth type (quantitative task difficulty versus subjective self-report),
not only the choice of task structure, moves reported performance in this literature
generally. Shares a lead author (Miloš Pušica) with the already-logged Pušica et al. (2024,
*Brain Sciences*) MATB-II classification paper under category 3; that is a different paper
(a primary classification study, not a review) by the same author and is not a duplicate.
Verification: confirmed directly against the PMC full-text record PMC12477150 and the
Frontiers publisher page (title, all four authors, journal, DOI, and the multitasking/
quantitative-versus-subjective-ground-truth finding quoted above).

**Siddhad, G., Gupta, A., Dogra, D. P., & Roy, P. P. (2024). Efficacy of Transformer Networks
for Classification of EEG Data.** *Biomedical Signal Processing and Control*, 87(Part B),
article 105488. A transformer classifier applied directly to raw STEW EEG without
hand-engineered features, reporting 95.28% accuracy for two workload levels and 88.72% for
three, under what the abstract describes as training and testing on the same pooled-subject
dataset: the same subject-dependent protocol pattern this project's RQ1 is built to
interrogate. Two of its four authors (Siddhad, Roy) are also authors of the already-logged
Modified TSception paper (category 1, the paper this project's RQ1 answers against) and the
already-logged NLMDA-Net paper (batch B3); this is a third STEW/SEED-VIG benchmark from
materially the same research group, reinforcing the B3 observation that a small number of
groups are responsible for a large share of the high-accuracy numbers in this specific
literature, all under protocols that read as subject-dependent. Verification: title, all
four authors, journal, volume, part and article number confirmed via corroborating
bibliographic search results (title and venue matched independently across two secondary
listings); the DOI itself was not independently resolved against Crossref or ScienceDirect
in this pass. `[VERIFY: title, authors, journal, volume and article number corroborated via
independent secondary listings; DOI not independently resolved against the publisher
record]`.

**Siddhad, G., Roy, P. P., & Kim, B.-G. (2024). Neural Networks Meet Neural Activity:
Utilizing EEG for Mental Workload Estimation.** arXiv:2408.13930. A customized ConvNeXt
architecture for STEW workload classification, reporting 95.76% binary and 95.11%
multi-class accuracy, again on STEW's pooled subject set and again sharing two authors
(Siddhad, Roy) with the Modified TSception, NLMDA-Net and transformer-network papers above:
a fourth instance of the same small group's pattern of high pooled-split STEW numbers.
Verification: confirmed against the arXiv abstract page (title, all three authors, the
95.76%/95.11% figures, and the STEW dataset identification); no peer-reviewed publication
venue was located for this preprint in this pass. `[VERIFY: preprint only; no peer-reviewed
venue found, and the publication was located only via its arXiv listing, not independently
cross-checked against a second index]`.

**Note on self-report workload-rating validity, specific to this project's framing
comparison.** The three general-methodology items above (Hart & Staveland; de Winter; King,
Murray, Salomon & Tandon) were sought out specifically because docs/project_plan.md's refined thesis
rests partly on STEW's 1–9 rating being a noisier, harder-to-use ground truth than its lo/hi
rest-versus-task label, and because that difference in honest subject-independent accuracy
(the project's "most quotable" finding) is exactly the kind of result the between-subject
scale-use literature would predict: if different subjects anchor "5" or "7" on a 1–9 workload
scale differently, a classifier trained to predict the raw rating value, or even a stratified
multi-class version of it, inherits that between-subject inconsistency as irreducible label
noise, while a binary rest-versus-task label does not depend on any subject's internal
calibration of a numeric scale at all; it depends only on which condition a subject was
actually in. None of the three items locates this exact argument made about STEW or any EEG
workload dataset specifically; King, Murray, Salomon & Tandon's anchoring-vignette machinery
is the only one of the three that offers a concrete empirical method (rather than only a
conceptual critique) for measuring how much of this miscalibration exists in a given sample,
and STEW's own protocol does not appear to include anything resembling an anchoring vignette
that would let this project separate true between-subject differences in experienced workload
from differences in how subjects used the 1–9 scale. This remains a reasonable interpretive
hypothesis for why lo/hi outperforms the rating framing under honest partitioning, supported
by established general survey-methodology theory, but not a claim this project has direct
STEW-specific evidence for beyond the accuracy gap itself; docs/project_plan.md's own text is already
appropriately cautious on this point and this batch found nothing that would justify stating
it more strongly.

## B5: Cross-subject methods for EEG/BCI: alignment, domain adaptation, and test-time adaptation

This section is the output of a dedicated literature batch (B5 of an eight-batch pass) run
specifically on per-subject normalization and standardization, Euclidean and Riemannian
alignment and re-centering of EEG covariance matrices across subjects, CORAL and other
domain-adaptation techniques applied to EEG, adversarial subject-invariance training beyond
the Ma, Li, Luo & Lu (2019) and Ma, Li, Zheng & Lu (2019) DResNet papers already logged under
categories 1, 3 and B3/7, domain generalization for BCI more broadly, and test-time
adaptation for EEG classifiers. None of the nine works below duplicates anything in the
existing log; the closest adjacent entries (Özdenizci et al.; Ma, Li, Zheng & Lu; Zhao et al.;
Klein, Minakowski & Sager; Mahapatra) are cross-referenced rather than repeated.

**He, H., & Wu, D. (2020). Transfer Learning for Brain-Computer Interfaces: A Euclidean Space
Data Alignment Approach.** *IEEE Transactions on Biomedical Engineering*, 67(2), 399–410.
DOI: 10.1109/TBME.2019.2913914; also arXiv:1808.05464. The original Euclidean Alignment (EA)
paper: aligns each subject's EEG trial covariance to a common reference directly in Euclidean
space, unsupervised, with no label information from the new subject and very low
computational cost, reporting improved motor-imagery and ERP transfer over an unaligned
baseline and over a Riemannian-space alignment competitor. This is the foundational
reference-point method for per-subject covariance alignment named directly in this batch's
topic description. Verification: confirmed against the arXiv abstract page (title, both
authors, submission/revision dates, full abstract) and the Crossref works record for DOI
10.1109/TBME.2019.2913914 (journal, volume, issue, pages, year).

**Zanini, P., Congedo, M., Jutten, C., Said, S., & Berthoumieu, Y. (2018). Transfer Learning:
A Riemannian Geometry Framework with Applications to Brain-Computer Interfaces.** *IEEE
Transactions on Biomedical Engineering*, 65(5), 1107–1116. DOI: 10.1109/TBME.2017.2742541.
Introduces Riemannian re-centering of subject covariance matrices (transporting each
subject's class-covariance set so its geometric mean coincides with the identity matrix) as
a transfer-learning preprocessing step for BCI, the foundational Riemannian-alignment method
this batch's topic names alongside Euclidean Alignment. Verification: confirmed against the
Crossref works record for the resolved DOI (title, all five authors, journal, volume, issue,
pages, year); an initially guessed DOI for this title resolved to a different paper (Rodrigues
et al., immediately below) and was discarded once the mismatch was found, rather than used
uncorrected.

**Rodrigues, P. L. C., Jutten, C., & Congedo, M. (2019). Riemannian Procrustes Analysis:
Transfer Learning for Brain-Computer Interfaces.** *IEEE Transactions on Biomedical
Engineering*, 66(8), 2390–2401. DOI: 10.1109/TBME.2018.2889705. Extends Zanini et al.'s
re-centering with rescaling and rotation steps (full Procrustes matching of each subject's
covariance distribution onto a common reference) so that a classifier trained on source
subjects transfers to a target subject with little or no labeled target data. The direct
methodological successor to Zanini et al. above and the version of Riemannian alignment most
often cited as the current reference method. Verification: confirmed against the Crossref/
OpenAlex works record (title, all three authors, journal, volume, issue, pages, year).

**He, H., & Wu, D. (2020). Different Set Domain Adaptation for Brain-Computer Interfaces: A
Label Alignment Approach.** *IEEE Transactions on Neural Systems and Rehabilitation
Engineering*, 28(5), 1091–1108 (per publisher indexing; exact pages not independently
re-confirmed beyond the arXiv/IEEE record below). Also arXiv:1912.01166. Proposes Label
Alignment (LA), a complementary preprocessing step to Euclidean Alignment that reshapes each
class's trials toward a common reference using as few as one labeled target-domain sample per
class, explicitly built for the case where source and target domains have different label
sets. The named companion method to Euclidean Alignment in this batch's topic description.
Verification: confirmed against the arXiv abstract page (title, both authors, submission date
3 Dec 2019, final revision 10 Mar 2020, abstract content, IEEE TNSRE 2020 publication stated
in secondary indexing). `[VERIFY: publication in IEEE TNSRE 2020 and the specific volume/
issue/page range corroborated via secondary indexing rather than the IEEE Xplore page itself]`.

**Zhong, X. C., Wang, Q., Liu, D., Liao, J. X., Yang, R., Duan, S., Ding, G., & Sun, J.
(2023). A Deep Domain Adaptation Framework with Correlation Alignment for EEG-Based Motor
Imagery Classification.** *Computers in Biology and Medicine*, 163, article 107235. DOI:
10.1016/j.compbiomed.2023.107235. A two-stage deep network that extracts features from raw
motor-imagery EEG and then aligns the covariance (second-order statistics) of source and
target feature distributions via correlation alignment (CORAL), reporting 92.9% within-
session, 0.761 kappa cross-session, and 83.3% cross-subject accuracy for two-class motor
imagery. This is the direct CORAL-for-EEG application this batch's topic names, and the
cross-subject figure is a useful external data point for how much a CORAL-style second-order
alignment narrows (but, per the paper's own numbers, does not eliminate) a cross-subject gap
relative to within-session performance on a different EEG task than this project's. Verification:
confirmed against the authors' institutional publication record (Harbin Institute of
Technology, via its research-information-system page) giving title, all eight authors,
journal, volume, article number, DOI, and year; the publisher page (ScienceDirect) itself was
not independently opened. `[VERIFY: bibliographic detail confirmed via the lead institution's
own research-information-system record rather than the ScienceDirect publisher page directly]`.

**Bleuzé, A., Mattout, J., & Congedo, M. (2022). Tangent Space Alignment: Transfer Learning
for Brain-Computer Interface.** *Frontiers in Human Neuroscience*, 16, article 1049985. DOI:
10.3389/fnhum.2022.1049985. Proposes Tangent Space Alignment (TSA), a further Riemannian-
geometry transfer method evaluated by running transfer learning between every possible
source/target subject pair across 18 public BCI databases (349 subjects total, spanning ERP,
motor-imagery and SSVEP paradigms) and comparing against classical within-subject
cross-validation and against Riemannian Procrustes Analysis (the Rodrigues et al. method
above). The largest-scale head-to-head comparison of a Riemannian alignment method against
both a pooled/within-subject baseline and a competing alignment method located in this batch.
Verification: confirmed against the Frontiers publisher full-text page (title, all three
authors, journal, volume, article number, DOI, year, the 18-database/349-subject evaluation
design, and the comparison against classical cross-validation and RPA).

**Licona Muñoz, R., Guetschel, P., Bruin, J., Yilmaz, E., & Brouwer, A.-M. (2026). Local
Geometric Consistency for Cross-Subject EEG Transfer Learning.** NAT 2026 (Fifth
Neuroadaptive Technology Conference), Berlin. Introduces LGC-RCT, an unsupervised
transductive method combining Riemannian Centering Transformation (re-centering each
subject's covariance matrices toward the identity, in the lineage of Zanini et al. above)
with a Local Geometric Consistency smoothing step over temporally neighboring covariance
matrices, evaluated with an explicit leave-one-subject-out protocol on binary mental-workload
classification from 34 UAV-supervision pilots (about 77.7% accuracy, alpha band, K=10) and,
as a preliminary secondary test without dataset-specific tuning, on DEAP valence/arousal
classification. This is the single closest work located in this entire search to this
project's deferred N3 direction: it is a Riemannian subject-alignment method, evaluated under
leave-one-subject-out specifically on a binary mental-workload task structurally identical in
spirit to STEW's lo/hi framing, though on a different dataset (UAV-pilot workload, not STEW)
and without a reported pooled-split comparison arm to measure the leakage gap against directly.
Verification: confirmed via the method's own PyPI package description (fetched directly as
project metadata, not a secondary summary): paper title, all five authors, venue and year,
method description, and the specific evaluation datasets, protocol and accuracy figures
quoted above. `[VERIFY: confirmed via the package's own self-hosted project description on
PyPI; the NAT 2026 conference proceedings themselves were not independently located or opened,
so the venue and page/session details are taken on the authors' own description rather than
an independently indexed proceedings record]`.

**Li, S., Wang, Z., Luo, H., Ding, L., & Wu, D. (2024). T-TIME: Test-Time Information
Maximization Ensemble for Plug-and-Play BCIs.** arXiv:2412.07228. Proposes T-TIME, described
by its authors as the first test-time adaptation method for calibration-free, plug-and-play
EEG-based BCIs: it initializes an ensemble of classifiers from Euclidean-aligned source-
subject data, then updates each classifier online as unlabeled test trials arrive from a new
user, via conditional entropy minimization and adaptive marginal-distribution regularization,
reporting improvement over roughly 20 prior transfer-learning approaches across three
motor-imagery datasets. The clearest test-time-adaptation example located for EEG, the
specific technique this batch's topic names alongside alignment and domain adaptation.
Verification: confirmed against the arXiv abstract page (title, all five authors, submission
date 10 Dec 2024, full abstract content).

**Note on the closest prior-art match to this project's deferred N3 direction.** Of the nine
works above, Licona Muñoz et al.'s LGC-RCT (2026) is the one that should be named without
hedging as the closest hit: it is a subject-invariance (Riemannian alignment) method,
evaluated with leave-one-subject-out specifically on a binary workload-classification task.
It is not, however, a full match to what N3 would need: it does not report a matched pooled-
split accuracy figure alongside its LOSO figure, so it demonstrates that a Riemannian-aligned
LOSO classifier reaches a given accuracy, not how much of a leakage-style pooled-vs-disjoint
gap that alignment step closes, which is the exact quantity this project's own leakage ladder
(Experiments 1, 6 and 7 in `docs/results.md`) measures and that N3 would need a comparable
number for. The already-logged Ma, Li, Luo & Lu (2019) DG-DANN/DResNet paper remains the
closest hit run directly on SEED-VIG itself (category B3); LGC-RCT is closer in mechanism
(explicit Riemannian re-centering rather than adversarial feature learning) and closer in
task structure (binary workload, not continuous vigilance) but further in dataset (UAV-pilot
workload and DEAP, not STEW or SEED-VIG). Neither paper, nor any other located in this batch,
runs the specific comparison N3 would require: the same model and features evaluated both
with and without a subject-invariance method, under both a pooled-split and a leakage-aware
split, on SEED-VIG or STEW specifically. That remains open.

## B6: Calibration budget and few-shot BCI

This section is the output of a dedicated literature batch (B6 of an eight-batch pass) run
specifically on empirical studies that report BCI/EEG classifier performance as a function of
the amount of labeled target-subject calibration data, zero-calibration approaches,
unsupervised versus supervised calibration strategies, and any paper that plots or tabulates
an explicit calibration curve (accuracy against calibration-set size) for EEG specifically.
This is distinct from B5's topic (Riemannian/Euclidean alignment, CORAL, test-time adaptation
as mechanisms) and from category 6's existing entries (EEG-Fest, Özdenizci et al., Klein/
Minakowski/Sager, the UTS subject-transfer paper, and the calibration-free test-time
adaptation paper arXiv:2511.22030); none of those five is repeated here. Of the ten works
below, several come from the classical Berlin BCI (zero-training P300/motor-imagery) lineage
that predates and motivates the later alignment-based literature already logged, and several
report an explicit sweep of calibration-set size rather than only a before/after comparison.

**Krauledat, M., Tangermann, M., Blankertz, B., & Müller, K.-R. (2008). Towards Zero Training
for Brain-Computer Interfacing.** *PLoS ONE*, 3(8), e2967. DOI: 10.1371/journal.pone.0002967;
PMC2500157. Determines prototypical spatial filters from a library of previous sessions'
recordings and applies them to a new session with no calibration measurement at all,
reporting no loss of classification performance relative to a conventionally calibrated
motor-imagery BCI in online experiments. This is the foundational zero-training BCI result:
the zero-calibration endpoint this batch's topic names explicitly, and the oldest work located
in this entire log addressing the calibration-budget question at all. Verification: confirmed
directly against the PMC full-text record (PMC2500157) and the PLOS ONE DOI (title, all four
authors, journal, volume, issue, article number).

**Fazli, S., Popescu, F., Danóczy, M., Blankertz, B., Müller, K.-R., & Grozea, C. (2009).
Subject-Independent Mental State Classification in Single Trials.** *Neural Networks*, 22(9),
1305–1312. Constructs an ensemble of subject-specific spatial/temporal filters from a large
database of 45 subjects' motor-imagery recordings, then sparsifies the ensemble with
l1-regularized regression so the final classifier generalizes to entirely new subjects with no
subject-specific calibration: a second, independent zero-training result from the same
research group and period as Krauledat et al. above, this time built around cross-subject
ensembling rather than session-to-session filter reuse. Verification: confirmed via the
authors' own institutional bibliographic record (doc.ml.tu-berlin.de, entry
FazPopDanBlaMueGro09): title, all six authors, journal, volume, issue, page range, year.
`[VERIFY: bibliographic detail confirmed via the authors' own institutional listing; the
Neural Networks publisher page (ScienceDirect) and DOI not independently resolved in this
pass]`.

**Lotte, F., & Guan, C. (2010). Learning from Other Subjects Helps Reducing Brain-Computer
Interface Calibration Time.** *2010 IEEE International Conference on Acoustics, Speech and
Signal Processing (ICASSP)*, Dallas, TX. Regularizes Common Spatial Patterns and Linear
Discriminant Analysis using data automatically selected from other subjects, and shows the
resulting classifier significantly outperforms a standard subject-specific BCI design
specifically when the amount of data available from the target subject is small: the
calibration-time axis in this comparison is exactly the quantity this project's deferred N2
direction would sweep. Verification: confirmed directly against the paper's PDF hosted on the
corresponding author's own institutional page (personal.ntu.edu.sg/ctguan): title, both
authors, venue, year, and the small-target-data framing quoted above.

**Wu, D. (2017, in press). Online and Offline Domain Adaptation for Reducing BCI Calibration
Effort.** *IEEE Transactions on Human-Machine Systems*. arXiv:1702.02897. Proposes online and
offline weighted adaptation regularization (wAR) to minimize the amount of labeled
subject-specific EEG required for single-trial ERP calibration, reporting that both variants
significantly outperform competing algorithms across three EEG headsets on a visually evoked
oddball task, with source-domain selection additionally cutting computation by roughly half.
Directly on this batch's topic: the quantity being minimized is explicitly the labeled
calibration-data requirement, not only downstream accuracy. Verification: confirmed against
the arXiv abstract page (title, sole author, submission date, abstract content, the three-
headset oddball-task description). `[VERIFY: arXiv preprint confirmed directly; the final IEEE
Transactions on Human-Machine Systems volume, issue and page numbers were not independently
resolved against IEEE Xplore in this pass]`.

**Wu, D., Lawhern, V. J., Hairston, W. D., & Lance, B. J. (2018, journal version; arXiv
preprint 2017). Switching EEG Headsets Made Easy: Reducing Offline Calibration Effort Using
Active Weighted Adaptation Regularization.** arXiv:1702.02906. Combines weighted adaptation
regularization with active learning (active weighted adaptation regularization, AwAR) so that
only the most informative trials from a new EEG headset need to be labeled to recalibrate an
ERP classifier, reporting that AwAR reaches a given accuracy with fewer labeled samples from
the new headset than competing methods, and reaches higher accuracy than those methods at a
matched number of labeled samples. A direct headset-switching instance of the calibration-size
curve this batch's topic asks for, complementary to Wu (2017) above (same lead author,
different source of domain shift: headset rather than session). Verification: confirmed
against the arXiv abstract page (title, all four authors, abstract content, the
active-learning/AwAR mechanism and headset-switching evaluation design). `[VERIFY: arXiv
preprint confirmed directly; the stated journal venue and year were not independently resolved
against a publisher record in this pass]`.

**Hübner, D., Verhoeven, T., Schmid, K., Müller, K.-R., Tangermann, M., & Kindermans, P.-J.
(2017). Learning from Label Proportions in Brain-Computer Interfaces: Online Unsupervised
Learning with Guarantees.** *PLoS ONE*, 12(4), e0175856. Introduces learning from label
proportions (LLP) as an unsupervised ERP decoder that requires no calibration data at all and
is theoretically guaranteed to converge toward the optimal supervised decoder given enough
unlabeled online data, reporting 84.5% mean character-spelling accuracy online across twelve
subjects with zero prior calibration, about three minutes of unlabeled data sufficed for
near-perfect decoding in simulation. This is the clearest unsupervised-versus-supervised
calibration-strategy comparison located in this batch, and a theoretically grounded
alternative to the zero-training filter-reuse approach of Krauledat et al. above.
Verification: confirmed via the DOAJ-indexed PLOS ONE record and the TU Berlin institutional
repository entry (depositonce.tu-berlin.de): title, all six authors, journal, volume, issue,
article number, and the 84.5%/twelve-subject/three-minute figures.

**Giles, J., Ang, K. K., Phua, K. S., & Arvaneh, M. (2022). A Transfer Learning Algorithm to
Reduce Brain-Computer Interface Calibration Time for Long-Term Users.** *Frontiers in
Neuroergonomics*, 3, article 837307. DOI: 10.3389/fnrgo.2022.837307; PMC10790953. Introduces
r-KLwDSA, which linearly aligns a returning user's previous-session EEG to the few trials
available in the current session and fuses them via a weighting mechanism before calibration,
validated across 11 stroke patients over 18 BCI sessions each. Reports a mean classification-
accuracy improvement of over 4 percentage points relative to a session-specific baseline
specifically when as few as two labeled trials per class are available from the current
session, with the largest gains (around 10 points) concentrated in sessions whose
session-specific baseline accuracy was below 60%. This is the single most literal
calibration-budget sweep located in this entire search, an explicit, quantified accuracy
comparison at a near-minimal calibration-set size (two trials per class) against a
same-session-only baseline, though on motor-imagery BCI for stroke rehabilitation, not
vigilance or workload. Verification: confirmed directly against the PMC full-text record
(PMC10790953) and the Frontiers publisher page (title, all four authors, journal, volume,
article number, DOI, the 11-patient/18-session design, and the two-trials-per-class/4-point
and 60%/10-point figures).

**Kim, D.-Y., Han, D.-K., & Shin, H.-B. (2022). Calibration-Free Driver Drowsiness
Classification Based on Manifold-Level Augmentation.** arXiv:2212.13887. Proposes a
calibration-free framework for EEG-based driver-drowsiness classification that increases the
diversity of source-domain features via manifold-level augmentation rather than collecting any
target-subject calibration data, addressing the inter- and intra-subject EEG variability that
otherwise necessitates calibration. This is the one vigilance-adjacent (drowsiness) entry in
this batch, and it sits at the zero-calibration endpoint of the budget spectrum rather than
reporting a sweep across calibration-set sizes: see the closing note below on how it relates
to this project's deferred N2 direction specifically. Verification: confirmed directly against
the arXiv abstract page (title, all three authors, submission date 14 Dec 2022, abstract
content and stated problem/method).

**Hong, J., Mackellar, G., & Ghane, S. (2025). SpellerSSL: Self-Supervised Learning with P300
Aggregation for Speller BCIs.** arXiv:2509.19401; NeurIPS 2025 workshop contribution ("Data on
the Brain & Mind"). Pretrains a 1D U-Net backbone with self-supervised masked reconstruction
on cross-domain and in-domain EEG, then fine-tunes a lightweight classifier head for
subject-specific P300 detection, reporting that in-domain self-supervised pretraining combined
with P300-response aggregation reduces the labeled calibration data required by 60% while
maintaining comparable character-recognition accuracy, and reaches 94% character recognition
with only 7 stimulus repetitions on the public BCI Competition II-B dataset. A second,
2025-dated instance of an explicit calibration-size reduction figure, on a different EEG
paradigm (P300 spelling) from Giles et al. above. Verification: confirmed against the arXiv
abstract page and the NeurIPS 2025 virtual proceedings listing (title, all three authors,
Emotiv Research affiliation, the 60% calibration-reduction and 94%/7-repetition figures).

**Liu, D., Chen, Z., Luo, J., Lian, S., & Wu, D. (2025). MIRepNet: A Pipeline and Foundation
Model for EEG-Based Motor Imagery Classification.** arXiv:2507.20254. The first EEG foundation
model built specifically for the motor-imagery paradigm, combining a neurophysiologically
informed channel-template preprocessing pipeline (adaptable to arbitrary electrode
configurations) with hybrid self-supervised masked-token-reconstruction and supervised
pretraining; reports rapid, accurate adaptation to novel downstream motor-imagery subjects and
tasks using fewer than 30 trials per class, evaluated across five public motor-imagery
datasets against both specialized and general-purpose EEG models. The clearest located
instance of a foundation-model calibration curve stated directly in trials-per-class terms,
the same unit this project's deferred N2 direction (0/1/5/10/30 epochs) would use. The senior
author, Dongrui Wu, is the same author as the two Wu calibration-effort papers above, making
this his most recent contribution to the same calibration-budget question, now via pretraining
rather than domain adaptation. Verification: confirmed against the arXiv abstract page (title,
all five authors, the <30-trials-per-class figure, the five-dataset evaluation).

**Note on the closest prior-art match to this project's deferred N2 direction.** None of the
ten works above runs a vigilance- or workload-specific calibration-size sweep of the kind
docs/project_plan.md's RQ3 names (0, 1, 5, 10, 30 target-subject epochs, on SEED-VIG or STEW). The one
vigilance-adjacent entry found in this batch, Kim, Han & Shin's calibration-free drowsiness
framework, addresses only the zero-calibration endpoint of that spectrum and does not sweep
across intermediate budget sizes, so it should not be overstated as closing this gap: it is
evidence about the "0 epochs" point only, on a different drowsiness dataset than SEED-VIG, not
a curve. Category 6's existing entry, Ding, Zhang & Eskandarian's EEG-Fest (arXiv:2211.03878,
logged already and not part of this batch), remains the closest dataset-specific match: it
reports SEED-VIG accuracy at two actual support-set sizes (1-shot, 5-shot), which is closer to
a true sweep than anything newly located here, even though it stops at two points rather than
docs/project_plan.md's five. Within this batch's own new findings, the closest true calibration-size
sweep in any BCI paradigm is Giles, Ang, Phua & Arvaneh's r-KLwDSA (2022): a quantified
accuracy gain at a near-minimal calibration budget (two trials per class) against a
same-session-only baseline, on motor-imagery BCI for stroke rehabilitation rather than
vigilance or workload. The honest summary for the N2 gate-check is therefore: the zero-
calibration endpoint has prior art (Krauledat et al.; Hübner et al.; Kim, Han & Shin), the
few-shot/low-budget endpoint has prior art in mechanism and in unit of measurement (trials or
epochs per class/subject) from motor-imagery and P300 BCI (Giles et al.; Hong, Mackellar &
Ghane; MIRepNet), and the single closest result naming an actual support-set size on SEED-VIG
or STEW specifically is still EEG-Fest, found in an earlier batch; this batch narrows the
novelty claim further by showing the calibration-budget-curve idea itself is well established
across BCI generally, but it does not find a closer dataset-specific match than what was
already logged.

## B7: Ear-EEG, cEEGrid, and consumer EEG hardware

This section is the output of a dedicated literature batch (B7 of an eight-batch pass) run
specifically on validation studies comparing ear-EEG/cEEGrid against scalp EEG, ear-EEG or
near-ear studies of attention/drowsiness/vigilance/workload specifically, EMG and EOG
artifact contamination at temporal and frontal electrode sites, and channel-reduction/
channel-selection methodology for validly claiming a reduced montage retains useful
information. Category 5 (Ear-EEG, earable and cEEGrid sensing) already covers the
foundational cEEGrid paper (Bleichner & Debener 2017), the original in-ear EEG platform
papers (Looney et al. 2011, 2012), two cEEGrid/around-the-ear sleep-staging validations
(Mikkelsen et al. 2017, 2019), the Kaveh et al. (2024) wireless ear-EEG drowsiness result,
and two earable surveys; none of those eight is repeated here. The ten works below add the
Kidmose-led ear-EEG journal lineage this batch was specifically asked to locate, the first
genuine ear-EEG validations found anywhere in this log for mental workload and for
attention/vigilance specifically (as opposed to sleep/drowsiness or ERP paradigms), a direct
quantitative comparison of muscle-artifact contamination between ear and scalp electrodes,
two foundational EMG-contamination-of-EEG papers establishing the general mechanism, two
consumer-hardware validation studies (Emotiv EPOC, Muse), and one recent channel-reduction
methodology paper.

**Kidmose, P., Looney, D., Ungstrup, M., Rank, M. L., & Mandic, D. P. (2013). A Study of
Evoked Potentials From Ear-EEG.** *IEEE Transactions on Biomedical Engineering*, 60(10),
2824–2830. DOI: 10.1109/TBME.2013.2264956. The paper this batch was specifically asked to
locate: a rigorous comparison of ear-EEG against conventional on-scalp EEG for both auditory
and visual evoked responses, over steady-state and transient paradigms, across a population
of subjects, reporting that ear-EEG signal-to-noise ratio is on par with conventional EEG
recorded from electrodes placed over the temporal region specifically; the same scalp region
this project's RQ2 channel subset (FT7/FT8/T7/T8/TP7/TP8) sits over. Distinct from the
already-logged Looney et al. (2011 EMBC, 2012 IEEE Pulse) papers, which are earlier,
Kidmose-coauthored but Looney-led statements of the same platform; this is the dedicated,
Kidmose-led validation paper. Verification: confirmed directly against the Crossref works
record for DOI 10.1109/TBME.2013.2264956 (title, all five authors, journal, volume, issue,
page range, year), corroborated by the authors' own self-hosted PDF copy.

**Mikkelsen, K. B., Kappel, S. L., Mandic, D. P., & Kidmose, P. (2015). EEG Recorded from the
Ear: Characterizing the Ear-EEG Method.** *Frontiers in Neuroscience*, 9, article 438. DOI:
10.3389/fnins.2015.00438. A systematic characterization of what ear-EEG does and does not
preserve relative to scalp EEG: comparable signal-to-noise ratio to the nearest scalp
electrodes (TP9/TP10) for sources physically close to the ear (auditory steady-state
response, reported SNR 22.1±8.5 in ear-EEG versus 21.8±4.0 at TP9/TP10), good fidelity for
spectrogram-based (frequency-domain) analysis including alpha-band modulation, but
substantially degraded detection of components generated far from the ear, such as the
frontally generated mismatch negativity. This is direct, quantitative evidence for exactly
the distinction docs/project_plan.md's section 5 insists on: a reduced, ear-adjacent montage is not a
free substitute for full scalp coverage, and which signals survive reduction depends on where
the generator is relative to the recording site, not only on channel count. Verification:
confirmed directly against the Crossref works record and the Frontiers publisher's full-text
page (title, all four authors, journal, volume, article number, DOI, and the specific SNR and
signal-fidelity findings quoted above).

**Kappel, S. L., Looney, D., Mandic, D. P., & Kidmose, P. (2017). Physiological Artifacts in
Scalp EEG and Ear-EEG.** *BioMedical Engineering OnLine*, 16, article 103. DOI:
10.1186/s12938-017-0391-2. A controlled, nine-subject study quantifying four artifact
categories (jaw-related artifacts: clenching, controlled movement, biting; eye blinking; eye
movement; head movement) by signal-to-noise-ratio deterioration of an auditory steady-state
response, recorded simultaneously from 32 scalp and 8 ear electrodes. The central finding is
directly relevant to this project's montage: SNR deterioration from jaw-related artifacts was
in general *higher* in the ear electrodes than in the scalp electrodes, while eye-blink
artifacts showed no statistically significant SNR deterioration in the ear electrodes at all
(versus significant deterioration at scalp electrodes in the delta and theta bands). This is
the single most directly on-topic result located in this entire search for the task's own
flagged concern (that FT7/FT8/T7/T8/TP7/TP8 sit near temporalis muscle and could carry
jaw-clench EMG) because it is a quantitative, ear-versus-scalp comparison of exactly that
artifact, not an inference from scalp-EEG EMG literature alone, and it finds the ear-adjacent
sites are the *more* vulnerable location, not the less vulnerable one, while being more
robust to ocular contamination. This should be weighed directly against any RQ2 claim that a
reduced earable-plausible subset is "cleaner" for artifact reasons; the honest statement, per
this paper, is that it trades one artifact source (EOG) for increased exposure to another
(jaw EMG), not that it reduces artifact exposure in general. Verification: confirmed directly
against the PMC full-text record (PMC5553928): title, all four authors, journal, volume,
article number, DOI, subject count, artifact categories tested, and the specific
ear-versus-scalp SNR findings for jaw and eye-blink artifacts.

**Crétot-Richert, G., De Vos, M., Debener, S., Bleichner, M. G., & Voix, J. (2023). Assessing
Focus Through Ear-EEG: A Comparative Study Between Conventional Cap EEG and Mobile In- and
Around-the-Ear EEG Systems.** *Frontiers in Neuroscience*, 17, article 895094. DOI:
10.3389/fnins.2023.895094. The single clearest genuine ear-EEG validation located in this
entire search for mental workload specifically, rather than for sleep, drowsiness or ERP
paradigms: 14 subjects performed an N-back working-memory task and a mental-arithmetic
cognitive-workload task while cap-EEG and mobile ear-EEG were recorded simultaneously.
Classification of workload level from spectral features reached 96% (cap, 12-channel) versus
95% (ear, 12-channel) for the N-back task, and 81% (cap) versus 84% (ear) for the arithmetic
task, both well above the reported chance level of 57%; the paper's own conclusion, quoted
directly, is that "neural oscillations recorded with ear-EEG can reliably differentiate
between cognitive workload and working memory levels." This is real in-/around-the-ear
hardware, not a scalp-channel-subset simulation, and it is evaluated on a task structurally
close to STEW's own workload framing, directly bearing on how far this project's own,
leakage-aware RQ2 result on SEED-VIG's ear-adjacent subset can be read as complementary to,
rather than redundant with, existing earable-workload evidence. Verification: confirmed
directly against the Frontiers full-text page (title, all five authors, journal, volume,
article number, DOI, subject count, task design, and the specific accuracy figures quoted
above).

**Jeong, D.-H., & Jeong, J. (2020). In-Ear EEG Based Attention State Classification Using
Echo State Network.** *Brain Sciences*, 10(6), article 321. DOI: 10.3390/brainsci10060321.
The single clearest genuine ear-EEG validation located in this search for attention/vigilance
specifically: six subjects performed a visual vigilance task (combining elements of the
psychomotor vigilance task and the Eriksen flanker task) with simultaneous on-scalp and
in-ear EEG, classified into attentive-versus-resting states with an echo state network.
Within-subject accuracy reached 81.16% for in-ear EEG versus 82.44% for on-scalp EEG (83.62%
versus 83.47% after a 6-second smoothing window), and 10-fold cross-validation gave 74.15%
(in-ear) versus 73.73% (on-scalp): essentially no cost to using the ear-located signal
instead of the scalp one for this task. This is the attention/vigilance-specific counterpart
to the already-logged Kaveh et al. (2024) drowsiness result, with a much smaller sample (six
subjects versus Kaveh et al.'s nine) and a different, non-leave-one-subject-out validation
scheme (within-subject and 10-fold, not leave-one-user-out), so it should be read as weaker
evidence of generalization to an unseen user than Kaveh et al., not as an equally strong
result merely addressing a different task. Verification: confirmed directly against the PMC
full-text record (PMC7348757): title, both authors, journal, volume, issue, article number,
DOI, subject count, task design, and the specific accuracy figures quoted above.

**Whitham, E. M., Pope, K. J., Fitzgibbon, S. P., Lewis, T., Clark, C. R., Loveless, S.,
Broberg, M., Wallace, A., DeLosAngeles, D., Lillie, P., Hardy, A., Fronsko, R., Pulbrook, A.,
& Willoughby, J. O. (2007). Scalp Electrical Recording During Paralysis: Quantitative
Evidence that EEG Frequencies Above 20 Hz Are Contaminated by EMG.** *Clinical
Neurophysiology*, 118(8), 1877–1888. DOI: 10.1016/j.clinph.2007.04.027. Recorded scalp EEG
from two subjects with and without complete neuromuscular blockade performing the same
cognitive tasks in both states, finding 10- to 200-fold differences in power above 20 Hz
between the paralysed and unparalysed conditions, and concluding that most of the scalp EEG
signal above 20 Hz in ordinary (non-paralysed) recording is of EMG rather than neural origin.
This is the foundational, most direct experimental demonstration that conventional scalp EEG
above the beta/gamma boundary is predominantly muscle artifact rather than brain signal under
ordinary recording conditions: directly relevant to this project's own band-power feature
baseline, since any feature extracted from frequencies above roughly 20–30 Hz at the
temporal/fronto-temporal sites in RQ2's montage should be treated as a likely EMG proxy rather
than assumed to be neural, independent of the ear-EEG-specific contamination Kappel et al.
report above. Verification: confirmed directly against the Crossref works record for DOI
10.1016/j.clinph.2007.04.027 (title, all fourteen authors, journal, volume, issue, page
range, year).

**Goncharova, I. I., McFarland, D. J., Vaughan, T. M., & Wolpaw, J. R. (2003). EMG
Contamination of EEG: Spectral and Topographical Characteristics.** *Clinical
Neurophysiology*, 114(9), 1580–1593. DOI: 10.1016/S1388-2457(03)00093-2. Directly maps the
spectral and topographical signature of frontalis- and temporalis-muscle EMG contamination
across the full scalp, reporting that EMG amplitude peaks around 20–30 Hz over frontal sites
and around 40–80 Hz over temporal sites: a topographical distinction that matters directly
for this project's montage, since four of RQ2's six ear-adjacent channels (FT7, FT8, T7, T8)
are specifically temporal/fronto-temporal sites this paper identifies as the peak locations
for temporalis EMG. This is the companion foundational paper to Whitham et al. above: Whitham
et al. establish that most high-frequency scalp EEG is EMG; Goncharova et al. establish where
on the scalp that contamination is worst and at which frequencies, and temporal sites are
named explicitly as a peak location. Verification: confirmed directly against the OpenAlex
works record resolving DOI 10.1016/S1388-2457(03)00093-2 (title, all four authors, journal,
volume, issue, page range, year), corroborated by the PubMed index record (PMID 12948787).

**Williams, N. S., McArthur, G. M., de Wit, B., Ibrahim, G., & Badcock, N. A. (2020). A
Validation of Emotiv EPOC Flex Saline for EEG and ERP Research.** *PeerJ*, 8, e9713. DOI:
10.7717/peerj.9713. Simultaneously recorded the consumer-grade Emotiv EPOC Flex (saline
electrodes) and a research-grade Neuroscan Synamps2 system across 16 shared channels during
five paradigms (mismatch negativity, P300, N170, SSVEP, resting state) in 20 participants per
task, finding high intraclass correlations between the two systems' ERP waveforms for MMN
(ICC > 0.81) and P300 (ICC > 0.93), good but hemisphere-asymmetric correspondence for N170
(ICC 0.87–0.97 right hemisphere versus 0.52–0.84 left), and comparable resting-state alpha
power, while the research-grade system produced larger SSVEP signal-to-noise ratios. This is
the closest available validation for the specific consumer-hardware family this project's
earable framing gestures toward (Emotiv EPOC, the 14-channel device behind STEW itself, is a
different Emotiv model from the Flex tested here, but the same manufacturer and general
product class). Verification: confirmed directly against the PMC full-text record
(PMC7427545): title, all five authors, journal, volume, article number, DOI, subject count,
paradigms tested, and the ICC figures quoted above.

**Mikhaylov, D., Saeed, M., Alhosani, M. H., & Al Wahedi, Y. F. (2024). Comparison of EEG
Signal Spectral Characteristics Obtained with Consumer- and Research-Grade Devices.**
*Sensors*, 24(24), article 8108. DOI: 10.3390/s24248108. Simultaneously recorded three
consumer EEG devices (PSBD Headband Pro, PSBD Headphones Lite, and Muse S Gen 2) against a
research-grade Brain Products amplifier, finding the PSBD Headband matched the research-grade
system most closely (correlations up to 0.9 in the alpha band), the PSBD Headphones showed
moderate correspondence, and the Muse S Gen 2 showed the poorest signal quality and lowest
alignment with the research-grade reference of the three. Directly relevant because Muse is
the 4-channel consumer device behind both of this project's deferred datasets, CL-Drive and
CLARE (docs/project_plan.md section 6): this is independent evidence that Muse specifically, among
consumer EEG devices, validates comparatively poorly against research-grade EEG, a caution
worth carrying into any future pursuit of deferred RQ5. Verification: confirmed directly
against the PMC full-text record (PMC11679099): title, all four authors, journal, volume,
issue, article number, DOI, the three consumer devices compared, and the ranked performance
finding quoted above.

**Guttmann-Flury, E., Wei, Y., Zhao, S., Zhao, J., & Sawan, M. (2025). The Cost of Simplicity:
How Reducing EEG Electrodes Affects Source Localization and BCI Accuracy.** arXiv:2510.10770.
A systematic, fixed-pipeline comparison of 62-, 32-, and 16-channel configurations across 63
sessions from 31 subjects of the Eye-BCI P300 dataset, reporting a novel square-root scaling
law relating electrode-reduction ratio to source-localization accuracy degradation, with
progressive loss of deep-generator detectability as channel count falls even while basic P300
surface topography remains comparatively preserved. This is the most directly relevant
located precedent for the general methodological question this batch's topic names (how to
validly claim a reduced montage retains useful information) though it is a source-
localization and quantified-degradation framework rather than a classification-accuracy
equivalence test, and it does not use TOST equivalence testing or a permutation-based
channel-subset null; no paper located in this search uses either of those two specific
statistical devices for an EEG channel-reduction claim, which is a genuine methodological gap
this project's own RQ2 would need to fill itself rather than adopt from precedent. Verification:
confirmed directly against the arXiv abstract page (title, all five authors, submission date,
abstract content, dataset and channel-configuration design).

**Note on whether genuine ear-EEG validation for vigilance or workload exists, and on channel-
reduction methodology.** This batch found real ear-EEG hardware validation, not merely a
scalp-channel-subset simulation, for both of this project's target constructs specifically:
Crétot-Richert et al. (2023) for mental workload (N-back and mental arithmetic) and Jeong &
Jeong (2020) for attention/vigilance, joining the already-logged Kaveh et al. (2024) for
drowsiness. All three report classification accuracy from ear-located electrodes
within a few points of scalp-located electrodes on the matched task, which is more positive
evidence for the earable framing than this project should take for granted, but all three also
fall short of what docs/project_plan.md's own RQ2 is built to measure: none evaluates under a
leakage-audited, leave-one-subject-out protocol comparable to this project's own (Crétot-
Richert et al.'s and Jeong & Jeong's splits are not described as subject-independent; Kaveh et
al.'s leave-one-user-out result, already logged, remains the strongest protocol match), and
none uses SEED-VIG's or STEW's own montage or task. This project's RQ2 result should therefore
continue to be framed as this batch's search confirms docs/project_plan.md already frames it: a
leakage-aware complement to, not a replacement for, real earable-hardware validation, since
the real-hardware literature already answers the engineering question these scalp-derived
subsets cannot. On the EMG-contamination question specifically, Kappel et al. (2017) is the
strongest available evidence that ear-adjacent electrode sites are not artifact-free relative
to scalp sites (they trade lower ocular contamination for higher jaw-EMG contamination) and
Goncharova et al. (2003) independently confirms that temporal sites, which include four of
RQ2's six ear-adjacent channels, are a documented peak location for exactly this contamination
on the scalp as well. On channel-reduction methodology, this batch did not locate any paper
using TOST equivalence testing or a permutation-based channel-subset null to support a
reduced-montage claim; the closest located precedent, Guttmann-Flury et al. (2025), quantifies
degradation via a scaling law rather than testing for statistical equivalence or
above-chance-null significance of a specific subset. This leaves the project's own P15
question open on its methodological merits rather than answered by precedent: no established,
widely used statistical procedure for this exact claim was found in the literature, so
whichever procedure this project adopts for RQ2 will not be able to point to a direct
methodological predecessor in this specific literature.

## B8: Novelty threat search

This section is the output of the eighth and final literature batch of this pass, run as a
set of targeted searches against five specific novelty claims this project has been making
about its own planned or completed contribution, not a general topic sweep like B1–B7. Each
of the five claims (a–e below) was searched for directly, looking for anything that would
threaten it rather than merely surround it, plus a sixth search for EEG foundation-model
benchmarks under subject-independent protocols and for any BCI/EEG reporting-standard or
checklist paper. Every candidate below was checked against a primary source (an arXiv page,
a publisher page, a PMC record, or in two cases a GitHub repository's own README) before being
treated as real; several close-sounding search-engine summaries did not survive that check and
are noted as discarded rather than included.

### (a) Decomposing the leakage gap into a subject-identity component and a temporal/adjacency
component, via a design that holds one constant while varying the other

The closing section after B1 and the B2 note already concluded that nothing located in this
project's own earlier batches runs a deliberately designed decomposition of this kind on any
EEG dataset, let alone on SEED-VIG or STEW. This batch found two close hits, and the honest
conclusion is that this claim now needs to be narrowed, not merely repeated.

**Jeong, W. (2026). eeg-subject-leakage-audit.** GitHub repository, wwhite777/eeg-subject-
leakage-audit, MIT license. Runs exactly the design this project's Experiments 6–7 use: a
hierarchical split audit with four protocols (trial-random, run-disjoint-but-subject-
overlapping, session-disjoint, and subject-disjoint) across the PhysioNet Motor Movement/
Imagery dataset (109 subjects) and BCI Competition IV-2a (9 subjects), run through four
decoders (CSP+LDA, Riemannian tangent-space plus logistic regression, ShallowFBCSPNet,
EEGNet). The reported decomposition is specific and, on its face, striking: subject overlap
alone inflates tangent-space+LR accuracy by +0.068, ShallowFBCSPNet by +0.022, EEGNet by
+0.024, and CSP+LDA by +0.009, while run adjacency alone contributes close to zero or even a
negative shift (-0.003 tangent-space, -0.025 CSP+LDA, 0.000 ShallowFBCSPNet, +0.004 EEGNet);
the same qualitative conclusion this project's own Experiment 7 reaches on SEED-VIG and STEW
(adjacency is not the mechanism; something tied to subject identity specifically is). The
README reports these with 95% subject-bootstrap intervals (for example tangent-space+LR subject
overlap +0.068 [+0.058, +0.077]), so subject-level statistics are present, contrary to what
NOVELTY.md first assumed. It also reports a mechanism probe directly relevant to this project's
N3 direction: removing each subject's mean reduced the tangent-space subject-overlap inflation
by "about 70 %", leaving a residual of "about 0.02" whose mechanism is described as unresolved.
On BCI IV-2a (n = 9) the run-disjoint minus LOSO gaps are +0.051 to +0.098 and the
session-disjoint minus LOSO gaps +0.021 to +0.059, so roughly half the subject-overlap
inflation there does not survive a change of session. Re-read from the raw README on
2026-10-11; author named in the licence as Woncheol Jeong.
Verification: confirmed directly against the repository's own README and commit history
(methodology description, the P0–P2 protocol names, the four decoders, the two datasets, and
the specific inflation figures quoted above). This is not a peer-reviewed or preprint
publication: no associated paper was found anywhere in this search, the repository is
copyrighted to an individual with no institutional affiliation stated, and the analysis has
not been independently checked by this project beyond reading the README. `[VERIFY: a GitHub
repository, not a published or preprint paper; methodology and figures taken from the
repository's own description, not from an independently reviewed manuscript; author
affiliation unknown]`. Resolved 2026-10-13 for citation in the manuscript: cited only for its split ladder and the subject-mean-removal figure, both read directly from the README on 2026-10-11; the manuscript labels it an unpublished, non-peer-reviewed repository.

**ema-pandilova (2026). affective-eeg-subject-leakage.** GitHub repository, companion code to
a manuscript titled "Participant Identity and Evaluation Leakage in EEG-Based Emotion
Recognition," submitted to *Frontiers in Neuroscience* (manuscript 1953177) and, as of this
search, still under revision rather than published. Runs a four-protocol ladder (window-pooled
k-fold, trial-grouped/participant-pooled, subject-grouped windows, and leave-one-subject-out)
across three emotion-recognition EEG datasets (DEAP, DREAMER, FACED), explicitly designed to
separate the contribution of trial-level overlap from the contribution of participant-level
overlap to the apparent pooled-split accuracy. This is the same decomposition logic as the
Jeong repository above and as this project's own Experiments 6–7, applied to a third task
(emotion recognition, not vigilance or workload) and, again, not yet a published result.
The README splits the pooled-to-LOSO drop into a correlated-window channel and a
participant-overlap channel: DEAP valence +0.077 and +0.091, DEAP arousal +0.070 and +0.190,
DREAMER valence +0.279 and +0.002, DREAMER arousal +0.248 and +0.133, with the caveat that
"these contrasts are not isolated causal effects". On DREAMER the temporal channel dominates,
the opposite of this project's SEED-VIG result, so the balance between the two channels is
dataset-dependent rather than a general law. Identity decoding reaches 99% on DEAP and 88% on
DREAMER. The README's status wording is inconsistent ("under revision", "the submitted
version", "the published revision").
Verification: confirmed via the repository's own README (protocol ladder description, dataset
names, manuscript title and Frontiers manuscript number, stated under-revision status),
re-read 2026-10-11.
`[VERIFY: GitHub repository and an unpublished, under-revision manuscript; findings not
independently checked against a peer-reviewed text]`. Resolved 2026-10-13 for citation in the manuscript: cited only for its protocol ladder and the DREAMER channel split, both read directly from the README on 2026-10-11; cited under the repository owner's name because no full name is given; labelled unpublished and not peer reviewed.

**Yin, C., Yu, Q., Fang, Z., Peng, C., & Li, P. (2023, rev. EMNLP 2025). Rethinking
Cross-Subject Data Splitting for Brain-to-Text Decoding.** arXiv:2312.10987; EMNLP 2025 main
conference (2025.emnlp-main.289). Data: Narratives (fMRI, 345 subjects, 27 stories) and ZuCo
(EEG, 12 subjects, reading). The paper compares five existing splitting methods, labelled (a)
to (e), against its own proposal: (a) split subjects randomly; (b) split stories randomly; (c)
split all brain signals randomly; (d) split each story's signals randomly, then union; (e)
split each story's signals contiguously, then union. The proposal admits a training sample
only if it shares neither subject nor text segment with any test sample. Leakage is measured
by a brain-signal leakage rate (BSLR) and a text-stimulus leakage rate (TSLR); Table 2 shows
(a) leaks text only (Narratives BSLR 0.00, TSLR 100.00) and (b) leaks brain signal only (BSLR
9.67, TSLR 0.00). Table 3 (UniCoRN on Narratives, BLEU-1 on the original test set) gives (a)
49.56, (b) 26.37, (c) 50.24, (d) 49.63, (e) 28.94, proposed 22.83. On ZuCo, methods (b) and
(e) are not reported. The authors' stated conclusion is "Method (a) suffers from text stimuli
leakage. Method (b) faces brain signal leakage."

What it does and does not decompose. It separates subject-overlap leakage from stimulus-overlap
leakage, implicitly, on one fMRI dataset (Narratives: stimulus overlap is worth about 27 BLEU-1
points, subject overlap alone about 3.5). It does not separate subject identity from temporal
adjacency on EEG, because the two arms that would do so are absent for ZuCo. The (d)-versus-(e)
contrast on Narratives is structurally the random-pooled versus block-pooled contrast of this
project's Experiment 7, and there the contiguous split removes most of the inflation, but the
paper attributes that drop to text overlap (TSLR 99.82 to 9.29), a stimulus-repetition
mechanism with no counterpart in SEED-VIG or STEW. It reports no subject-level statistics and
does not investigate what in the signal carries subject leakage. It uses none of the labels P0,
P1, P1s or P2 and none of the terms trial-random, run-disjoint or session-disjoint.

Verification: title, authors and EMNLP 2025 venue confirmed against the arXiv abstract page and
the ACL Anthology listing; method definitions and Tables 2 and 3 read from the arXiv HTML
rendering of v4 and cross-checked for the absence of P0–P2 terminology against the PDF.

Correction, recorded here rather than silently overwritten. An earlier version of this entry
stated that the paper "does define four split protocols by name: trial-random (P0),
run-disjoint but subject-overlapping (P1), session-disjoint (P1s), and subject-disjoint (P2)".
That was wrong. Those labels belong to the Jeong repository above, and were misattributed to
this paper. NOVELTY.md's N1 risk rating relied on the misattribution and has been revised.

**Verdict for (a).** This claim needs to be narrowed rather than abandoned, and the
narrowing should be stated plainly rather than hedged. The specific decomposition design this
project built Experiments 6 and 7 around (hold subject identity fixed and vary temporal
adjacency, or vice versa, to tell the two apart rather than inferring one from the other's
absence) is no longer something nobody else has tried; at least one and arguably two other
people independently built essentially the same design in 2026, on different EEG tasks, and
reached the same qualitative conclusion this project reaches (identity matters, near-epoch
adjacency mostly does not). What survives is narrower and still genuine: as far as this search
can establish, nobody has run this decomposition specifically on SEED-VIG or STEW, and nobody
has run it as part of a peer-reviewed or even a completed, non-under-revision preprint; both
of the closest matches are unpublished GitHub-hosted audits, one attached to a manuscript still
under review. The project's claim should read as "first on these two datasets, and apparently
among the first attempts at all regardless of venue," not as "first attempt at this
decomposition on any EEG dataset," which this batch shows is no longer defensible.

### (b) A genuine multi-point calibration-size sweep (more than two points) for EEG vigilance
or workload specifically, from a subject-independent baseline

No new result was found that improves on what B1 and B6 already established. The search
surfaced the same general BCI calibration literature already logged (Giles et al.'s r-KLwDSA,
Hong/Mackellar/Ghane's SpellerSSL, Liu et al.'s MIRepNet, Kim/Han/Shin's calibration-free
drowsiness framework) and nothing specific to vigilance or workload with more than two
calibration points. One candidate, a CCN 2025 conference abstract (Bocini et al.,
"Graph-Based Learning for EEG Workload Classification: Eliminating the Need for [...]")
could not be read past its title in this pass (the hosted PDF's abstract text did not extract
cleanly) so it is not counted as a confirmed finding either way; its title suggests a
calibration-free (zero-point) result rather than a sweep, consistent with the pattern already
established, but this is inferred from the title alone and not verified against the actual
abstract. `[VERIFY: Bocini et al. CCN 2025 abstract located but not readable in this pass;
not counted as either supporting or undermining the claim]`.

**Verdict for (b).** Unchanged from the B1/B6 assessment: EEG-Fest (arXiv:2211.03878, already
logged) remains the closest dataset-specific match, reporting SEED-VIG accuracy at two support-
set sizes rather than docs/project_plan.md's five, and this project's RQ3 as scoped would still need to
differentiate itself from that paper specifically rather than claim the calibration-curve idea
as unaddressed. This batch found nothing that narrows the claim further, and nothing that
weakens the existing EEG-Fest comparison; the assessment stands as already recorded.

### (c) A subject-invariance or domain-adaptation method evaluated under a full protocol
ladder: the same method reporting both a pooled/leaky number and a LOSO number, to show how
much of the leaky number's apparent quality was leakage

This is the claim that survives most cleanly of the five. The search specifically looked for
a paper that runs one subject-invariance method twice, once under a pooled or mixed-subject
split and once under leave-one-subject-out or an equivalent subject-disjoint split, so that the
gap between the two numbers could be read as how much of the pooled figure is attributable to
leakage for that method rather than for a plain baseline classifier. Nothing of this shape was
found. The Klein, Minakowski & Sager low-rank-adapter paper (already logged under category 6)
was re-checked directly against its own text in this pass and confirmed not to do this: its
pooled-style result is on a MEG speech-decoding task (BrainMagick, all subjects pooled) and its
LOSO result is on a separate motor-imagery EEG task (EEGNeX), different dataset and different
architecture, so no leakage figure can be read off the comparison. A survey located in this
batch, Li, Yan, Dou, Song & Zhang's "Cross-Subject Generalization for EEG Decoding: A Survey
of Deep Learning Methods" (arXiv:2604.27033, submitted April 2026), cites Wang, Li, Yan, Song &
Zhang's "How to Evaluate Your Medical Time Series Classification?" (arXiv:2410.03057) as
showing the same pooled-to-subject-independent collapse (from above 95% to around 60%) this
project's RQ1 measures, across motor imagery, emotion recognition, ERP and disease-detection
EEG tasks, but that paper investigates the mechanism behind plain classifiers' leakage gap
(distinguishing inter-subject variability from subject-specific shortcut learning), not a
subject-invariance method's own pooled-versus-LOSO comparison, and it does not include a
vigilance or workload task. Verification: both the survey and the Wang et al. paper confirmed
against their arXiv abstract pages (full author lists, submission dates, abstract content);
neither was found to contain the specific comparison this sub-claim asks about.

**Verdict for (c).** Survives, and this batch's failure to find anything closer than the
already-logged Licona Muñoz et al. LGC-RCT (LOSO only, no pooled arm) or the Ma/Li/Luo/Lu
DG-DANN paper (subject-independent by design, no leaky pooled arm reported for comparison)
should be read as meaningful rather than as a weak negative. Across five dedicated batches now
(this one, plus B1, B3, B5 and B7, all of which touched subject-invariance methods from a
different angle), no paper has been located that runs one invariance method under both a
pooled and a disjoint protocol specifically to quantify the leakage that method's own reported
number benefited from. This is this project's strongest surviving novelty claim after (a) has
had to be narrowed, and arguably stronger than (a) now, since (a)'s closest matches at least
exist somewhere (unpublished, but existing), while nothing resembling (c) was found at all,
published or not.

### (d) Ear-EEG vigilance or workload validation using TOST or other formal equivalence-testing
methodology, rather than "no significant difference" via a standard t-test

Two dedicated searches, one broad and one narrowly targeted at the term "equivalence test"
alongside ear-EEG and each of drowsiness, attention and workload, returned nothing. The results
returned the same real-hardware papers already logged in B7 (Crétot-Richert et al. for
workload, Jeong & Jeong for attention/vigilance, Kaveh et al. for drowsiness) and confirmed
again that each reports a difference-in-accuracy comparison (ear versus scalp, seen versus
unseen user) without TOST or any other two-one-sided-tests equivalence procedure. No paper
anywhere in this entire eight-batch pass has been found using TOST, or a permutation-based
equivalence null, for any EEG channel-reduction or ear-versus-scalp claim.

**Verdict for (d).** Survives as an open methodological gap, exactly as B7 already concluded,
and this batch adds nothing that narrows or widens that conclusion: it simply confirms the
gap is real rather than an artifact of B7's particular search terms. If this project were to
adopt TOST for its own RQ2 equivalence claims, it would have no direct methodological
precedent in this specific literature to cite, which should be stated as a limitation of the
proposed method, not hidden by citing a looser "no significant difference" precedent as if it
were the same thing.

### (e) Cross-dataset transfer between two different mental-workload or drowsiness datasets
with different hardware

This batch's search materially narrows this claim, more than any of the other four.

**Abinaya, G., & Dinakaran, K. (2026). Multi-Source Domain Generalization with Few-Shot
Fine-Tuning (MSDG-FT) for Cross-Dataset EEG Mental Workload Classification.** *MethodsX*, 16,
article 103913. DOI: 10.1016/j.mex.2026.103913. Runs cross-dataset transfer across three EEG
mental-workload datasets with three different hardware/task setups, CogBCI (29 subjects, 3
sessions, n-back), Neuro2021 (15 subjects, binary cognitive load), and STEW itself (named
explicitly, with 13 of its subjects used), training a multi-source model on two datasets and
testing on the third, in a full transfer matrix rather than a single direction. The headline
figures are a mean within-domain accuracy of 78.8% collapsing to a mean cross-domain accuracy
of 44.0% (a 34.8-point gap) under a naive transfer baseline, with the proposed few-shot
fine-tuning step (as few as 50 labeled calibration samples from the target dataset) narrowing
that gap to 6.6 points. This directly involves STEW (the exact dataset docs/project_plan.md names for
RQ5) being both a transfer source and a transfer target against two other workload datasets
with materially different recording hardware from STEW's 14-channel Emotiv EPOC. It is not the
exact pairing docs/project_plan.md's RQ5 names (CogBCI and Neuro2021, not CL-Drive or CLARE), and it does
not resolve the channel-mapping, label-harmonization or participant-exclusion decisions
docs/project_plan.md flags as still open for a STEW-to-CL-Drive or STEW-to-CLARE comparison specifically,
but it is materially closer than the already-logged Mahapatra (2026) result, because it is
bidirectional and multi-source rather than a single direction into STEW, and because STEW's
own within-domain number and its specific cross-dataset collapse are both reported directly
rather than inferred. Verification: confirmed via the PMC full-text record (PMC13123318):
title, both authors and their institutional affiliations (Saveetha Engineering College and Vel
Tech Multi Tech Dr. Rangarajan Dr. Sakunthala Engineering College, both Chennai), journal,
volume, article number, DOI, received/accepted/published dates, and the specific dataset
names, subject counts, and accuracy figures quoted above, all read directly from the article
text rather than inferred from a secondary summary.

**Verdict for (e).** This needs to be narrowed further than the existing B1 assessment already
narrows it. A negative cross-dataset transfer result for STEW specifically, against other
workload datasets with different hardware, is no longer an untested question: it has been
run, in both directions, with STEW as one of the three datasets, and it reproduces the
"negative answer would be a legitimate result" pattern docs/project_plan.md's own RQ5 framing already
anticipates. What remains genuinely open is narrower than docs/project_plan.md's current RQ5 text implies:
specifically the STEW-to-CL-Drive or STEW-to-CLARE direction, with their shared 4-channel Muse
montage and docs/project_plan.md's own flagged open decisions about label definition and participant
exclusion. A future pursuit of RQ5 should explicitly position itself against Abinaya &
Dinakaran (2026) as the closest existing result, not merely against Mahapatra (2026), and
should expect the same qualitative outcome (substantial but partially recoverable degradation)
rather than treating the direction of the result as an open question.

### (f) EEG foundation-model benchmarks under subject-independent protocols on vigilance/
workload, and EEG/BCI reporting-standard or checklist papers addressing leakage disclosure

**CBraMod's own evaluation, re-examined.** CBraMod (Wang et al., ICLR 2025, arXiv:2412.07236,
already logged in full under category 4) was re-checked directly against its own text in this
pass specifically for whether it includes SEED-VIG and a workload-adjacent task under a
subject-independent protocol, since the original category-4 entry did not capture this detail.
It does: the paper's own downstream-task list includes SEED-VIG itself (cited there via Min et
al., 2017, under the PERCLOS-based vigilance-estimation framing this project also uses) and a
mental-arithmetic workload/stress dataset (Zyma et al., 2019, MentalArithmetic, distinct from
STEW), evaluated with an explicitly subject-based split (the paper's own stated example, for a
different downstream task, assigns disjoint subject ranges to train, validation and test).
This means a frozen-foundation-model linear-probe result subject-independent on SEED-VIG
itself already exists in the published record, which this project's own optional LaBraM/
CBraMod probe (docs/project_plan.md section 7) should be read as replicating and extending with its own
leakage ladder, rather than as a first application of either foundation model to this dataset.
The exact SEED-VIG and MentalArithmetic accuracy/correlation figures sit in an appendix this
search did not extract cleanly and so are not quoted here. `[VERIFY: SEED-VIG's inclusion and
the subject-based split confirmed directly from the paper's main text; the specific numeric
results for SEED-VIG and MentalArithmetic were not independently extracted from the paper's
appendix in this pass]`.

**Xiong, W., Li, J., Li, J., Zhu, K., & Jiang, C. (2025). EEG-FM-Bench: A Comprehensive
Benchmark for the Systematic Evaluation and Diagnostic Analyses of EEG Foundation Models.**
arXiv:2508.17742. A dedicated benchmark integrating 14 datasets across 10 paradigms to compare
EEG foundation models (including LaBraM and CBraMod) under standardized evaluation protocols,
with findings about multi-task regularization, pre-training gradient conflicts, and the
relative importance of objective alignment versus raw model/data scale for downstream transfer.
This is independent confirmation that subject-independent benchmarking of foundation models
across many EEG tasks, vigilance and workload-adjacent tasks plausibly included among the 14
datasets, is already an active, separately funded line of work this project's own optional
foundation-model probe would sit alongside rather than originate. Verification: confirmed
against the arXiv abstract page (title, all five authors, submission date, the 14-dataset/
10-paradigm framing); the specific inclusion of SEED-VIG or a STEW-comparable workload dataset
among the 14 was not independently confirmed from the abstract alone. `[VERIFY: benchmark
scope and authorship confirmed; exact dataset list not independently re-derived from the
abstract page]`.

**Demirezen, G., Taşkaya Temizel, T., & Brouwer, A.-M. (2024). Reproducible Machine Learning
Research in Mental Workload Classification Using EEG.** *Frontiers in Neuroergonomics*, 5,
article 1346794. DOI: 10.3389/fnrgo.2024.1346794. The single closest hit located anywhere in
this eight-batch pass for an EEG/BCI reporting standard that specifically names leakage
disclosure, and specifically for mental workload: this project's own second research
question's domain. It is framed as a review proposing reproducibility guidelines and a
checklist for EEG-ML workload studies, not a formally ratified standard analogous to CONSORT
or PRISMA, but its checklist explicitly requires that "data split needs to return independent
sets according to the task at hand to prevent leakage... cross-subject estimation requires a
subject-wise split, while cross-session models necessitate a session-specific split," alongside
items requiring that feature transformations and data augmentation be fit using training data
only, precisely the leakage checklist items docs/project_plan.md section 7 asserts for this project's own
pipeline. Verification: confirmed directly against the Frontiers full-text page (title, all
three authors, journal, volume, article number, DOI, publication date, and the specific
checklist language quoted above).

**Khadka, R., Lind, P. G., Yazidi, A., & Belhadi, A. (2024, rev. 2025). DREAMS: A Python
Framework for Training Deep Learning Models on EEG Data with Model Card Reporting for Medical
Applications.** arXiv:2409.17815. Introduces an "EEG ML Model Card" automated documentation
tool naming data leakage as one of three primary obstacles the framework is built to address
(alongside data scarcity and flawed model selection), generating structured, YAML-based
documentation of preprocessing, splits and performance metrics for reproducibility. A second,
tooling-oriented instance of the same reporting-standard concern, aimed at documentation and
automation rather than at a checklist to apply by hand. Verification: title, full author list
and both submission dates confirmed against the arXiv abstract page; the specific leakage-
addressing framing came from an earlier search-engine summary rather than from language
directly quoted off the fetched abstract page in this pass, so the exact wording used by the
paper itself for its leakage-prevention claim is not independently confirmed. `[VERIFY: title,
authors and dates confirmed directly; the characterization of leakage as one of three named
obstacles the framework addresses is drawn from a secondary search summary, not independently
re-confirmed against the paper's own abstract text in this pass]`.

**GREENBEAN (Ewen, J. B., Babiloni, C., Collins, G. S., and the IFCN Biomarkers Standards
Panel, submitted 2024).** "Guidelines for Reporting EEG/Neurophysiological Biomarker
Evaluation for Application to Neurology and Neuropsychiatry," submitted to the International
Federation of Clinical Neurophysiology Executive Committee on 15 July 2024, explicitly modeled
on STARD and TRIPOD. Relevant as the clearest EEG-specific analogue to a CONSORT/PRISMA-style
reporting standard located in this entire pass, but it is a general clinical-biomarker
accuracy-study guideline aimed at diagnostic and prognostic biomarker validation, still under
development rather than published, and the portion of it reviewed in this search did not
specifically name data-splitting or leakage disclosure as a checklist item (unlike the
Demirezen et al. paper above, which does, specifically for EEG workload ML). Verification:
title, panel composition (partial), submission date and target standards (STARD, TRIPOD)
confirmed against the IFCN's own publications page. `[VERIFY: confirmed as a real, named,
in-development guideline via the IFCN's own page; the full checklist text, and whether a later
version explicitly addresses ML-style leakage, was not independently read]`.

**Verdict for (f).** Subject-independent foundation-model benchmarking on vigilance and
workload-adjacent EEG tasks is further along than docs/project_plan.md's section 7 framing of LaBraM/
CBraMod as an optional, exploratory addition suggests: CBraMod already reports a subject-based
SEED-VIG result, and a dedicated multi-dataset benchmark (EEG-FM-Bench) already exists for
comparing foundation models under standardized protocols generally. This project's own
foundation-model probe, if pursued, should be framed as applying this project's specific
leakage ladder (pooled versus LOSO versus block-pooled) to CBraMod on SEED-VIG specifically,
not as the first subject-independent evaluation of a foundation model on that dataset. On the
reporting-standard question, nothing in this entire pass amounts to a ratified, CONSORT/
PRISMA-equivalent standard for EEG-ML leakage disclosure specifically, but Demirezen et al.
(2024) comes closer than anything else found: a named, published checklist, specific to EEG
mental workload classification, that states the subject-wise-split requirement explicitly.
This project's own leakage checklist (docs/project_plan.md section 7) is consistent with, and could cite,
that paper directly rather than presenting its own checklist as built from first principles.

### Overall assessment for this final novelty gate-check

Taken together with the B1 closing section this batch revisits, the five claims no longer sit
at the same level of novelty, and that should be stated plainly rather than averaged away.
Claim (c) is the strongest survivor: an extensive, now five-batch search for a subject-
invariance method reporting both a pooled and a subject-disjoint number for itself has found
nothing, on any EEG task. Claim (d) also survives, narrowly but cleanly: no TOST or equivalent-
testing precedent for ear-EEG exists anywhere in this literature, for any task. Claim (a) has
to be narrowed in this batch specifically because of what this batch found, not because of
anything wrong with the original argument: the decomposition design itself has been
independently built at least once, probably twice, in 2026, just not on these datasets and not
yet in a completed peer-reviewed form. Claim (b) stays narrowed exactly as B1 and B6 already
narrowed it; this batch found nothing that changes that assessment in either direction. Claim
(e) is now the most narrowed of the five: a bidirectional, multi-dataset cross-workload-dataset
transfer result that specifically includes STEW already exists and already shows the
qualitative pattern (substantial collapse, partially recoverable with a little target-dataset
data) docs/project_plan.md's RQ5 framing anticipated as a legitimate possible outcome. None of this is
disqualifying for the project, a project whose contribution rests on claim (c) and claim (d)
alone, honestly scoped, would still be a real contribution, but presenting (a) or (e) with the
confidence the pre-B8 log recorded would not survive a reviewer who had run these same
searches, and docs/project_plan.md's own text for those two directions should be revised to reflect the
narrower claim this batch supports before either is written up as a finding rather than as a
future direction.

## N3 targeted follow-up search

This section follows up on one specific gap left open by N3's risk assessment in NOVELTY.md:
whether domain-adversarial or alignment-based subject-invariance methods are routinely reported
under both a subject-dependent and a subject-independent protocol for the same method on EEG
emotion-recognition datasets (SEED, SEED-IV, DEAP, DREAMER), as a possible overlooked precedent
for N3's pooled-versus-LOSO comparison. NOVELTY.md named one candidate, "the regularised graph
network work of Zhong, Wang & Miao," explicitly flagged there as cited from general knowledge
rather than from the log. That paper is verified below, followed by two further examples found
while checking whether the pattern it represents is isolated or routine, and a check of one
vigilance-specific Riemannian-manifold candidate that turned out not to match.

**Zhong, P., Wang, D., & Miao, C. (2022). EEG-Based Emotion Recognition Using Regularized Graph
Neural Networks.** *IEEE Transactions on Affective Computing*, 13(3), 1290–1301. DOI:
10.1109/TAFFC.2020.2994159; arXiv:1907.07835. The paper exists exactly as NOVELTY.md described
it, and its text confirms both halves of the risk: the method (RGNN, with NodeDAT and
EmotionDL regularizers) is evaluated under two named protocols on the same datasets, and the
"subject-dependent" protocol is a within-subject trial holdout, not a pooled random-epoch split
across subjects. For SEED, the paper states the subject-dependent protocol trains "using the
first 9 trials as the training set and the remaining 6 trials as the testing set" per subject,
reporting 94.24% ± 5.95% accuracy; the subject-independent protocol is explicit leave-one-
subject-out ("train our model on 14 subjects and test on the remaining subject"), reporting
85.30% ± 6.72%. SEED-IV follows the same structure (first 16 of 24 trials versus remaining 8
for subject-dependent; LOSO across all three sessions for subject-independent), reporting
79.37% ± 10.54% and 73.84% ± 8.02% respectively. This is a real, verified instance of the same
method reporting two protocol labels that read, out of context, like N3's own pooled-versus-
LOSO comparison. It is not the same comparison: SEED's "subject-dependent" arm never mixes
epochs from two different subjects into a single train/test split at all, so there is no
subject-identity leakage of the kind this project's pooled arm has, only an ordinary
within-subject temporal split. Verification: confirmed directly against the arXiv abstract
page (title, all three authors, submission and revision dates) and the ar5iv full-text
rendering (exact protocol wording and all four accuracy figures quoted above), cross-checked
against the Crossref record for the resolved DOI (journal, volume, issue, pages, year).

**Song, T., Zheng, W., Song, P., & Cui, Z. (2020). EEG Emotion Recognition Using Dynamical
Graph Convolutional Neural Networks.** *IEEE Transactions on Affective Computing*, 11(3),
532–541. DOI: 10.1109/TAFFC.2018.2817622. A second, independent instance of the identical
pattern: DGCNN reports 90.4% accuracy for the "subject-dependent experiment" on SEED and 79.95%
for "subject-independent cross-validation," using the same field-standard within-subject
trial-holdout definition of "subject-dependent" described above rather than a pooled
random-epoch split. Confirms the Zhong/Wang/Miao pattern is not a one-off. Verification:
confirmed via the Crossref record for the resolved DOI (all four authors, journal, volume,
issue, pages, year); the exact protocol wording for the subject-dependent arm was not
independently re-extracted from the paper's own full text in this pass, so the within-subject
characterization rests on the field-wide convention described below rather than this paper's
text directly. `[VERIFY: bibliographic detail confirmed via Crossref; exact protocol wording
for this specific paper's subject-dependent arm inferred from the SEED-wide standard protocol,
not independently re-read from this paper's own methods section]`.

**Li, Y., Zheng, W., Zong, Y., Cui, Z., Zhang, T., & Zhou, X. (2021). A Bi-Hemisphere Domain
Adversarial Neural Network Model for EEG Emotion Recognition.** *IEEE Transactions on
Affective Computing*, 12(2), 494–504. DOI: 10.1109/TAFFC.2018.2885474. A third instance: BiDANN
is reported at 92.38% ± 7.04% accuracy for subject-dependent SEED recognition, outperforming a
plain DANN baseline at 91.36%. A companion variant, BiDANN-S, is proposed specifically "for
subject-independent EEG emotion recognition," implying the base BiDANN model's own
subject-independent number is reported separately, but that exact figure was not independently
extracted in this pass; the paper's PDF text did not render cleanly through the tools available
here. Verification: bibliographic details confirmed via Crossref (all six authors, journal,
volume, issue, pages, year) and the subject-dependent accuracy figure confirmed via a
secondary search summary rather than the paper's own text directly. `[VERIFY: subject-dependent
accuracy figure and the existence of a separate BiDANN (non-S) cross-subject number not
independently confirmed from the primary PDF in this pass, which returned corrupted/
non-extractable text]`.

**The field-wide convention.** A further check confirms that the within-subject definition of
"subject-dependent" used by all three papers above is not particular to them but is SEED's own
standard protocol, established by the dataset's creators and used by "numerous emotion
recognition research studies": nine trials per subject for training, six for testing, accuracy
averaged across subjects, contrasted against a separate leave-one-subject-out "subject-
independent" arm. This converts the N3 risk-section's hedge ("a likely example... cited here
from general knowledge") into a confirmed, general pattern across at least three verified
papers plus the dataset-wide convention itself, not an isolated coincidence.

**Zhang, G., & Etemad, A. (2020, rev. 2023). Spatio-Temporal EEG Representation Learning on
Riemannian Manifold and Euclidean Space.** arXiv:2008.08633. Checked as a vigilance-specific
candidate because it applies a Riemannian-manifold method (tangent-space projection of
covariance matrices, in the same lineage as the Riemannian re-centering N3 proposes to use)
directly to SEED-VIG. It does not match: the paper evaluates SEED-VIG under a single protocol
only, 5-fold cross-validation with no subject-disjoint arm reported, giving RMSE 0.0348 ± 0.0265
and Pearson correlation 0.9890 ± 0.0081. No subject-independent or cross-subject number is
reported for SEED-VIG in this paper, so it does not threaten N3 and does not supply the
comparison N3 needs either. Verification: confirmed via the arXiv abstract page (title, both
authors, submission and revision dates) and the ar5iv full-text rendering (the 5-fold protocol
statement and both reported figures).

**Other searches.** Targeted searches for a vigilance- or workload-specific domain-adaptation
or alignment paper (beyond the already-logged Ma, Li, Luo & Lu 2019 DG-DANN and Licona Muñoz et
al. LGC-RCT) reporting both a pooled and a subject-disjoint number for the same method found
nothing new. General searches on cross-subject mental-workload and drowsiness domain adaptation
returned leave-one-subject-out results in isolation (for example a multi-source domain-
adaptation framework reported at 88.95% on a dataset referred to as SAD and 93.05% on SEED-VIG
in secondary summaries), with no matched pooled-split figure for the same method found or
confirmed against a primary source; this candidate is not included as a verified finding
because its primary source was not independently located in this pass.

**Verdict.** The Zhong, Wang & Miao paper is confirmed real, exactly as NOVELTY.md described it,
and it does report both a "subject-dependent" and a "subject-independent" number for the
identical method on the identical dataset. On inspection this is routine in the SEED/SEED-IV
emotion literature, not a one-off: DGCNN and BiDANN report the same dual-protocol structure,
and the within-subject-holdout definition of "subject-dependent" is the dataset's own named
standard. None of this, however, is the comparison N3 needs. In every verified case, "subject-
dependent" denotes a per-subject train/test split on that subject's own trials, with no
cross-subject mixing and therefore no subject-identity leakage of the kind a pooled
random-epoch split across all subjects introduces; it is a different axis from this project's
pooled arm, not a weaker version of it. No paper located in this targeted search, or in B1,
B3, B5, B7 or B8 before it, reports a subject-invariance method's accuracy under both a pooled
random-epoch split across subjects and a subject-disjoint split for the same method on the same
data, on any EEG task, vigilance, workload or emotion. N3's core comparison still has no close
prior art. The practical consequence is narrower than a refutation but real: the paper must be
explicit, probably in a footnote or a terminology note, that "subject-dependent" in the adjacent
SEED/SEED-IV literature does not mean what this project's "pooled" arm means, because a
reviewer who has seen RGNN, DGCNN or BiDANN's dual-protocol tables could otherwise mistake one
for the other at a glance.

## Batch added 2026-10-13: references raised by the internal adversarial review

Each entry below was checked on 2026-10-13: bibliographic data against Crossref or the arXiv
abstract page, and the stated content against the abstract or, where noted, the full text.

**Kamrud, A., Borghetti, B., & Schubert Kabban, C. (2021). The Effects of Individual
Differences, Non-Stationarity, and the Importance of Data Partitioning Decisions for Training
and Testing of EEG Cross-Participant Models.** Sensors 21(9):3225. DOI: 10.3390/s21093225.
Shows, mathematically and on five public datasets, that improper partitioning of
cross-participant EEG models overestimates accuracy: replicating published results under proper
partitioning reduced accuracy, and error rates were underestimated by 35% to 3900%. Notes that
some repositories' ready-made test partitions add to the problem. Verification: title,
authors, journal, volume, issue, article number and abstract confirmed via Crossref.

**Junqueira, B., Aristimunha, B., Chevallier, S., & de Camargo, R. Y. (2024). A systematic
evaluation of Euclidean alignment with deep learning for EEG decoding.** Journal of Neural
Engineering 21(3):036038. DOI: 10.1088/1741-2552/ad4f18; arXiv:2401.10746. Evaluates EA with
deep models trained on several subjects and tested on new subjects. EA improved target-subject
decoding by 4.33% and cut convergence time by more than 70%. Verification: bibliographic data
via Crossref; findings from the arXiv abstract.

**Apicella, A., Isgrò, F., Pollastro, A., & Prevete, R. (2023). On the effects of data
normalization for domain adaptation on EEG data.** Engineering Applications of Artificial
Intelligence 123:106205. DOI: 10.1016/j.engappai.2023.106205; arXiv:2210.01081. On SEED, DEAP
and BCI Competition IV 2a, the choice of normalisation strategy strongly affects performance
under domain adaptation, and in several cases normalisation alone outperforms the
domain-adaptation method. Verification: bibliographic data via Crossref; findings from the
arXiv abstract.

**Li, R., Johansen, J. S., Ahmed, H., Ilyevsky, T. V., Wilbur, R. B., Bharadwaj, H. M., &
Siskind, J. M. (2020). The Perils and Pitfalls of Block Design for EEG Classification
Experiments.** IEEE Transactions on Pattern Analysis and Machine Intelligence, early access
2020. DOI: 10.1109/TPAMI.2020.2973153. Shows that a published EEG classification result
depended on a block design, in which all stimuli of a class were presented together, and
failed under a rapid-event design. The authors attribute this to block-level temporal
correlations present in all EEG data. A rebuttal by Palazzo, Spampinato and colleagues exists
(arXiv:2012.03849). Verification: bibliographic data via Crossref. Crossref lists only the
early-access record, so no volume or pages are cited. Content from the NSF PAR record.

**Chevallier, S., Carrara, I., Aristimunha, B., Guetschel, P., Sedlar, S., Lopes, B., Velut,
S., Khazem, S., & Moreau, T. (2024). The largest EEG-based BCI reproducibility study for open
science: the MOABB benchmark.** arXiv:2404.15319. Re-implements 30 pipelines on 36 public
datasets. The paper defines within-session, cross-session and cross-subject evaluation, but
reports within-session evaluation only ("this paper focuses on the most common evaluation
strategy in the literature, which is within-session evaluation"). In that scheme all trials of
a session are shuffled into five stratified folds. Verification: authors, title and abstract
from the arXiv abstract page; the evaluation sentences quoted from the full-text PDF.

**ema-pandilova (2026). affective-eeg-subject-leakage, revision results re-read 2026-10-13.**
This updates the entry above, from the repository at commit 99612ed.
- **The DREAMER figures are legacy.** The README now heads the section holding the DEAP and
  DREAMER channel split "LEGACY, superseded by the revision analyses". It states that the
  legacy material predates the revision and that "nothing reported in the article rests on
  them". The DREAMER figures in the earlier entry therefore cannot be cited as the audit's
  result.
- **The revision estimates theta's estimand.** The revision scripts include
  `rev1_e3_identity_removal.py` ("Whitening and removal of between-participant directions").
  Its results files, `results/rev1/e3/*.json`, report for DEAP and DREAMER the change in AUC
  from removing k between-participant directions. They report it under a
  participant-overlapping protocol (P2) and a participant-grouped protocol (P3), together with
  the contrast "(P2 change) - (P3 change)". That contrast is the same difference-in-differences
  estimand as theta in this project.
- **Results read.** Only the DEAP valence file was read in full. In it, every such contrast has
  an interval that includes zero; for example, XGBoost at k = 8 gives -0.001
  [-0.028, +0.027].
- **The normalisation script.** `rev1_e4_normalization.py` is a 2x2 normalisation ablation run
  under leave-one-participant-out only.
- **Citation.**
  - The manuscript number given in the README is not cited, because the manuscript is under
    review.
  - The repository is cited as software under its owner's handle, because no full name is
    given.
  - Verification: the README and result files were read directly from the repository. The work
    is not peer reviewed.

**Wu, D. (2025). Revisiting Euclidean alignment for transfer learning in EEG-based
brain-computer interfaces.** Journal of Neural Engineering 22(3):031005. DOI:
10.1088/1741-2552/addd49; arXiv:2502.09203. A review of EA by an author of the method: it
explains the procedure and its correct use, surveys applications and extensions, and states
that "numerous experiments from 13 different BCI paradigms demonstrated its effectiveness and
efficiency". It frames EA as a step that reduces distribution discrepancies between subjects or
sessions in transfer learning. Verification, 2026-10-13: bibliographic data via Crossref;
content and the quotation from the arXiv abstract. Added at the second internal review round.

**Wei, C.-S., Lin, Y.-P., Wang, Y.-T., Lin, C.-T., & Jung, T.-P. (2018). A subject-transfer
framework for obviating inter- and intra-subject variability in EEG-based drowsiness
detection.** NeuroImage 174:407-419. DOI: 10.1016/j.neuroimage.2018.03.032. On a large
simulated-driving EEG dataset, drowsiness models are pooled from other subjects, and a small
amount of alert-baseline calibration data from a new user selects among them. Calibration
time falls by 90% without a significant loss of performance. Verification, 2026-10-13:
bibliographic data via Crossref; content from the Europe PMC abstract. Added at the second
internal review round.

**Li, S., Kawanabe, M., & Kobler, R. J. (2024). SPDIM: Source-Free Unsupervised Conditional
and Label Shift Adaptation in EEG.** arXiv:2411.07249. It introduces a generative model of
EEG domain shifts. It shows that prior Riemannian statistical alignment methods on the SPD
manifold "can compensate for specific marginal and conditional distribution shifts but hurt
generalization under label shifts", that is, when class proportions differ between domains.
It proposes SPDIM as a remedy. Verification, 2026-10-13: authors, title and the quoted finding
from the arXiv abstract page. A conference version may exist, but its venue was not verified,
so the paper is cited as an arXiv preprint. Added at the third internal review round.

**Kobler, R. J., Hirayama, J., Zhao, Q., & Kawanabe, M. (2022). SPD domain-specific batch
normalization to crack interpretable unsupervised domain adaptation in EEG.**
arXiv:2206.01323. It proposes SPD domain-specific momentum batch normalisation (SPDDSMBN), which
maps domain-specific SPD inputs to domain-invariant outputs for inter-session and
inter-subject transfer. It is evaluated on 6 BCI datasets. Verification, 2026-10-13: authors,
title and content from the arXiv abstract page. The venue was not verified, so the paper is
cited as an arXiv preprint. Added at the third internal review round.

**Del Pup et al. 2025, DOI added (2026-10-13).** Crossref confirms DOI
10.1016/j.compbiomed.2025.110608 for "The role of data partitioning on the performance of
EEG-based deep learning models in supervised cross-subject analysis: A preliminary study",
Computers in Biology and Medicine 196:110608.

**He, H., & Wu, D. (2020). Different Set Domain Adaptation for Brain-Computer Interfaces: A
Label Alignment Approach.** IEEE Transactions on Neural Systems and Rehabilitation Engineering
28(5):1091-1108. DOI: 10.1109/TNSRE.2020.2980299. It proposes label alignment (LA), which
aligns the source label space with the target label space. LA needs as few as one labelled
sample from each class of the target subject and can serve as a preprocessing step. Unlike
EA, it is class-aware. Verification, 2026-10-15: bibliographic data via Crossref; content
from the Europe PMC abstract. Added at the fourth internal review round.

**Mellot, A., Collas, A., Rodrigues, P. L. C., Engemann, D., & Gramfort, A. (2023).
Harmonizing and aligning M/EEG datasets with covariance-based techniques to enhance predictive
regression modeling.** Imaging Neuroscience 1:imag-1-00040. DOI: 10.1162/imag_a_00040. It
studies dataset shift in M/EEG covariance representations, using model-based alignment
methods built from three steps: re-centering, re-scaling and rotation. Verification,
2026-10-15: bibliographic data and abstract via Crossref. Added at the fourth internal review
round.

**Li et al. 2020 (Perils and Pitfalls of Block Design), volume and pages added (2026-10-15).**
Semantic Scholar's record for DOI 10.1109/TPAMI.2020.2973153 gives IEEE TPAMI volume 43,
pages 316-333. Crossref still lists only the early-access record. The year is kept as 2020,
the early-access date.

**Chu, S., Li, S., Kawanabe, M., & Kobler, R. (2026). Rectifying Geometric Misalignment: Online
Source-Free Adaptation for Class-Imbalanced EEG.** arXiv:2608.05315. It states that Riemannian
alignment methods such as the Riemannian Centering Transformation (RCT) "implicitly assume
balanced class priors". When label distributions vary (label shift), standard alignment
"geometrically misalign[s] the target data distributions". It proposes OSPDIM as a remedy.
Verification, 2026-10-15: authors, title, date and the quotations from the arXiv abstract page.
A conference acceptance is mentioned only in the arXiv comments and was not confirmed, so the
paper is cited as an arXiv preprint. Added at the fifth internal review round.

**SPDIM venue confirmed (2026-10-15).** The ICLR 2025 proceedings page
(proceedings.iclr.cc, paper hash fc6cd575b8340be6ee70beaed9ca4015) lists "SPDIM: Source-Free
Unsupervised Conditional and Label Shift Adaptation in EEG". It is now cited as ICLR 2025.

**Cao et al. 2019, recording site and reference (2026-10-15).** The Europe PMC full text
(PMC6472414) states that the data were collected at National Chiao Tung University, Taiwan,
from 2005 to 2012. Two reference electrodes (A1, A2) were placed on the mastoid bones.

**Pandilova revision, all four identity-removal files read (2026-10-15).** The files are
results/rev1/e3/{DEAP,DREAMER}_{arousal,valence}.json at commit 99612ed. The contrast
"(P2 change) - (P3 change)" has 8 intervals per DEAP file and 6 per DREAMER file, 28 in all.
Two exclude zero, both on DEAP arousal with XGBoost:
- k = 16: -0.038 [-0.076, -0.002];
- k = 24: -0.086 [-0.135, -0.028].
In both, removal raised AUC more under the participant-grouped protocol, which narrows the gap.
All other intervals include zero.

**Jeong revision analysis E3c, read 2026-10-15.** From the repository at commit d9de60d:
`test/experiments/revision/e3_subject_info.py` and
`results/revision/stats_rev1_e3c_contrasts.csv`.
- **What it runs.** Two transductive variants. Feature centring subtracts each subject's mean
  tangent feature. Riemannian re-centering re-centres each subject's covariances on their
  Riemannian mean. Both use the test subject's own data. Each variant is scored under
  trial-random, run-disjoint and subject-disjoint protocols on PhysioNet motor
  movement/imagery (n = 109).
- **What the contrasts file reports.** For each variant, the remaining "subject overlap
  component", run-disjoint minus subject-disjoint accuracy within that variant, and the
  "run temporal component".
  - Under Riemannian re-centering, the subject-overlap component is +0.017 to +0.033 across
    the five task rows. All intervals exclude zero, with Holm p from 1e-10 to .009.
  - The run-temporal component is near zero.
- **What it does not report.** No change relative to the unaligned decoder is computed in this
  file, so it is not a theta-style difference-in-differences. A reviewer at round 6 read it as
  one; that reading is not supported by the file's columns (mean_a and mean_b are the two
  protocols within one variant).
- **What it shows.** On motor imagery, a subject-overlap inflation remains after transductive
  per-subject re-centering.
- Verification: script and results file read directly from the repository. Not peer reviewed.

**Kapoor, S., & Narayanan, A. (2023). Leakage and the reproducibility crisis in
machine-learning-based science.** Patterns 4(9):100804. DOI: 10.1016/j.patter.2023.100804. A
survey of 17 fields where leakage was found, affecting 294 papers. It introduces a taxonomy of
eight types of leakage and proposes model info sheets. Verification, 2026-10-15: bibliographic
data via Crossref; content from the Europe PMC abstract. The abstract does not itself say that
preprocessing fitted on test data is one of the eight types, so the paper cites this work only
for leakage in general. Added at the sixth internal review round.

**Kobler et al. 2022, venue confirmed (2026-10-15).** Crossref record 10.52202/068431-0450:
Advances in Neural Information Processing Systems 35, pages 6219-6235. Now cited as NeurIPS
2022.

**Wu 2025, paradigm count checked (2026-10-15).** The published Journal of Neural Engineering
abstract (via Crossref) says "13 different BCI paradigms", matching the citation. arXiv v1
reportedly said 10.

**Schroeder, F., Fairclough, S., Dehais, F., & Richins, M. (2025). The impact of cross-validation
choices on pBCI classification metrics: lessons for transparent reporting.** Frontiers in
Neuroergonomics 6:1582724. DOI: 10.3389/fnrgo.2025.1582724. Across three EEG n-back datasets (74
participants), it compares cross-validation schemes that respect or ignore the block structure of
data collection. The relative performance of classifiers varies significantly with the scheme:
Riemannian minimum-distance accuracies differ by up to 12.7%, and FBCSP-based results differ as
well. Verification, 2026-10-17: bibliographic data and abstract via Crossref. Which datasets were
used is not stated in the abstract and is not cited. Added at the ninth internal review round.

**Jeong README, second figure (2026-10-17).** The README also states that centring each subject
on its own mean "raised cross-subject accuracy by 0.08". It is now cited alongside the 70% figure.

**Albuquerque, I., Monteiro, J., Rosanne, O., & Falk, T. H. (2022). Estimating distribution
shifts for predicting cross-subject generalization in electroencephalography-based mental
workload assessment.** Frontiers in Artificial Intelligence 5:992732. DOI:
10.3389/frai.2022.992732. It estimates marginal and conditional shifts between subjects on
workload EEG recorded during treadmill running and stationary cycling. It shows how different
normalisation schemes change those shifts, and how the shifts relate to accuracy on unseen
participants. Verification, 2026-10-17: bibliographic data and abstract via Crossref. The
reviewer's narrower claim, that per-subject z-scoring mitigated both kinds of shift, is not in
the abstract and is not cited. Added at the twelfth internal review round.

## Batch added 2026-11-04: statistical references for the Mathematics version

**Bates, S., Hastie, T., & Tibshirani, R. (2024). Cross-validation: what does it estimate and
how well does it do it?** *Journal of the American Statistical Association*, 119(546),
1434–1445. DOI 10.1080/01621459.2023.2197686. Shows that cross-validation estimates the average
error over training sets drawn from the population rather than the error of the fitted model,
and that naive intervals undercover. Cited for the principle that an evaluation protocol defines
an estimand, which this paper applies to the pooled and subject-disjoint protocols.
Verification, 2026-11-04: bibliographic data via Crossref; abstract and section structure read.

**Varoquaux, G. (2018). Cross-validation failure: small sample sizes lead to large error bars.**
*NeuroImage*, 180, 68–77. DOI 10.1016/j.neuroimage.2017.06.061. Cited for the width of
cross-validation error bars at neuroimaging sample sizes, which motivates subject-level
intervals here. Verification, 2026-11-04: bibliographic data via Crossref; abstract and section
structure read.

**Efron, B., & Tibshirani, R. J. (1994). An Introduction to the Bootstrap.** Chapman and
Hall/CRC. DOI 10.1201/9780429246593. Cited for the percentile bootstrap interval. Verification,
2026-11-04: bibliographic data via Crossref.

**Good, P. I. (2005). Permutation, Parametric and Bootstrap Tests of Hypotheses** (3rd ed.).
Springer Series in Statistics. Springer. DOI 10.1007/b138696. Cited for the sign-flip
permutation test of a paired mean. Verification, 2026-11-04: DOI resolves to the Springer
record; title, series and year via Crossref.

**Holm, S. (1979). A simple sequentially rejective multiple test procedure.** *Scandinavian
Journal of Statistics*, 6(2), 65–70. JSTOR 4615733. Cited for the Holm procedure and its
control of the familywise error rate. Verification, 2026-11-04: bibliographic data (volume,
issue, pages, JSTOR stable URL) confirmed from two independent catalogue records.

**Lakens, D. (2017). Equivalence tests: a practical primer for t tests, correlations, and
meta-analyses.** *Social Psychological and Personality Science*, 8(4), 355–362. DOI
10.1177/1948550617697177. Cited for reading an interval against an equivalence margin.
Verification, 2026-11-04: bibliographic data via Crossref.

## Batch added 2026-11-05: references for the restructured Mathematics version

**Gelman, A., & Stern, H. (2006). The difference between "significant" and "not significant" is
not itself statistically significant.** *The American Statistician*, 60(4), 328–331. DOI
10.1198/000313006X152649. Cited for the principle that a comparison of two effects requires a test
of their difference, which is the interaction contrast studied here. Verification, 2026-11-05:
bibliographic data via Crossref.

**Nieuwenhuis, S., Forstmann, B. U., & Wagenmakers, E.-J. (2011). Erroneous analyses of
interactions in neuroscience: a problem of significance.** *Nature Neuroscience*, 14(9),
1105–1107. DOI 10.1038/nn.2886. Of 157 papers in five leading journals where the comparison of two
effects arose, 79 compared their significance instead of testing the difference. Cited for how
common that error is. Verification, 2026-11-05: bibliographic data via Crossref; counts from the
PubMed abstract.

**Barr, D. J., Levy, R., Scheepers, C., & Tily, H. J. (2013). Random effects structure for
confirmatory hypothesis testing: Keep it maximal.** *Journal of Memory and Language*, 68(3),
255–278. DOI 10.1016/j.jml.2012.11.001. States that random-intercepts-only mixed models applied to
within-subject manipulations "can have catastrophically high Type I error rates". Cited as the
anti-conservative case of Corollary 1, which also gives the conservative case. Verification,
2026-11-05: Crossref; sentence read in the author-hosted PDF.

**Rosenblatt, M., Tejavibulya, L., Jiang, R., Noble, S., & Scheinost, D. (2024). Data leakage
inflates prediction performance in connectome-based machine learning models.** *Nature
Communications*, 15, 1829. DOI 10.1038/s41467-024-46150-w. Feature-selection leakage and repeated
subjects inflate prediction performance; small datasets make it worse. Cited with the leakage
literature. Verification, 2026-11-05: Crossref; abstract read in the publisher PDF.

**Kapoor, S., Cantrell, E. M., Peng, K., et al. (2024). REFORMS: Consensus-based recommendations
for machine-learning-based science.** *Science Advances*, 10(18), eadk3452. DOI
10.1126/sciadv.adk3452. A 32-item reporting checklist in eight modules. Cited for the checklist
supplied with the Mathematics version. Verification, 2026-11-05: Crossref; abstract via PMC.

**Gulrajani, I., & Lopez-Paz, D. (2021). In search of lost domain generalization.** ICLR 2021,
https://openreview.net/forum?id=lQdXeXDoWtI. Under a fixed model-selection protocol, no domain
generalisation algorithm beat empirical risk minimisation by more than one point. Cited as a
precedent for an evaluation protocol reversing conclusions about methods meant to generalise.
Verification, 2026-11-05: title, authors, venue and OpenReview link via the ML Anthology record.

**Benavoli, A., Corani, G., Demšar, J., & Zaffalon, M. (2017). Time for a change: a tutorial for
comparing multiple classifiers through Bayesian analysis.** *Journal of Machine Learning
Research*, 18(77), 1–36. https://www.jmlr.org/papers/v18/16-305.html. Introduces a region of
practical equivalence for classifier comparisons. Cited alongside the equivalence margin of the
decision rule. Verification, 2026-11-05: JMLR listing; section structure read via arXiv 1606.04316.

**Wang, T., Ke, Y., He, F., & Ming, D. (2024). Improving EEG-based cross-subject mental workload
classification performance with Euclidean-aligned periodic and aperiodic features.** 46th Annual
International Conference of the IEEE EMBC, 1–4. DOI 10.1109/EMBC53108.2024.10782484. Aligned
periodic and aperiodic spectral features reached 0.791 cross-subject accuracy against 0.731 for
unaligned power spectral density features. Cited as evidence that alignment can help spectral
features, against which the band-power result here is set. Verification, 2026-11-05: Crossref;
findings from the abstract only, full text not read.

**Franklin, J. M., Schneeweiss, S., Polinski, J. M., & Rassen, J. A. (2014). Plasmode simulation
for the evaluation of pharmacoepidemiologic methods in complex healthcare databases.**
*Computational Statistics & Data Analysis*, 72, 219–226. DOI 10.1016/j.csda.2013.10.018. Cited for
the plasmode design, which resamples observed data and imposes a known effect. Verification,
2026-11-05: Crossref.

## Batch added 2026-11-05: repeated-measures theory for Theorem 1 of the Mathematics version

**Box, G. E. P. (1954). Some theorems on quadratic forms applied in the study of analysis of
variance problems, II.** *The Annals of Mathematical Statistics*, 25(3), 484–498. DOI
10.1214/aoms/1177728717. Effects of unequal variances and correlated errors on the two-way
classification; source of the approximation behind sphericity corrections. Cited for the bias of
pooled-error tests when the contrast covariance is not spherical. Verification, 2026-11-05: Crossref.

**Greenhouse, S. W., & Geisser, S. (1959). On methods in the analysis of profile data.**
*Psychometrika*, 24(2), 95–112. DOI 10.1007/BF02289823. Cited with Box (1954) for corrections of
repeated-measures tests under non-sphericity. Verification, 2026-11-05: Crossref.

**Huynh, H., & Feldt, L. S. (1970). Conditions under which mean square ratios in repeated
measurements designs have exact F-distributions.** *Journal of the American Statistical
Association*, 65(332), 1582–1589. DOI 10.1080/01621459.1970.10481187. Cited for sphericity as the
condition for exact pooled-error tests. Verification, 2026-11-05: Crossref.

**Imhof, J. P. (1961). Computing the distribution of quadratic forms in normal variables.**
*Biometrika*, 48(3/4), 419–426. DOI 10.2307/2332763. Cited for the numerical evaluation of
Theorem 1; `experiments/exp31_coverage_theory.py` implements its inversion formula, checked
against Monte Carlo by `tests/test_coverage_formula.py`. Verification, 2026-11-05: Crossref.

**Barr, D. J. (2013). Random effects structure for testing interactions in linear mixed-effects
models.** *Frontiers in Psychology*, 4, 328. DOI 10.3389/fpsyg.2013.00328. Simulations of 2 x 2
designs with replicated observations: omitting the by-subject random slope of the interaction gave
unacceptably high Type I error. Cited for that result. Verification, 2026-11-05: Crossref; finding
from the PMC abstract and summary, full text not read.

## Batch added 2026-11-06: prior work on pooled error terms, which Proposition 2 specialises

**Gurka, M. J., Edwards, L. J., & Muller, K. E. (2011). Avoiding bias in mixed model inference
for fixed effects.** *Statistics in Medicine*, 30(22), 2696–2707. DOI 10.1002/sim.4293. For
complete, balanced Gaussian data, gives the exact null distribution of mixed-model Wald tests when
compound symmetry is assumed wrongly, as Pr{Q <= 0} for a quadratic form with eigenvalue weights,
and its large-sample limit; Corollary 1 states that the wrong assumption inflates Type I error,
proved by counterexample (group x linear time, p = 5 and 10). No condition for the direction of
the bias is given, and conservative tests under misspecified compound symmetry are not discussed.
The exact coverage of the Mathematics version's Theorem 1 is a special case, so it is now cited as
Proposition 2 of this result. Verification, 2026-11-06: Crossref; full text read (author
manuscript, PMC3396027).

**Boik, R. J. (1981). A priori tests in repeated measures designs: Effects of nonsphericity.**
*Psychometrika*, 46(3), 241–255. DOI 10.1007/BF02293733. Derives upper and lower bounds on the size
and power of a priori repeated-measures F tests under nonsphericity; small departures (.97 <=
epsilon < 1) can seriously affect both; recommends separate rather than pooled error terms.
Cited for these statements only. Verification, 2026-11-06: Crossref; abstract read; the full
text is paywalled and was not read, so whether it states the variance-ratio condition of
Corollary 1 is unknown.

**Maxwell, S. E. (1980). Pairwise multiple comparisons in repeated measures designs.** *Journal
of Educational Statistics*, 5(3), 269–287. DOI 10.3102/10769986005003269. Monte Carlo: Tukey's
WSD, which uses a pooled error term, inflates alpha when sphericity fails; recommends Bonferroni
with a separate error term per comparison. Verification, 2026-11-06: Crossref; abstract read.

**Mitzel, H. C., & Games, P. A. (1981). Circularity and multiple comparisons in repeated measure
designs.** *British Journal of Mathematical and Statistical Psychology*, 34(2), 253–259. DOI
10.1111/j.2044-8317.1981.tb00635.x. Reported that under nonsphericity the pooled error term in
pairwise comparisons can give either lenient or conservative Type I error rates, and recommended
separate error terms. Verification, 2026-11-06: Crossref for the bibliographic data; the content
is from the account in Field (1998), "A bluffer's guide to sphericity", BPS-MSC Newsletter 6(1);
the original was not read.

**Lawhern, V. J., Solon, A. J., Waytowich, N. R., Gordon, S. M., Hung, C. P., & Lance, B. J.
(2018). EEGNet: a compact convolutional neural network for EEG-based brain-computer
interfaces.** *Journal of Neural Engineering*, 15(5), 056013. DOI 10.1088/1741-2552/aace8c.
Introduces the depthwise-separable architecture used, through braindecode, for the post hoc
EEGNet decoder of Deviation 18. Verification, 2026-11-07: PubMed (PMID 29932424); abstract read.

**Roberts, D. R., Bahn, V., Ciuti, S., Boyce, M. S., Elith, J., et al. (2017). Cross-validation
strategies for data with temporal, spatial, hierarchical, or phylogenetic structure.** *Ecography*,
40(8), 913-929. DOI 10.1111/ecog.02881. Review with simulations and case studies: blocked
cross-validation, splitting by group, space or time, usually estimates prediction error on new
data better than random splitting when the data are dependent. Cited to show that the
pooled-versus-grouped question is not specific to EEG. Verification, 2026-11-23: bibliographic
data and abstract from institutional repository listings (University of Melbourne, Wright State
University) and the Dryad companion dataset; full text not read; the author list in the bib
entry is truncated after the fifth author.

## Batch added 2026-11-26: wearable datasets for the analysis of Deviation 23

**Weiss, G. (2019). WISDM Smartphone and Smartwatch Activity and Biometrics Dataset.** UCI Machine
Learning Repository. DOI 10.24432/C5HK59. Accelerometer and gyroscope recordings of 18 activities
from 51 subjects, with features supplied for 10-s windows; the watch-accelerometer features are
used. Verification, 2026-11-26: DataCite record; the release's own description read.

**Reyes-Ortiz, J., & Anguita, D. (2013). Human Activity Recognition Using Smartphones.** UCI
Machine Learning Repository. DOI 10.24432/C54S4K. Smartphone inertial signals of 30 subjects and 6
activities with 561 supplied features. Verification, 2026-11-26: DataCite record; the release's
README read.

**Schmidt, P., Reiss, A., Duerichen, R., Marberger, C., & Van Laerhoven, K. (2018). Introducing
WESAD, a multimodal dataset for wearable stress and affect detection.** *Proceedings of the 20th
ACM International Conference on Multimodal Interaction*, 400–408. DOI 10.1145/3242969.3242985.
Chest- and wrist-worn physiological and motion signals from 15 subjects under baseline, stress and
amusement. Verification, 2026-11-26: Crossref (first four authors listed there); the release's
readme read.

## Batch added 2026-12-03: references for the BBBD earable paper

**Madsen, J., Kuppa, N., & Parra, L. C. (2026). The Brain, Body, and Behaviour Dataset (BBBD): Multimodal Recordings during Educational Videos.** *Scientific Data*. DOI: 10.1038/s41597-026-07215-1. This is the dataset paper for the primary data. Verification: the citation and DOI come from the dataset's own documentation file (llms.txt) on the official BBBD site. The Zenodo record (dated 2026-03-26) and the bioRxiv preprint (10.1101/2025.04.29.651259) confirm the title and authors. Volume and article number could not be retrieved, so the entry gives the DOI only.

**Madsen, J., & Parra, L. C. (2025). Attentional state, not trait, predicts test performance in video-based learning.** *iScience*, 28(10), 113622. DOI: 10.1016/j.isci.2025.113622. This paper is the closest prior work. It reports CorrCA-based ISC on a 64-channel montage on the same BBBD experiments (N = 152), and finds that ISC predicts quiz performance and is reduced by distraction. Verification: PubMed record PMID 41126884 and the full text in PMC12538096.

**Madsen, J., Júlio, S. U., Gucik, P. J., Steinberg, R., & Parra, L. C. (2021). Synchronized eye movements predict test scores in online video education.** *PNAS*, 118(5), e2016980118. DOI: 10.1073/pnas.2016980118. Verification: PubMed record PMID 33509928.

**Cohen, S. S., Madsen, J., Touchan, G., Robles, D., Lima, S. F. A., Henin, S., & Parra, L. C. (2018). Neural engagement with online educational videos predicts learning performance for individual students.** *Neurobiology of Learning and Memory*, 155, 60–64. DOI: 10.1016/j.nlm.2018.06.011. Verification: PubMed record PMID 29953947.

**Dmochowski, J. P., Sajda, P., Dias, J., & Parra, L. C. (2012). Correlated components of ongoing EEG point to emotionally laden attention -- a possible marker of engagement?** *Frontiers in Human Neuroscience*, 6, 112. DOI: 10.3389/fnhum.2012.00112. Verification: PubMed record PMID 22623915.

**Poulsen, A. T., Kamronn, S., Dmochowski, J., Parra, L. C., & Hansen, L. K. (2017). EEG in the classroom: Synchronised neural recordings during video presentation.** *Scientific Reports*, 7, 43916. DOI: 10.1038/srep43916. Verification: PubMed record PMID 28266588.

**Debener, S., Emkes, R., De Vos, M., & Bleichner, M. (2015). Unobtrusive ambulatory EEG using a smartphone and flexible printed electrodes around the ear.** *Scientific Reports*, 5, 16743. DOI: 10.1038/srep16743. Verification: PubMed record PMID 26572314.

**Holtze, B., Rosenkranz, M., Jaeger, M., Debener, S., & Mirkovic, B. (2022). Ear-EEG measures of auditory attention to continuous speech.** *Frontiers in Neuroscience*, 16, 869426. DOI: 10.3389/fnins.2022.869426. This study reports around-the-ear ISC tracking auditory attention to speech. It does not cover video or learning outcomes. Verification: PubMed record PMID 35592265.

**Kidmose, P., Looney, D., Ungstrup, M., Rank, M. L., & Mandic, D. P. (2013). A study of evoked potentials from ear-EEG.** *IEEE Transactions on Biomedical Engineering*, 60(10), 2824–2830. DOI: 10.1109/TBME.2013.2264956. Verification: PubMed record PMID 23722447.

## Batch added 2026-12-28: external datasets and closest prior work for the BBBD earable paper

**Ki, J. J., Kelly, S. P., & Parra, L. C. (2016). Attention strongly modulates reliability of neural responses to naturalistic narrative stimuli.** *The Journal of Neuroscience*, 36(10), 3092–3101. DOI: 10.1523/JNEUROSCI.2942-15.2016. ISC of attentive against backward-counting listeners and viewers. Verification: DOI metadata and PubMed abstract; the full text was not available, so which group served as reference is not stated here.

**Laforge, G., Gonzalez-Lara, L. E., Owen, A. M., & Stojanoski, B. (2020). Individualized assessment of residual cognition in patients with disorders of consciousness.** *NeuroImage: Clinical*, 28, 102472. DOI: 10.1016/j.nicl.2020.102472. Compares individuals with a stored reference group. Verification: DOI metadata.

**Rosenkranz, M., Holtze, B., Jaeger, M., & Debener, S. (2021). EEG-based intersubject correlations reflect selective attention in a competing speaker scenario.** *Frontiers in Neuroscience*, 15, 685774. DOI: 10.3389/fnins.2021.685774. Verification: DOI metadata.

**Geirnaert, S., Kappel, S. L., & Kidmose, P. (2025). A direct comparison of simultaneously recorded scalp, around-ear and in-ear EEG for neural selective auditory attention decoding to speech.** *Scientific Reports*, 15. DOI: 10.1038/s41598-025-25576-2. Source of the Ear-SAAD data (Zenodo 16536441). Verification: DOI metadata and the data release.

**Rathnayake, T., Subasingha, S., Nawarathne, M., Sumathipala, P., & Vidanaralage, A. J. (2026). EEG based classification of attentive and distracted states during video based learning.** *2026 IEEE International Research Conference on Smart Computing and Systems Engineering (SCSE)*, 1–6. DOI: 10.1109/scse70081.2026.11499773. Trained classifiers on the same BBBD conditions; leave-one-subject-out SVM accuracy .60. Verification: DOI metadata and abstract.

**Dhindsa, K., Acai, A., Wagner, N., Bosynak, D., Kelly, S., Bhandari, M., Petrisor, B., & Sonnadara, R. R. (2019). Individualized pattern recognition for detecting mind wandering from EEG during live lectures.** *PLOS ONE*, 14(9), e0222276. DOI: 10.1371/journal.pone.0222276. Data at OSF ywztx. Verification: DOI metadata and full text.

**Leng, Z., Eyal, E., Shi, Y., He, J., Liu, Y., & Plötz, T. (2026). EduGage: A multimodal dataset and benchmark for sensor-based momentary assessment of engagement in self-guided video learning.** *Proceedings of the ACM on Interactive, Mobile, Wearable and Ubiquitous Technologies*, 10(4), 1-42. DOI: 10.1145/3857993. Verification: Crossref record, 2026-12-29 (the record gives pages 1-42 and no article number). The article describes the dataset below.

**Jaeger, M., Mirkovic, B., Bleichner, M. G., & Debener, S. (2020). Decoding the attended speaker from EEG using adaptive evaluation intervals captures fluctuations in attentional listening.** *Frontiers in Neuroscience*, 14, 603. DOI: 10.3389/fnins.2020.00603. First of the two source studies of OpenNeuro ds004015. Verification: Crossref record, 2026-12-29.

**Leng, Z., Eyal, E., Shi, Y., Liu, Y., & He, J. (2026). EduGage Dataset.** figshare. DOI: 10.6084/m9.figshare.32145994.v9. Verification: figshare record and the README of the release.

**Barachant, A., Bonnet, S., Congedo, M., & Jutten, C. (2012). Multiclass Brain–Computer Interface Classification by Riemannian Geometry.** *IEEE Transactions on Biomedical Engineering*, 59(4), 920–928. DOI: 10.1109/TBME.2011.2172210. Verification: DOI metadata.

**Tserendondog, T., Gotov, B.-E., Luvsansambuu, U., Pae, D.-S., & Park, H. (2026). Neural synchrony and attention dynamics during naturalistic video viewing: a gender comparison using EEG and deep learning approaches.** *Biomedical Signal Processing and Control*, 119, 109763. DOI: 10.1016/j.bspc.2026.109763. 74 adults, one silent video of 117 s, 14 channels; compares ISC between men and women. No test of attention to teaching material and no classification of new people. Verification: Crossref record and abstract (OpenAlex), 2026-12-30; full text not read.

**Wilroth, J., Keding, O., Skoglund, M. A., Sandsten, M., Enqvist, M., & Alickovic, E. (2026). Neural tracking of sustained attention, attention switching, and natural conversation in audiovisual environments using wearable EEG.** *European Journal of Neuroscience*, 63(9), e70538. DOI: 10.1111/ejn.70538. 24 listeners, 44 scalp and 20 cEEGrid electrodes; scalp classification 55 to 70%, weaker results around the ear. Verification: Crossref record with abstract and arXiv 2601.15097, 2026-12-30.

Rathnayake et al. (2026), entry above: abstract read again on 2026-12-30 (OpenAlex). 30 participants of BBBD Experiment 2, video stim01 only, 4-s windows with 2-s overlap, 15 band-power features from frontal, parietal and occipital regions, leave-one-subject-out; SVM accuracy .6027 on windows.
