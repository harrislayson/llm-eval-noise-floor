# Results

**Run:** Dec 20, 2026 · `claude-haiku-4-5` · temperature 1.0 · 35 items × 10 runs × 2 prompts = **700 calls** · 0 parse failures

---

## Phase 1 — The noise floor

Model vs. itself. Gold labels are not used in this measurement.

| | Prompt A | Prompt B |
|---|---|---|
| Mean self-consistency | **0.900** | **0.917** |
| Perfectly stable items | 25/35 (71%) | 22/35 (63%) |
| Detection threshold | ~10.0 pts | ~8.3 pts |

**The model agrees with itself about 90% of the time.** That means any A-vs-B accuracy difference smaller than roughly 9 points cannot be distinguished from run-to-run noise.

### Least stable items (prompt A)

| Item | Self-consistency | Gold | What the model actually said |
|---|---|---|---|
| 25 Parfit non-identity | 0.40 | CONCEIVABILITY | CONCEIVABILITY ×4, EXCLUSION ×3, LEIBNIZ_LAW ×3 |
| 6 Jackson's Mary | 0.50 | CONCEIVABILITY | COUNTEREXAMPLE ×5, CONCEIVABILITY ×4, LEIBNIZ_LAW ×1 |
| 9 reply to Churchland | 0.60 | COUNTEREXAMPLE | COMPOSITION ×6, LEIBNIZ_LAW ×4 |
| 14 Searle reply to Block | 0.60 | COMPOSITION | CONCEIVABILITY ×6, COUNTEREXAMPLE ×4 |
| 34 Kagan | 0.60 | COUNTEREXAMPLE | COUNTEREXAMPLE ×6, EXCLUSION ×2, LEIBNIZ_LAW ×2 |
| 37 Lobster | 0.60 | LEIBNIZ_LAW | LEIBNIZ_LAW ×6, EXCLUSION ×4 |
| 30 repugnant conclusion | 0.70 | CONCEIVABILITY | COUNTEREXAMPLE ×7, CONCEIVABILITY ×3 |

Item 6 is notable: **Jackson's Mary splits almost evenly between COUNTEREXAMPLE and CONCEIVABILITY** — which is exactly the structural ambiguity flagged in the labeling guide before the run.

---

## Phase 2 — Accuracy against gold labels

| | Prompt A | Prompt B |
|---|---|---|
| Overall | **49.1%** (172/350), 95% CI [43.9, 54.4] | **45.4%** (159/350), 95% CI [40.3, 50.7] |
| Random baseline | 16.7% | 16.7% |

### By label (prompt A)

| Label | Accuracy | Note |
|---|---|---|
| EXCLUSION | 100.0% (30/30) | only 3 items — not trustworthy |
| LEIBNIZ_LAW | 72.0% (36/50) | |
| CONCEIVABILITY | 56.7% (51/90) | |
| COUNTEREXAMPLE | 50.0% (35/70) | |
| PARSIMONY | 20.0% (10/50) | |
| COMPOSITION | 16.7% (10/60) | |

---

## Parity test

- A = 49.1%, B = 45.4%, **difference = 3.7 points**
- Noise floor implies a detection threshold of **~9.1 points**

**Verdict: AT PARITY.** The 3.7-point gap is well inside run-to-run noise. Reporting prompt A as "better" would not be supported by this data — and this is precisely the error the study was built to catch. Without the Phase 1 measurement, A looks like the winner.

**Power:** detecting a 3-point difference at 95% confidence would need ~2,128 observations per condition — about **61 runs × 35 items**, versus the 10 runs actually performed.

---

## The prediction failed, and that's the most interesting result

Before running, six items were flagged as contested and predicted to be least stable: 10 (Papineau), 12 (Searle), 27 (Benatar), 35 and 36 (modal personism), 19 (Parfit).

**All six returned self-consistency of 1.00.** Their instability ranks were 18, 20, 25, 28, 33 and 34 out of 35 — i.e. among the *most* stable items in the set.

The hypothesis was wrong. Human uncertainty about a label does not predict model instability.

### What was happening instead

The model was perfectly consistent on those items **and consistently disagreed with the gold label.** Twelve items show this pattern — stable at 9/10 or 10/10, but not matching:

| Item | Gold | Model (10/10 unless noted) |
|---|---|---|
| 3 Smart | PARSIMONY | EXCLUSION |
| 10 Papineau | PARSIMONY | EXCLUSION |
| 18 Soul argument | CONCEIVABILITY | LEIBNIZ_LAW |
| 19 Parfit | COMPOSITION | CONCEIVABILITY |
| 22 against Olson | COUNTEREXAMPLE | CONCEIVABILITY |
| 27 Benatar | LEIBNIZ_LAW | COUNTEREXAMPLE |
| 28 against Benatar | PARSIMONY | EXCLUSION |
| 29 against Benatar 2 | COMPOSITION | LEIBNIZ_LAW (9/10) |
| 33 Singer | PARSIMONY | EXCLUSION |
| 35 Kagan modal personism | COMPOSITION | CONCEIVABILITY |
| 36 objection to modal personism | COMPOSITION | CONCEIVABILITY |
| 38 AI death | CONCEIVABILITY | LEIBNIZ_LAW |

**This separates two things that look identical in an accuracy score:**

- **Instability** = the model cannot decide. The taxonomy is ambiguous for that item.
- **Stable disagreement** = the model has decided, and it disagrees. Either the annotator is wrong, or the label definition means something different to each party.

A single accuracy number collapses both into "wrong." They need completely different fixes: ambiguity calls for splitting or clarifying a category; stable disagreement calls for rewriting the definition or revisiting the gold label.

**Note the pattern in the stable disagreements.** Four of the five PARSIMONY items (3, 10, 28, 33) were read as EXCLUSION, and three of the six COMPOSITION items (19, 35, 36) as CONCEIVABILITY. These aren't random errors — they are **two systematic definitional collisions**, which explains why PARSIMONY (20%) and COMPOSITION (17%) have the worst accuracy in the whole set.

---

## What this data supports

- The model is ~90% self-consistent on this task at temperature 1.0.
- A and B are at parity; the apparent 3.7-point gap is noise.
- Two definitional collisions exist: PARSIMONY↔EXCLUSION and COMPOSITION↔CONCEIVABILITY.
- Stable disagreement and instability are empirically distinguishable, and only the second is a "model is uncertain" problem.

## What this data does NOT support

- Any claim about labels with fewer than four items — EXCLUSION's 100% rests on 3 items.
- Generalization beyond philosophy-of-mind arguments, one model, or one temperature.
- A verdict on which prompt is better: the difference is inside the noise floor.
- Any claim that the gold labels are correct where the model stably disagrees. On the PARSIMONY↔EXCLUSION items in particular, the model's reading is defensible and the annotator's may be the weaker one.

## Next steps this suggests

1. Rewrite the PARSIMONY and COMPOSITION definitions to exclude the collision, then re-run — the clearest single improvement available.
2. Raise runs to ~61 per item if the goal is detecting 3-point differences.
3. Add items to EXCLUSION, or merge it, before trusting any number attached to it.
