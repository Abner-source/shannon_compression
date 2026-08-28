"""
Step 1: Get a clean text corpus.
Strips Project Gutenberg boilerplate, lowercases, and restricts to a small
alphabet (a-z, space, and basic punctuation) so n-gram contexts stay dense.
"""
import re

RAW_PATH = "data/1342-0.txt"
OUT_PATH = "data/corpus.txt"

with open(RAW_PATH, "r", encoding="utf-8-sig") as f:
    text = f.read()

start_marker = "*** START OF THIS PROJECT GUTENBERG EBOOK PRIDE AND PREJUDICE ***"
end_marker = "*** END OF THIS PROJECT GUTENBERG EBOOK PRIDE AND PREJUDICE ***"
start = text.index(start_marker) + len(start_marker)
end = text.index(end_marker)
body = text[start:end]

# Normalize whitespace, lowercase, keep a small alphabet.
body = body.lower()
body = body.replace("\r\n", " ").replace("\n", " ")
# Keep letters, space, and a small set of punctuation; collapse everything
# else to nothing so the alphabet stays small and dense.
body = re.sub(r"[^a-z .,;:'\"!?\-]", "", body)
body = re.sub(r" {2,}", " ", body).strip()

with open(OUT_PATH, "w", encoding="utf-8") as f:
    f.write(body)

alphabet = sorted(set(body))
print(f"Corpus length: {len(body):,} characters")
print(f"Alphabet size: {len(alphabet)}")
print(f"Alphabet: {''.join(alphabet)!r}")
print(f"First 200 chars: {body[:200]!r}")
