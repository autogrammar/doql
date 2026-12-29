"""Docs command — generate or check the DOQL documentation index."""

from __future__ import annotations

import argparse
import pathlib
import sys

from ... import parsers
from ...generators import docs_gen


def cmd_docs(args: argparse.Namespace) -> int:
    """Read one project source, without update checks or environment expansion."""
    root = pathlib.Path(getattr(args, "dir", None) or ".").resolve()
    source = root / (getattr(args, "file", None) or "app.doql")
    check = getattr(args, "check", False)
    try:
        if not source.is_relative_to(root) or ".." in source.parts or source.resolve() != source:
            raise ValueError("Unsafe DOQL source")
        if not source.is_file():
            raise ValueError("Missing DOQL source")
        docs_gen.generate(parsers.parse_file(source), root / "docs", check=check)
    except (OSError, RuntimeError, ValueError) as error:
        print(f"{error}. Check {source.name} and run doql docs.", file=sys.stderr)
        return 1
    print("Docs are current" if check else f"📚 Docs generated in {root / 'docs'}")
    return 0
