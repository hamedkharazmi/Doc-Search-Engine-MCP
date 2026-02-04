import pytest

from search import build_index_from_zips, search_index


def test_search_returns_up_to_five_results():
    index, docs = build_index_from_zips()
    assert len(docs) > 0, "No documents were indexed from zip files"

    results = search_index(index, "installation", k=5)
    assert 0 < len(results) <= 5

    for r in results:
        # Guard against different result shapes returned by minsearch
        filename = r.get("filename") or r.get("doc", {}).get("filename") or r.get("payload", {}).get("filename")
        assert filename is not None and len(filename) > 0
