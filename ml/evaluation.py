"""Binary classification metrics. Rows are actual, columns are predicted."""

import math


def evaluate(truth, probabilities, threshold=0.5):
    pairs = list(zip(truth, probabilities, strict=True))
    if not 0 < threshold < 1 or {y for y, _ in pairs} != {0, 1}:
        raise ValueError("Need both classes and an interior threshold")
    matrix = [[0, 0], [0, 0]]
    loss = 0.0
    for y, p in pairs:
        if not 0 <= p <= 1:
            raise ValueError("Invalid probability")
        matrix[int(y)][int(p >= threshold)] += 1
        loss += (p - y) ** 2
    (tn, fp), (fn, tp) = matrix
    # Group ties so average precision is independent of input order.
    groups = {}
    for y, p in pairs:
        group = groups.setdefault(p, [0, 0])
        group[int(y)] += 1
    positives = total = 0
    ap = 0.0
    for p in sorted(groups, reverse=True):
        neg, pos = groups[p]
        positives += pos
        total += neg + pos
        ap += pos * positives / total
    return dict(
        confusion=matrix,
        accuracy=(tp + tn) / len(pairs),
        specificity=tn / (tn + fp),
        precision=tp / (tp + fp) if tp + fp else None,
        recall=tp / (tp + fn),
        f1=2 * tp / (2 * tp + fp + fn),
        average_precision=ap / (tp + fn),
        brier=loss / len(pairs),
        threshold=threshold,
    )


def drift(reference, current):
    """Jensen-Shannon distance for counts using identical, fixed bins."""
    bins = list(zip(reference, current, strict=True))
    if not bins or any(type(x) is not int or x < 0 for pair in bins for x in pair):
        raise ValueError("Expected nonnegative counts")
    a, b = map(sum, zip(*bins))
    if not a or not b:
        raise ValueError("Empty observation window")
    divergence = 0.0
    for x, y in bins:
        p, q = x / a, y / b
        for r in (p, q):
            if r:
                divergence += r * math.log2(2 * r / (p + q)) / 2
    return math.sqrt(max(0, divergence))
