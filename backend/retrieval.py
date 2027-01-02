"""Request-local lexical ranking. No persistence, translation or external service."""

from collections import Counter
from math import log, sqrt
from unicodedata import category, normalize


def features(text):
    # Keep combining marks in Bengali and Devanagari. Ignore digits (phones, PINs).
    clean = "".join(
        ch if category(ch)[0] in "LM" else " "
        for ch in normalize("NFC", text.casefold())
    )
    terms = Counter()
    for word in clean.split():
        padded = f" {word} "
        terms.update(padded[i : i + 3] for i in range(len(word)))
    return terms


def rank(query, candidates):
    """Stable cosine ordering using smoothed inverse document frequencies."""
    docs = [features(row.description) for row in candidates]
    frequency = Counter(term for doc in docs for term in doc)

    def vector(counts):
        weights = {
            term: (1 + log(n)) * (1 + log((1 + len(docs)) / (1 + frequency[term])))
            for term, n in counts.items()
        }
        norm = sqrt(sum(v * v for v in weights.values())) or 1
        return {k: v / norm for k, v in weights.items()}

    target = vector(features(query))

    def score(i):
        return sum(target.get(k, 0) * v for k, v in vector(docs[i]).items())

    return [candidates[i] for i in sorted(range(len(docs)), key=score, reverse=True)]
