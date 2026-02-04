import asyncio


def test_search_tool_returns_results():
    # Import inside test to ensure module-level initialization is fresh
    import main

    # Build the index synchronously for the test
    asyncio.run(main._ensure_index())

    results = asyncio.run(main._search_docs_impl("installation", k=5, ctx=None))
    assert 0 < len(results) <= 5

    for r in results:
        assert "filename" in r and r["filename"]
        assert "content" in r
