"""
Phase 1: measure LLM self-consistency on an argument-form tagging task.

Runs each prompt variant N times per item and caches every response.
Nothing here uses the gold labels -- self-consistency is model-vs-itself.

Usage:
    export ANTHROPIC_API_KEY=sk-...
    python3 run_eval.py --runs 10 --prompt A
    python3 run_eval.py --runs 10 --prompt B
"""
import argparse, csv, json, os, sys, time, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE_DIR = os.path.join(HERE, "cache")
RESULTS = os.path.join(HERE, "results.jsonl")

LABELS = ["CONCEIVABILITY", "LEIBNIZ_LAW", "PARSIMONY",
          "COMPOSITION", "COUNTEREXAMPLE", "EXCLUSION"]

DEFS = """CONCEIVABILITY: argues from what can be coherently imagined, to what is possible, to a conclusion about what things actually are.
LEIBNIZ_LAW: argues two things are distinct because one has a property the other lacks.
PARSIMONY: argues that where two theories fit the facts equally well, the simpler should be preferred.
COMPOSITION: argues that a property of a part doesn't transfer to the whole, or vice versa.
COUNTEREXAMPLE: offers a single case where a general claim fails.
EXCLUSION: rules out all alternatives but one, by showing the others violate an accepted constraint."""

# Two prompt variants. The only difference is the framing of the task.
PROMPTS = {
    "A": """Classify the argument below by its logical FORM.

{defs}

Argument:
{text}

Respond with exactly one label from the list and nothing else.""",

    "B": """You are analyzing the structure of philosophical arguments.

Here are six argument forms:

{defs}

Read this argument and decide which form it uses. Consider what move the
argument makes, not what topic it is about.

Argument:
{text}

Answer with exactly one label and nothing else.""",
}


def load_items():
    """Read labeled items from xlsx if present, else csv. Skips unlabeled rows."""
    xlsx = os.path.join(HERE, "arguments.xlsx")
    rows = []
    if os.path.exists(xlsx):
        try:
            from openpyxl import load_workbook
            ws = load_workbook(xlsx)["arguments"]
            for r in ws.iter_rows(min_row=2, values_only=True):
                if r[0] is None:
                    continue
                rows.append({"item_id": int(r[0]), "source": r[1] or "",
                             "text": r[2] or "", "gold_label": (r[3] or "").strip(),
                             "notes": r[4] or ""})
        except Exception as e:
            print("xlsx read failed (%s), falling back to csv" % e, file=sys.stderr)
    if not rows:
        with open(os.path.join(HERE, "arguments.csv")) as f:
            for r in csv.DictReader(f):
                rows.append({"item_id": int(r["item_id"]), "source": r["source"],
                             "text": r["text"], "gold_label": (r.get("gold_label") or "").strip(),
                             "notes": r.get("notes", "")})
    labeled = [r for r in rows if r["gold_label"]]
    skipped = [r["item_id"] for r in rows if not r["gold_label"]]
    if skipped:
        print("Excluded %d unlabeled items: %s" % (len(skipped), skipped))
    return labeled


def cache_key(model, prompt_name, item_id, run):
    h = hashlib.sha1(("%s|%s|%s|%s" % (model, prompt_name, item_id, run)).encode()).hexdigest()
    return os.path.join(CACHE_DIR, h + ".json")


def parse_label(raw):
    """Strict parse. Returns a label or None. Refusals/garbage are logged, not guessed."""
    if not raw:
        return None
    up = raw.strip().upper()
    for lab in LABELS:                     # exact match first
        if up == lab:
            return lab
    hits = [lab for lab in LABELS if lab in up]
    return hits[0] if len(hits) == 1 else None   # ambiguous -> None


def call_model(client, model, prompt, temperature):
    """Calls the REST API directly.

    The anthropic Python SDK v2 no longer accepts a `temperature` kwarg on
    messages.create(), and temperature is essential here -- at temperature 0
    there is no run-to-run variance to measure. So we post to the endpoint.
    """
    import urllib.request
    body = {"model": model, "max_tokens": 20, "temperature": temperature,
            "messages": [{"role": "user", "content": prompt}]}
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=json.dumps(body).encode(),
        headers={"x-api-key": os.environ["ANTHROPIC_API_KEY"],
                 "anthropic-version": "2023-06-01",
                 "content-type": "application/json"})
    r = json.load(urllib.request.urlopen(req, timeout=60))
    return r["content"][0]["text"] if r.get("content") else ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=10)
    ap.add_argument("--prompt", default="A", choices=list(PROMPTS))
    ap.add_argument("--model", default="claude-haiku-4-5")
    ap.add_argument("--temperature", type=float, default=1.0,
                    help="not 0 -- the point is to study run-to-run variance")
    args = ap.parse_args()

    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("Set ANTHROPIC_API_KEY first")

    os.makedirs(CACHE_DIR, exist_ok=True)
    client = None  # REST calls use the env var directly
    items = load_items()
    print("Running %d items x %d runs on prompt %s (%s, temp=%s)"
          % (len(items), args.runs, args.prompt, args.model, args.temperature))

    out = open(RESULTS, "a")
    n_cached = n_called = n_unparsed = 0

    for item in items:
        for run in range(args.runs):
            ck = cache_key(args.model, args.prompt, item["item_id"], run)
            if os.path.exists(ck):
                rec = json.load(open(ck))
                n_cached += 1
            else:
                prompt = PROMPTS[args.prompt].format(defs=DEFS, text=item["text"])
                for attempt in range(4):          # retry on transient errors
                    try:
                        raw = call_model(client, args.model, prompt, args.temperature)
                        break
                    except Exception as e:
                        if attempt == 3:
                            raise
                        time.sleep(2 ** attempt)
                rec = {"model": args.model, "prompt": args.prompt,
                       "item_id": item["item_id"], "run": run,
                       "raw": raw, "label": parse_label(raw),
                       "temperature": args.temperature}
                json.dump(rec, open(ck, "w"))
                n_called += 1
            if rec["label"] is None:
                n_unparsed += 1
            out.write(json.dumps(rec) + "\n")
        print(".", end="", flush=True)

    out.close()
    print("\ncached=%d called=%d unparsed=%d" % (n_cached, n_called, n_unparsed))
    print("Wrote %s -- now run: python3 analyze.py" % RESULTS)


if __name__ == "__main__":
    main()
