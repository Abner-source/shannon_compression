"""
Step 3: Compute empirical entropy per order.
For each order, walk the corpus and accumulate -log2(p(actual next char))
using that order's model. This is the average bits/char a perfect
arithmetic coder driven by this model would achieve.
"""
import math
import pickle
import matplotlib.pyplot as plt

CORPUS_PATH = "data/corpus.txt"
MODELS_PATH = "data/models.pkl"


def get_dist(models, order, context):
    """Backoff: if this exact context was never seen at this order,
    fall back to the shorter context, down to order 0."""
    while order > 0:
        ctx = context[-order:] if order else ""
        if ctx in models[order]:
            return models[order][ctx]
        order -= 1
    return models[0][""]


def bits_per_char(text, models, order):
    total_bits = 0.0
    n = len(text) - order if order > 0 else len(text)
    for i in range(order, len(text)):
        context = text[i - order:i] if order > 0 else ""
        dist = get_dist(models, order, context)
        p = dist[text[i]]
        total_bits += -math.log2(p)
    return total_bits / n


if __name__ == "__main__":
    with open(CORPUS_PATH, "r", encoding="utf-8") as f:
        text = f.read()
    with open(MODELS_PATH, "rb") as f:
        saved = pickle.load(f)
    models = saved["models"]

    orders = list(range(5))
    results = []
    for order in orders:
        bpc = bits_per_char(text, models, order)
        results.append(bpc)
        print(f"order {order}: {bpc:.3f} bits/char")

    plt.figure(figsize=(7, 4.5))
    plt.plot(orders, results, marker="o", linewidth=2)
    plt.axhline(1.0, color="gray", linestyle="--", label="Shannon's ~1 bit/char estimate")
    plt.xlabel("n-gram order (characters of context)")
    plt.ylabel("bits / character")
    plt.title("Empirical entropy of Pride and Prejudice vs. model order")
    plt.xticks(orders)
    plt.legend()
    plt.tight_layout()
    plt.savefig("entropy_vs_order.png", dpi=150)
    print("Saved entropy_vs_order.png")

    with open("data/entropy_results.pkl", "wb") as f:
        pickle.dump({"orders": orders, "bits_per_char": results}, f)
