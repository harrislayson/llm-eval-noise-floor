# Measuring LLM self-consistency on an argument-form tagging task

## The question

When an LLM tags content, the same prompt can give different outputs on
different runs. So when you compare two prompts:

- A scores 71%, B scores 68%. Is B worse, or was that an unlucky draw?
- A and B both score 70%. Are they the same, or do they fail on completely
  different items in a way that averages out?

You can't answer either without knowing how much the model disagrees with
*itself*. This measures that first, then uses it to decide which differences
are real.

## Design

**Phase 1 — the noise floor.** Run one prompt on every item 10 times. For each
item, what share of runs returns the modal label? Average across items. Gold
labels are not used here at all: this is model-vs-itself.

If self-consistency is 0.85, then any A-vs-B difference under ~15 points is
indistinguishable from noise. That number makes every later comparison
interpretable, which is why it's measured first rather than last.

**Phase 2 — the comparison.** Two prompt variants, accuracy against gold
labels, with the parity verdict scoped by what Phase 1 says is detectable.
Plus a power calculation: how many runs would be needed to detect a 3-point
difference at 95% confidence.

## The dataset

38 arguments transcribed verbatim from my own PHIL 80 (Mind, Matter and
Meaning) notes — Chalmers, Jackson, Churchland, Papineau, Searle, Block,
Descartes, Swinburne, Parfit, Locke, Olson, Nagel, Benatar, Greaves, Singer,
Kagan, plus eight of my own replies written during the course.

I labeled them myself, from having taken the course. These are one
non-expert annotator's judgments, not ground truth, so "accuracy" below means
agreement with my labels, not correctness.

## The taxonomy, and one cut worth explaining

Six labels, all **forms** rather than instances:

| Label | Definition |
|---|---|
| CONCEIVABILITY | From what can be coherently imagined, to what is possible, to a conclusion about what things are |
| LEIBNIZ_LAW | Two things are distinct because one has a property the other lacks |
| PARSIMONY | Where two theories fit the facts equally, prefer the simpler |
| COMPOSITION | A property of a part doesn't transfer to the whole, or vice versa |
| COUNTEREXAMPLE | A single case where a general claim fails |
| EXCLUSION | Rules out all alternatives but one, by showing the others violate a constraint |

Four earlier candidates were cut by one test: **a label is a *type* if two
philosophers arguing about different things could both use it; it's an
*instance* if it names one specific argument in the literature.**
KNOWLEDGE_ARGUMENT is just Jackson's. CAUSAL_EXCLUSION is just Papineau's.
SYNTAX_SEMANTICS is just Searle's. PERSISTENCE is a topic, not a form.

That cut is methodological, not cosmetic. **Instance labels are giveaways** —
any item mentioning Mary gets tagged KNOWLEDGE_ARGUMENT near-perfectly because
the model matches a name rather than analyzing structure. Keeping them would
have inflated measured consistency and made the study look better than it is.

## Known limitations

Stated up front rather than buried:

- **3 of 38 items are excluded** because no label fits. Locke's memory
  criterion is a definitional claim; the deprivation account is a stipulated
  framework, not an argument; items 25 and 26 are near-duplicates. The
  taxonomy does not cover the space, and that is a finding about the label
  set rather than about the model.
- **EXCLUSION has only 3 items** — too few to support a per-category
  consistency estimate.
- Gold labels come from a trained but non-expert annotator (one undergraduate
  who took the course). Phase 1 is unaffected by this; Phase 2 accuracy should
  be read as agreement with that annotator, not as correctness.
- Items with contested labels, flagged in advance as the predicted instability:
  10 (Papineau as PARSIMONY), 12 (Searle as LEIBNIZ_LAW), 27 (Benatar as
  LEIBNIZ_LAW), 35/36 (modal personism as COMPOSITION), and 19 (Parfit).

## Disclosure

The model being measured is Anthropic's Claude, called through the Anthropic
API. Claude was also used to help write the harness and transcribe arguments
from my course notes. The research design, the taxonomy, every gold label, the
exclusions, and the interpretation are mine. See `DISCLOSURE.md`.

## Running it

    pip3 install --user anthropic openpyxl
    export ANTHROPIC_API_KEY=sk-...

    python3 run_eval.py --runs 10 --prompt A
    python3 run_eval.py --runs 10 --prompt B
    python3 analyze.py

Every response is cached to `cache/` by (model, prompt, item, run), so a crash
costs nothing and re-running is free. Output is appended to `results.jsonl`.

Temperature defaults to 1.0 deliberately — at temperature 0 there is no
run-to-run variance to study.

Parsing is strict: anything that isn't exactly one of the six labels is logged
as unparsed rather than guessed at. The refusal/malformed rate is reported as
its own number.

## Files

- `arguments.xlsx` — the dataset, with a dropdown for labeling
- `arguments.csv` — same data, plain text
- `run_eval.py` — Phase 1 + 2 data collection
- `analyze.py` — all statistics and the parity verdict
- `LABELS.txt` — label definitions and labeling rules
- `DISCLOSURE.md` — what the model was used for, and what is mine
