from typing import Callable

class FastMCP:
    def __init__(self, name: str = "FastMCP"):
        self.name = name
        self._tools = {}

    def tool(self, func: Callable = None):
        # Used as decorator: @mcp.tool
        def decorator(f):
            self._tools[f.__name__] = f
            return f
        if func is None:
            return decorator
        return decorator(func)

    def run(self, *args, **kwargs):
        # No-op for tests
        return None

# Provide a lightweight Context placeholder for annotations
class Context:
    pass
