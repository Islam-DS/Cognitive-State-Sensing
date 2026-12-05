# Figure captions

Manuscript-ready captions for `fig1`–`fig7`. Each pairs with the corresponding panel-lettered
figure in this folder; none of this text is drawn onto the images themselves: the images
carry data and method only, per the figure redesign documented in `README.md`. Statistics
throughout are paired Wilcoxon signed-rank tests, subject as the unit of inference, with
95% bootstrap confidence intervals from subject-level resampling; `*** p<0.001, ** p<0.01,
* p<0.05, n.s. not significant`, matching the markers drawn on each figure.

---

**Figure 1. Subject-independent evaluation costs real accuracy on every dataset tested, in
every label framing.** Balanced accuracy of an identical gradient-boosted-tree baseline,
evaluated two ways on the same features: leave-one-subject-out (honest) and stratified
pooled cross-validation (leaky). Each point is one subject; thin lines connect the same
subject's honest and leaky score; diamonds are the group mean ± 95% CI; the dashed line is
chance. (a) SEED-VIG, drowsy-vs-alert (n = 21 recordings): 0.655 to 0.797, Δ = +0.143 (95%
CI [0.094, 0.194]), p = 9.5×10⁻⁶. (b) STEW, 3-level workload rating (n = 45 subjects):
0.551 to 1.000, Δ = +0.389 (95% CI [0.300, 0.478]), p = 1.2×10⁻⁷; the pooled arm reaches
exact ceiling. (c) STEW, rest-vs-task (lo/hi) framing of the same 45 subjects: 0.900 to 1.000,
Δ = +0.100 (95% CI [0.044, 0.167]), p = 0.0027. (d) CL-Drive, 3-level cognitive load while
driving, 4-channel consumer earbud hardware (n = 18 subjects): 0.408 to 0.562, Δ = +0.154
(95% CI [0.093, 0.211]), p = 0.0005. All four gaps point the same direction in the large
majority of subjects; none of the four honest estimates is close to its own leaky estimate.

---

**Figure 2. The question asked moves the number more than the split does.** STEW, honest
(leave-one-subject-out) evaluation only, no partition leakage in any bar. Partition effect
(leaky − honest) is shown separately for each label framing; the framing effect is the honest
lo/hi score minus the honest rating score, same 45 subjects, same model. Partition effect,
rating framing: +0.389 (p = 1.2×10⁻⁷). Partition effect, lo/hi framing: +0.100 (p = 0.0027).
Framing effect, honest evaluation only: +0.349; larger than the partition effect on the
easier framing and comparable to the partition effect on the harder one, from changing only
which question the same honestly-evaluated model is asked. The framing effect is reported as
an estimate rather than a significance-tested comparison; it is not an independent paired
sample in the same sense as the two partition effects (see `docs/results.md`, Experiment 5).

---

**Figure 3. Removing temporal adjacency leaves the leakage gap almost entirely intact:
identity, not nearby-in-time epochs, is what the pooled split exploits.** SEED-VIG,
same gradient-boosted-tree baseline and features as Figure 1, three splits holding
different variables constant: leave-one-subject-out (no identity, no adjacency available to
train on), block-pooled (subject identity available, 120-second contiguous blocks prevent
any test epoch from having a training epoch drawn from nearby in the same recording), and
random-pooled (both available). LOSO 0.655; block-pooled 0.781, Δ from LOSO = +0.127 (95% CI
[0.078, 0.179]), p = 3.1×10⁻⁵; random-pooled 0.797, Δ from LOSO = +0.143. Block-pooled
recovers 89% of the full random-pooled gap despite eliminating near-epoch adjacency
entirely, and its 95% CI overlaps substantially with random-pooled's. If near-duplicate,
temporally adjacent epochs were the mechanism, removing them should have pulled performance
back toward the LOSO level; it did not. n = 21 recordings, all three conditions.

---

**Figure 4. Two channels perform indistinguishably from a full montage; a location
advantage is detectable on real earbud hardware but not on a constructed research-cap
comparison at the same channel count.** (a) SEED-VIG, EEGNet, leave-one-subject-out, 21
recordings, five channel/location conditions built from the 17-channel research montage.
Ear-adjacent 6-channel vs. size-matched non-ear 6-channel: 0.659 vs. 0.607, Δ = +0.052 (95%
CI [0.029, 0.076]), p = 0.0004. The same comparison reduced to 2 channels each (T7/T8 vs.
O1/O2): 0.633 vs. 0.632, Δ = +0.001 (95% CI [−0.036, 0.039]), p = 0.79 (n.s.): the location
effect detectable at six channels does not survive to earbud-relevant scale on this
constructed comparison. (b) CL-Drive, gradient-boosted-tree baseline, leave-one-subject-out,
18 subjects, on genuine 4-channel Muse earbud hardware. Behind-ear (TP9, TP10) vs. frontal
(AF7, AF8): 0.400 vs. 0.352, Δ = +0.048 (95% CI [−0.001, 0.093]), p = 0.038: a real but weak
effect, borderline by the bootstrap interval, nominally significant by the paired test, not
well powered beyond that at n = 18. All four channels together are statistically
indistinguishable from the behind-ear pair alone (p = 0.47), not shown as a separate
condition here (see `docs/results.md`, Experiment 8).

---

**Figure 5. Subject identity is almost perfectly recoverable from the exact features used
for the vigilance task, and least recoverable from the ear-adjacent channels specifically.**
SEED-VIG, 21-way subject classification on the same band-power feature matrix used
throughout, within-subject held-out epochs (not leave-one-subject-out: the question is
whether identity is recoverable at all). (a) Full 17-channel feature vector reaches 99.3%
accuracy against a 21-way chance level of 8.7%. (b) Single-channel identity accuracy, every
channel, sorted; the six ear-adjacent channels (teal: FT7, FT8, T7, T8, TP7, TP8) are the
six weakest individually (49.8–56.6%), while posterior/parietal channels are the strongest
individually (62–64%); the full 99.3% emerges only from the combination across all 17. This
motivates Experiment 7 (Figure 3): identity is not concentrated in a single channel or band,
so isolating whether it (rather than temporal adjacency) drives the partition gap required
a split design that holds identity constant while removing adjacency, not a channel-removal
test.

---

**Figure 6. The partition gap is not an artefact of a weak feature representation.**
SEED-VIG, leave-one-subject-out vs. pooled cross-validation, same 21 recordings, two
unrelated model families on the same task. (a) Band-power features with a gradient-boosted
tree: 0.655 to 0.797, Δ = +0.143, p = 9.5×10⁻⁶. (b) EEGNet on raw filtered signal, no
hand-built features: 0.643 to 0.762, Δ = +0.119 (95% CI [0.086, 0.154]), p = 1.9×10⁻⁶. The
gap is the same order of magnitude and equally significant under a materially different
model family with direct access to raw spatial and temporal structure; the honest ceiling
itself did not rise (0.643 vs. 0.655, not significantly different), indicating the limit is
in the task or the labels rather than the feature representation.

---

**Figure 7. Where the ear-adjacent and contrast channels physically sit on each montage
used in this project.** Schematic electrode layouts, approximate 10-20/10-10 positions
viewed from above (nose up), not to clinical digitisation scale. (a) SEED-VIG's 17-channel
research cap: the six ear-adjacent channels used throughout (teal: FT7, FT8, T7, T8, TP7,
TP8) and the six-channel posterior/occipital contrast used in Experiments 3–4 (amber: CP1,
CP2, PO3, PO4, O1, O2); the remaining five channels (grey) were recorded but used in neither
contrast set. (b) CL-Drive's 4-channel consumer Muse montage: the true behind-ear pair
(teal: TP9, TP10) and the true frontal pair (amber: AF7, AF8) compared directly in Figure 4b;
the first channel-location comparison in this project run on hardware built the way an
earbud actually is, rather than a research-cap electrode subset standing in for one.
