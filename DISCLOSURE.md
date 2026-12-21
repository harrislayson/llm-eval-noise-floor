# Disclosure

## What the model is used for in this project

**As the subject of measurement.** The thing being evaluated is an Anthropic
Claude model (default `claude-haiku-5-5`, called through the Anthropic API).
Every number in the results describes that model's behavior on this task. The
findings are not claims about language models in general — one model, one
task, 35 items. A different model or a different temperature could produce a
different noise floor, and showing that would be a natural extension.

**As a tool in building the project.** Claude was used to help write the
harness and analysis scripts, and to transcribe arguments from my PHIL 80
notes into the dataset.

## What is mine

- The research question and experimental design: measuring self-consistency
  first and using it as the detection threshold for prompt comparison.
- The six-label taxonomy, including the type-vs-instance cut that removed four
  earlier candidate labels.
- Every gold label in `arguments.xlsx`, assigned by hand.
- The three exclusions and the reasons for them — the finding that the
  taxonomy does not cover the space came from doing the labeling.
- The advance prediction about which items would be least stable.
- The interpretation of the results.

## Why this matters for reading the results

Because the same model family both generated code for the study and is the
object of the study, a reader should know that the gold labels — the only part
that could bias the accuracy numbers — were produced by me without model
assistance. The prompts in `run_eval.py` were written to be plain and
non-leading; they contain the label definitions and nothing else.

Gold labels come from a trained but non-expert annotator: one undergraduate
who completed the course these arguments are drawn from. Phase 1
(self-consistency) does not use the gold labels at all and is unaffected.
Phase 2 accuracy should be read as *agreement with that annotator*, not as
correctness.
