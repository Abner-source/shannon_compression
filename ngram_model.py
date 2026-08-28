"""
Step 2: Build a character-level n-gram model.
For each order k, model[context] -> {char: probability}, where context is
the previous k characters. Add-1 (Laplace) smoothing so no context/char
combination ever gets probability zero -- both encoder and decoder need
that guarantee, or the arithmetic coder breaks on unseen contexts.
"""
from collections import Counter, defaultdict
import pickle

CORPUS_PATH = "data/corpus.txt"
MAX_ORDER = 4


def build_alphabet(text):
    return sorted(set(text))


def build_ngram_counts(text, order):
    """Raw counts: context (len==order) -> Counter over next char."""
    counts = defaultdict(Counter)
    for i in range(len(text) - order):
        context = text[i:i + order]
        nxt = text[i + order]
        counts[context][nxt] += 1
    return counts


def counts_to_probs(counts, alphabet, alpha=1.0):
    """Add-1 smoothing over the full alphabet for every seen context."""
    probs = {}
    v = len(alphabet)
    for context, counter in counts.items():
        total = sum(counter.values()) + alpha * v
        probs[context] = {
            ch: (counter.get(ch, 0) + alpha) / total for ch in alphabet
        }
    return probs


def build_all_orders(text, alphabet, max_order=MAX_ORDER):
    models = {}
    for order in range(max_order + 1):
        counts = build_ngram_counts(text, order)
        models[order] = counts_to_probs(counts, alphabet)
        print(f"order {order}: {len(models[order]):,} distinct contexts")
    return models


if __name__ == "__main__":
    with open(CORPUS_PATH, "r", encoding="utf-8") as f:
        text = f.read()

    alphabet = build_alphabet(text)
    models = build_all_orders(text, alphabet)

    with open("data/models.pkl", "wb") as f:
        pickle.dump({"alphabet": alphabet, "models": models}, f)

    print("Saved data/models.pkl")
