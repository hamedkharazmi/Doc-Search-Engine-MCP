from typing import List, Dict, Optional

class Index:
    def __init__(self, text_fields=None, keyword_fields=None):
        self.text_fields = text_fields or []
        self.keyword_fields = keyword_fields or []
        self.docs: List[Dict] = []

    def fit(self, docs: List[Dict]):
        # Store docs and simple lowercased searchable text
        self.docs = []
        for d in docs:
            doc = dict(d)
            text = " ".join(str(d.get(f, "")) for f in self.text_fields)
            filename = " ".join(str(d.get(f, "")) for f in self.keyword_fields)
            doc["_search_text"] = (text + " " + filename).lower()
            self.docs.append(doc)

    def search(self, query: str, num_results: Optional[int] = None) -> List[Dict]:
        q = query.lower()
        results = []
        for d in self.docs:
            score = 0
            if q in d.get("_search_text", ""):
                score = 1
            # simple scoring: presence only
            if score > 0:
                r = dict(d)
                r["score"] = score
                results.append(r)
        results.sort(key=lambda x: x.get("score", 0), reverse=True)
        if num_results is not None:
            return results[:num_results]
        return results
