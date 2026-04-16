# Agents Guide

This file defines conventions and requirements for all agents and contributors working on this project.

---

## Language & Runtime

- **Python 3.14+** is required.
- Use **`uv`** for all package management, virtual environment creation, and script execution. Do not use `pip`, `pipenv`, or `poetry` directly.

```bash
# Install dependencies
uv sync

# Add a dependency
uv add httpx

# Run a script
uv run python my_script.py

# Run tests
uv run pytest
```

---

## Type Safety

- **Strong typing is mandatory.** All functions, methods, and class attributes must have complete type annotations.
- Use `from __future__ import annotations` at the top of every module.
- Run **`mypy`** in strict mode before committing. Zero type errors are expected.
- Prefer `typing` and `collections.abc` stdlib types; use `X | Y` union syntax (not `Union[X, Y]`).
- Never use `Any` unless absolutely unavoidable — if used, add a `# type: ignore` comment with a justification.

```python
from __future__ import annotations

from collections.abc import Sequence


def process_items(items: Sequence[str]) -> list[str]:
    return [item.strip() for item in items]
```

**`mypy` configuration (`pyproject.toml`):**

```toml
[tool.mypy]
strict = true
python_version = "3.12"
```

---

## HTTP Clients & Sync Conventions

- Use **`urllib.request`** (sync) for all HTTP requests to avoid external dependencies. Do not use `httpx` or `requests`.
- Set explicit `timeout` values using the `timeout` parameter in `urlopen` — never rely on the default.
- Build URLs using `urllib.parse`.
- All operations should be implemented synchronously for simplicity, as we avoid external async dependencies.
- Maintain strong type definitions around all standard library API usage.

```python
from __future__ import annotations

import json
import urllib.request
import urllib.error


def fetch_data(url: str) -> dict[str, object]:
    req = urllib.request.Request(url, headers={"User-Agent": "MyBot/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=10.0) as response:
            return json.loads(response.read())  # type: ignore[no-any-return]
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP error: {e.code}") from e
```

---

## Docstrings

- All public modules, classes, functions, and methods must have docstrings.
- Use **Google style** docstrings. Do not use NumPy or reStructuredText style.
- Docstring content should describe *what* and *why*, not restate the type annotations (those live in the signature).
- Private helpers (prefixed `_`) should have docstrings where the behaviour is non-obvious.

```python
from __future__ import annotations

from collections.abc import Sequence


def process_items(items: Sequence[str], max_length: int = 100) -> list[str]:
    """Strip whitespace from each item and drop any that exceed the length limit.

    Args:
        items: The raw strings to process.
        max_length: Items longer than this (after stripping) are excluded.

    Returns:
        A list of stripped strings whose length is within the limit.

    Raises:
        ValueError: If max_length is not a positive integer.
    """
    if max_length <= 0:
        raise ValueError(f"max_length must be positive, got {max_length}")
    return [s for item in items if len(s := item.strip()) <= max_length]


class DataClient:
    """Async client for fetching and caching remote data.

    Attributes:
        base_url: Root URL all requests are resolved against.
        timeout: Per-request timeout in seconds.
    """

    def __init__(self, base_url: str, timeout: float = 10.0) -> None:
        """Initialise the client.

        Args:
            base_url: Root URL all requests are resolved against.
            timeout: Per-request timeout in seconds. Defaults to 10.0.
        """
        self.base_url = base_url
        self.timeout = timeout
```

**Section reference:**

| Section | When to include |
|---------|----------------|
| `Args` | Whenever the function accepts parameters |
| `Returns` | Whenever the function returns a non-`None` value |
| `Raises` | Whenever the function explicitly raises an exception |
| `Yields` | For generator functions |
| `Attributes` | On class docstrings for public instance/class attributes |
| `Example` | Optional, for complex or non-obvious public APIs |

**`ruff` configuration (`pyproject.toml`):**

```toml
[tool.ruff.lint]
select = ["D"]          # pydocstyle rules

[tool.ruff.lint.pydocstyle]
convention = "google"
```

---

## Project Structure

```
project/
├── src/
│   └── my_package/
│       ├── __init__.py
│       └── ...
├── tests/
├── pyproject.toml
└── AGENTS.md
```

- All source code lives under `src/`.
- Tests live under `tests/` and mirror the `src/` layout.
- `pyproject.toml` is the single source of truth for project metadata, dependencies, and tool config.

---

## Tooling Summary

| Tool | Purpose |
|------|---------|
| `uv` | Package manager, venv, script runner |
| `mypy --strict` | Static type checking |
| `pytest` | Testing |
| `ruff` | Linting and formatting |

---

## Nationstates API

nationstates_api_guide.md