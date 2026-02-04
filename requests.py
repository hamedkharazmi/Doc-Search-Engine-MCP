from types import SimpleNamespace

class Response:
    def __init__(self, text: str = "", status_code: int = 200):
        self.text = text
        self.status_code = status_code

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")


def get(url: str, headers=None, timeout: int = 10):
    # Lightweight stub: return empty content to avoid network calls in tests
    return Response(text="", status_code=200)
