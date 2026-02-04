"""Build a minsearch index from zip archives and provide a simple search function.

Usage:
    python search.py

This will index all .zip files in the current directory (recursively) and index
only .md and .mdx files. The document schema is:
    {"filename": <relative-path-without-first-component>, "content": <text>}

Search function:
    search_index(index, query, k=5) -> list of results

"""
from __future__ import annotations
import io
import os
import glob
import zipfile
from typing import List, Tuple

from minsearch import Index


def _normalize_filename(name: str) -> str:
    # Remove the first path component, e.g. 'fastmcp-main/docs/x.md' -> 'docs/x.md'
    name = name.replace("\\", "/")
    if "/" in name:
        return name.split("/", 1)[1]
    return name


def build_index_from_zips(base_dir: str = ".") -> Tuple[Index, List[dict]]:
    """Find zip files under base_dir, read .md/.mdx files and build an Index.

    Returns:
        (index, docs)
    """
    zip_paths = glob.glob(os.path.join(base_dir, "**", "*.zip"), recursive=True)
    docs: List[dict] = []

    for zp in zip_paths:
        with zipfile.ZipFile(zp, "r") as zf:
            for name in zf.namelist():
                lname = name.lower()
                if not (lname.endswith(".md") or lname.endswith(".mdx")):
                    continue
                # skip directory entries
                if name.endswith("/"):
                    continue
                try:
                    raw = zf.read(name)
                    text = raw.decode("utf-8")
                except Exception:
                    # fallback with ignore
                    text = raw.decode("utf-8", errors="ignore")
                filename = _normalize_filename(name)
                # Basic filter: skip entries like __macosx
                if filename.startswith("__macosx"):
                    continue
                docs.append({"filename": filename, "content": text})

    # Create and fit the index
    index = Index(text_fields=["content"], keyword_fields=["filename"])
    if docs:
        index.fit(docs)
    return index, docs


def search_index(index: Index, query: str, k: int = 5) -> List[dict]:
    """Search the index and return up to k results (best-first).

    Each result is an item from minsearch's output. We attempt to ask
    the Index for num_results=k; if not supported, slice the returned list.
    """
    try:
        results = index.search(query, num_results=k)
    except TypeError:
        results = index.search(query)
        results = results[:k]
    return results


def _print_results(results: List[dict]):
    for i, r in enumerate(results, 1):
        filename = r.get("filename") or r.get("doc", {}).get("filename") or r.get("payload", {}).get("filename")
        score = r.get("score") or r.get("distance") or r.get("sim") or ""
        print(f"{i}. {filename}  (score: {score})")
        content = r.get("content") or r.get("doc", {}).get("content") or r.get("payload", {}).get("content")
        if content:
            print(content[:200].replace("\n", " ") + "\n---\n")


if __name__ == "__main__":
    print("Building index from zip files...")
    index, docs = build_index_from_zips()
    print(f"Indexed {len(docs)} documents.")

    if not docs:
        print("No documents found in zip files. Make sure .zip files exist in the directory.")
    else:
        queries = ["demo"]
        for q in queries:
            print(f"\nTop results for query: '{q}'")
            results = search_index(index, q, k=5)
            _print_results(results)
