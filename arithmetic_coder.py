"""
Step 4 & 5: Arithmetic coding from scratch (encode) and decoding.

Classic integer implementation (Witten/Neal/Cleary style):
- 32-bit low/high registers narrow toward each other as symbols arrive.
- Whenever low/high agree on their top bit, that bit is certain and gets
  emitted (renormalization), so precision never runs out mid-stream.
- The "E3" case (low/high straddling the midpoint without agreeing yet)
  is handled with pending-bit counting, which is the standard fix for
  the underflow problem in fixed-width arithmetic coding.

Per-symbol probabilities come from the n-gram model (ngram_model.py) via
the same context-backoff logic used in entropy.py, so the encoder and
decoder MUST walk contexts identically -- the decoder rebuilds context
from characters it has already decoded, which are always available
before they're needed.
"""
from entropy import get_dist

PRECISION = 32
TOP = (1 << PRECISION) - 1
FIRST_QTR = (TOP >> 2) + 1
HALF = 2 * FIRST_QTR
THIRD_QTR = 3 * FIRST_QTR
SCALE = 1 << 14  # per-symbol frequency scale; total stays well under TOP


def probs_to_freq(dist, alphabet):
    """Deterministic float-prob -> integer-frequency conversion.
    Both encoder and decoder call this identically, so results always
    match. Minimum frequency of 1 per symbol (guaranteed by add-1
    smoothing upstream, but enforced again here defensively)."""
    freqs = []
    running = 0
    cum = []
    for ch in alphabet:
        f = max(1, round(dist[ch] * SCALE))
        cum.append(running)
        freqs.append(f)
        running += f
    total = running
    return freqs, cum, total


class BitWriter:
    def __init__(self):
        self.bits = []
        self.pending = 0

    def emit(self, bit):
        self.bits.append(bit)
        for _ in range(self.pending):
            self.bits.append(1 - bit)
        self.pending = 0

    def to_bytes(self):
        bits = self.bits
        pad = (-len(bits)) % 8
        bits = bits + [0] * pad
        out = bytearray(len(bits) // 8)
        for i, b in enumerate(bits):
            if b:
                out[i // 8] |= 1 << (7 - i % 8)
        return bytes(out), len(self.bits)


class BitReader:
    def __init__(self, data):
        self.data = data
        self.pos = 0

    def next_bit(self):
        if self.pos >= len(self.data) * 8:
            return 0  # pad with zeros past the end, as encoder assumes
        byte = self.data[self.pos // 8]
        bit = (byte >> (7 - self.pos % 8)) & 1
        self.pos += 1
        return bit


def encode(text, models, order):
    writer = BitWriter()
    low, high = 0, TOP

    for i, ch in enumerate(text):
        context = text[max(0, i - order):i]
        dist = get_dist(models, order, context)
        alphabet = sorted(dist.keys())
        freqs, cum, total = probs_to_freq(dist, alphabet)
        idx = alphabet.index(ch)

        rng = high - low + 1
        high = low + (rng * (cum[idx] + freqs[idx])) // total - 1
        low = low + (rng * cum[idx]) // total

        while True:
            if high < HALF:
                writer.emit(0)
            elif low >= HALF:
                writer.emit(1)
                low -= HALF
                high -= HALF
            elif low >= FIRST_QTR and high < THIRD_QTR:
                writer.pending += 1
                low -= FIRST_QTR
                high -= FIRST_QTR
            else:
                break
            low *= 2
            high = high * 2 + 1

    writer.pending += 1
    writer.emit(0 if low < FIRST_QTR else 1)
    return writer.to_bytes()


def decode(data, num_bits, num_symbols, models, order):
    reader = BitReader(data)
    low, high = 0, TOP
    code = 0
    bits_read = 0
    for _ in range(PRECISION):
        code = (code << 1) | reader.next_bit()
        bits_read += 1

    out = []
    for _ in range(num_symbols):
        context = "".join(out[max(0, len(out) - order):])
        dist = get_dist(models, order, context)
        alphabet = sorted(dist.keys())
        freqs, cum, total = probs_to_freq(dist, alphabet)

        rng = high - low + 1
        value = ((code - low + 1) * total - 1) // rng

        # Find the symbol whose cumulative range contains `value`.
        idx = 0
        for j in range(len(alphabet)):
            if cum[j] <= value < cum[j] + freqs[j]:
                idx = j
                break
        out.append(alphabet[idx])

        high = low + (rng * (cum[idx] + freqs[idx])) // total - 1
        low = low + (rng * cum[idx]) // total

        while True:
            if high < HALF:
                pass
            elif low >= HALF:
                low -= HALF
                high -= HALF
                code -= HALF
            elif low >= FIRST_QTR and high < THIRD_QTR:
                low -= FIRST_QTR
                high -= FIRST_QTR
                code -= FIRST_QTR
            else:
                break
            low *= 2
            high = high * 2 + 1
            code = code * 2 + (reader.next_bit() if bits_read < num_bits else 0)
            bits_read += 1

    return "".join(out)
