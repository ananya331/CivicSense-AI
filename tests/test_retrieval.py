from types import SimpleNamespace

import pytest

from backend.retrieval import features, rank


@pytest.mark.parametrize(
    "query", ["broken road", "सड़क खराब", "রাস্তা খারাপ", "sadak kharab hai"]
)
def test_language(query):
    rows = [SimpleNamespace(description=text) for text in ("lighting", query.upper())]
    assert rank(query, rows) == rows[::-1]
    assert rank("12345", rows) == rows
    assert not features("০১২৩ १२३४ 123")
    assert rank(query, []) == []
