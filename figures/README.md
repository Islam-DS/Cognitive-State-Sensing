# Figures

Paper-ready figures (top level) and the original per-experiment diagnostic plots
(`diagnostic/`). Regenerate with `python figures/make_figures.py`: it reads from
`results/*.csv` and `results/*.json`; figure 3 also recomputes SEED-VIG's block-split
condition fresh (a couple of minutes) since that experiment only persisted summary
statistics, not the per-subject array.

## Design grounding

The first version of these figures used bar/dumbbell charts of group means only. That
throws away exactly the information a reviewer in this field looks for first: per-subject
variance. Checked against real examples, Del Pup et al. 2025 (arXiv:2505.13021), a
near-identical study of EEG partitioning effects, and papers pulled from Frontiers in
Neuroscience/Human Neuroscience and Nature Scientific Reports, the standard is a strip
plot with every subject as its own point, paired conditions linked by a thin line per
subject, and the mean shown as a distinct marker with a 95% CI on top, not in place of, the
raw points. Every results figure here (1, 3, 4, 6) was rebuilt on that basis; only figure 5
(a per-channel ranking, where "subject" isn't the right unit) and figure 7 (a montage
schematic, not a result) stay as summary/schematic charts, which is what those papers do
for the same figure types too.

A second pass, after the same real-journal check, fixed three remaining gaps against that
standard:

- **No narrative sentences on the images.** Every figure previously carried an interpretive
  headline (`fig.suptitle`) and a one-line explanation (`fig.text`) baked directly into the
  PNG/PDF. Real journal figures don't do this: the image carries data, condition labels
  and method only; the interpretive claim is text in the manuscript, which is free to be
  revised, translated or shortened without touching the figure file. That text now lives in
  `captions.md`, one caption per figure, written in the lead-sentence-plus-statistics format
  those journals use.
- **Panel letters.** Every multi-panel figure (1, 4, 5, 6, 7) now has bold (a)/(b)/(c)/(d)
  labels top-left of each subplot, so a caption can address "Figure 4b" specifically rather
  than "the right panel."
- **Significance markers on the chart itself.** Paired comparisons that have a computed
  Wilcoxon p-value now carry a bracket and `***`/`**`/`*`/`n.s.` directly over the two
  conditions being compared, rather than leaving significance as a number a reader has to
  cross-reference against a table.

## Paper-ready (use these)

Each ships as both `.png` (300 dpi, for Word/slides/web) and `.pdf` (vector, for LaTeX).

| File | Shows | Use for |
|---|---|---|
| `fig1_the_gap.png` | Honest vs. leaky, every subject as a point + mean±CI, 4 dataset/task combinations | Headline figure: RQ1, section 1 |
| `fig2_framing_effect.png` | STEW: partition effect vs. framing effect, honest-only | The framing-effect finding: RQ1 discussion |
| `fig3_mechanism.png` | SEED-VIG: LOSO / block-split / random-pooled, every subject, paired lines | Mechanism result: identity vs. temporal adjacency |
| `fig4_earbud_channels.png` | SEED-VIG + CL-Drive channel/location, every subject, paired lines across montages | RQ2: earable relevance |
| `fig5_identity_probe.png` | 99.3% vs. 8.7% chance identity accuracy + per-channel ranking | Motivates the mechanism investigation: place before fig3 |
| `fig6_model_robustness.png` | GBT vs. EEGNet, every subject, LOSO and pooled side by side | Pre-empts "your gap is a weak-model artefact": pairs with fig1 |
| `fig7_montage_schematic.png` | Schematic head diagrams: SEED-VIG's 17-channel cap and CL-Drive's 4-channel Muse earbud, ear-adjacent vs. contrast channels marked | Grounds "ear-adjacent" in physical reality: place early, before fig4 |

Suggested reading order in the paper: **fig7 to fig1 to fig6 to fig5 to fig3 to fig2 to fig4**
(where the electrodes physically are, then the gap, then robustness, then why it happens,
then the unexpected framing result, then the earable question), but fig1 and fig4 stand
alone fine if space only allows a shorter set.

Same three colors mean the same thing in every figure: blue = honest/subject-independent,
amber = leaky/pooled, teal = block-split or ear-adjacent (context-dependent, always
labelled in the legend).

Captions for all seven figures (the actual text to place under each one in the
manuscript, statistics included) are in `captions.md`, not on the images themselves.

## `diagnostic/`: original per-experiment plots

The plots each experiment script wrote directly to `results/` while the work was running
(SEED-VIG partition gap, channel reduction, identity probe, EEGNet vs. GBT, STEW partition
gap, CL-Drive). Useful for methods-section detail or an appendix; not styled for the main
text.
