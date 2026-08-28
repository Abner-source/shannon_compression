<<<<<<< HEAD
# Compression is Intelligence — a from-scratch demo

Inspired by 3Blue1Brown's *Compression is Intelligence* (and Claude Shannon's
1951 paper *Prediction and Entropy of Printed English*, where he estimated
English at ~1 bit/character using his wife Betty as a human language model).

This rebuilds Shannon's other method — n-gram models — end to end:
1. A character-level n-gram model estimates the probability of the next
   character given the last *k* characters.
2. A from-scratch arithmetic coder uses those probabilities to compress
   text losslessly, spending close to `-log2(p)` bits on each character.
3. As the model order goes up (more context = better predictions), the
   file gets smaller — a direct, hands-on demonstration that **prediction
   and compression are the same thing.**

No external APIs, no zip libraries — the n-gram counter and the
arithmetic coder are both plain Python standard library.

## Results

Corpus: *Pride and Prejudice* (Project Gutenberg, public domain), cleaned
to 677,792 characters over a 35-symbol alphabet.

| order | theory bits/char | actual bits/char | compressed size | ratio vs. raw |
|------:|------------------:|------------------:|-----------------:|---------------:|
| 0 | 4.230 | 4.230 | 358,367 B | 1.89x |
| 1 | 3.374 | 3.374 | 285,876 B | 2.37x |
| 2 | 2.647 | 2.647 | 224,235 B | 3.02x |
| 3 | 2.139 | 2.139 | 181,189 B | 3.74x |
| 4 | 2.079 | 2.079 | 176,113 B | 3.85x |

Raw text: 677,792 bytes (8 bits/char). Actual coder output matches the
theoretical entropy to 3 decimal places at every order — that agreement
*is* the proof the coder is working correctly, independent of the
round-trip check.

![entropy vs order](entropy_vs_order.png)

**Why it plateaus at ~2.1 bits/char instead of Shannon's ~1:** this uses
raw count-based n-grams evaluated on the same text they were counted from
(no held-out split), and order-4 already has 20,753 distinct contexts
competing for 677K characters of evidence — many contexts are seen only
a handful of times, so add-1 smoothing pulls sparse predictions back
toward uniform. Shannon's ~1 bit/char came from a human brain's far
richer model of English, not a shallow counting table. Going further
(order 5+, or a real held-out test set) would need either much more text
or a smarter model — which is exactly the segue into why neural language
models exist.

## Files

- `clean_corpus.py` — strip Gutenberg boilerplate, normalize alphabet
- `ngram_model.py` — build orders 0–4 n-gram probability tables
- `entropy.py` — compute theoretical bits/char per order, plot the chart
- `arithmetic_coder.py` — the encoder/decoder, from scratch
- `benchmark.py` — final results table
- `data/` — corpus and pickled intermediate artifacts

## Reproduce

```bash
python3 clean_corpus.py
python3 ngram_model.py
python3 entropy.py
python3 benchmark.py   # encodes/decodes at every order internally
```
=======
# shannon_compression
>>>>>>> 8b3f362a91c0551ad95d352749c65b698ea041af
