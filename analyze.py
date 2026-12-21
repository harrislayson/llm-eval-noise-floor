"""
Analysis for the argument-form tagging evaluation.

Phase 1 (no gold labels needed): model self-consistency = the noise floor.
Phase 2 (uses gold labels): accuracy, and whether A vs B is distinguishable.

Usage:
    python3 analyze.py
"""
import collections, json, math, os, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "results.jsonl")
LABELS = ["CONCEIVABILITY", "LEIBNIZ_LAW", "PARSIMONY",
          "COMPOSITION", "COUNTEREXAMPLE", "EXCLUSION"]


def load_gold():
    gold = {}
    xlsx = os.path.join(HERE, "arguments.xlsx")
    if os.path.exists(xlsx):
        try:
            from openpyxl import load_workbook
            ws = load_workbook(xlsx)["arguments"]
            for r in ws.iter_rows(min_row=2, values_only=True):
                if r[0] is not None and r[3]:
                    gold[int(r[0])] = r[3].strip()
            return gold
        except Exception:
            pass
    import csv
    with open(os.path.join(HERE, "arguments.csv")) as f:
        for r in csv.DictReader(f):
            if r.get("gold_label", "").strip():
                gold[int(r["item_id"])] = r["gold_label"].strip()
    return gold


def load_runs():
    """dict[(prompt, item_id)] -> list of labels (None for unparsed), deduped by run."""
    seen, data = set(), collections.defaultdict(dict)
    if not os.path.exists(RESULTS):
        sys.exit("No results.jsonl -- run run_eval.py first")
    with open(RESULTS) as f:
        for line in f:
            r = json.loads(line)
            k = (r["prompt"], r["item_id"], r["run"])
            if k in seen:
                continue
            seen.add(k)
            data[(r["prompt"], r["item_id"])][r["run"]] = r["label"]
    return {k: [v[i] for i in sorted(v)] for k, v in data.items()}


def modal_share(labels):
    """Share of runs returning the most common answer. This is the per-item noise floor."""
    vals = [l for l in labels if l is not None]
    if not vals:
        return 0.0
    return collections.Counter(vals).most_common(1)[0][1] / len(vals)


def wilson(k, n, z=1.96):
    """95% CI for a proportion. Small-n honest."""
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0, c - m), min(1, c + m))


def main():
    gold = load_gold()
    runs = load_runs()
    prompts = sorted({p for p, _ in runs})

    print("=" * 66)
    print("PHASE 1 -- NOISE FLOOR (model vs itself, gold labels not used)")
    print("=" * 66)

    floors = {}
    for p in prompts:
        items = {i: labs for (pp, i), labs in runs.items() if pp == p}
        shares = {i: modal_share(l) for i, l in items.items()}
        floor = statistics.mean(shares.values())
        floors[p] = floor
        nruns = statistics.mean(len(l) for l in items.values())
        unparsed = sum(1 for l in items.values() for x in l if x is None)
        total = sum(len(l) for l in items.values())

        print("\nPrompt %s: %d items x %.0f runs" % (p, len(items), nruns))
        print("  Mean self-consistency : %.3f" % floor)
        print("  Perfectly stable items: %d/%d" % (sum(1 for s in shares.values() if s == 1.0), len(shares)))
        print("  Unparsed responses    : %d/%d (%.1f%%)" % (unparsed, total, 100 * unparsed / total))
        print("  => differences smaller than ~%.1f points are NOT measurable" % (100 * (1 - floor)))

        worst = sorted(shares.items(), key=lambda kv: kv[1])[:8]
        print("\n  Least stable items (where the taxonomy is weak):")
        for i, s in worst:
            if s < 1.0:
                dist = collections.Counter(x for x in items[i] if x)
                spread = ", ".join("%s x%d" % (k, v) for k, v in dist.most_common())
                print("    item %-3d %.2f  [%s]" % (i, s, spread))

    print("\n" + "=" * 66)
    print("PHASE 2 -- ACCURACY vs GOLD LABELS")
    print("=" * 66)

    acc = {}
    for p in prompts:
        items = {i: labs for (pp, i), labs in runs.items() if pp == p}
        correct = n = 0
        per_label = collections.defaultdict(lambda: [0, 0])
        for i, labs in items.items():
            if i not in gold:
                continue
            for l in labs:
                n += 1
                per_label[gold[i]][1] += 1
                if l == gold[i]:
                    correct += 1
                    per_label[gold[i]][0] += 1
        lo, hi = wilson(correct, n)
        acc[p] = (correct, n)
        print("\nPrompt %s: %.1f%% (%d/%d)  95%% CI [%.1f, %.1f]"
              % (p, 100 * correct / n, correct, n, 100 * lo, 100 * hi))
        print("  Random baseline: %.1f%%" % (100 / len(LABELS)))
        print("  By gold label:")
        for lab, (c, t) in sorted(per_label.items(), key=lambda kv: -kv[1][1]):
            flag = "  <-- too few items to trust" if t // max(1, int(statistics.mean(len(l) for l in items.values()))) < 3 else ""
            print("    %-16s %5.1f%% (%d/%d)%s" % (lab, 100 * c / t, c, t, flag))

    if len(prompts) == 2:
        a, b = prompts
        print("\n" + "=" * 66)
        print("PARITY TEST: %s vs %s" % (a, b))
        print("=" * 66)
        pa = acc[a][0] / acc[a][1]
        pb = acc[b][0] / acc[b][1]
        diff = abs(pa - pb) * 100
        noise = 100 * (1 - statistics.mean(floors.values()))
        print("  %s = %.1f%%,  %s = %.1f%%,  difference = %.1f points" % (a, 100 * pa, b, 100 * pb, diff))
        print("  Measured noise floor implies a detection threshold of ~%.1f points" % noise)
        if diff < noise:
            print("  => AT PARITY. The difference is smaller than run-to-run noise.")
            print("     Reporting one as better would not be supported by this data.")
        else:
            print("  => DISTINGUISHABLE. The difference exceeds the noise floor.")

        # power: runs needed to detect a 3-point difference
        print("\n  POWER: to detect a 3-point difference at 95% confidence,")
        p_bar = (pa + pb) / 2
        need = (1.96 ** 2) * 2 * p_bar * (1 - p_bar) / (0.03 ** 2)
        n_items = len({i for (pp, i) in runs if pp == a})
        print("     need ~%.0f observations per condition (~%.0f runs x %d items)"
              % (need, need / n_items, n_items))

    print("\nWhat this data does NOT support:")
    print("  - claims about labels with few items (see flags above)")
    print("  - generalization beyond philosophy-of-mind arguments")
    print("  - any A/B difference smaller than the noise floor")


if __name__ == "__main__":
    main()
