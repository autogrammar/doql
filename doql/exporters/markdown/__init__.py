"""Export DoqlSpec → Markdown documentation.

Re-exports the public API from submodules.
"""
from __future__ import annotations

import pathlib
from typing import IO

from ...parsers.models import DoqlSpec
from .sections import (
    _h, _field_type_str, _entity_section, _interface_section,
    _workflow_section, _document_section, _report_section,
)
from .writers import (
    _write_header, _write_data_sources, _write_entities,
    _write_interfaces, _write_documents, _write_reports,
    _write_workflows, _write_roles, _write_integrations,
    _write_deployment,
)

__all__ = [
    "_document_section",
    "_entity_section",
    "_field_type_str",
    "_h",
    "_interface_section",
    "_report_section",
    "_workflow_section",
    "_write_data_sources",
    "_write_deployment",
    "_write_documents",
    "_write_entities",
    "_write_header",
    "_write_integrations",
    "_write_interfaces",
    "_write_reports",
    "_write_roles",
    "_write_workflows",
    "export_markdown",
    "export_markdown_file",
]


def export_markdown(spec: DoqlSpec, out: IO[str]) -> None:
    """Write DoqlSpec as Markdown documentation to the given stream."""
    _write_header(spec, out)
    _write_data_sources(spec, out)
    _write_entities(spec, out)
    _write_interfaces(spec, out)
    _write_documents(spec, out)
    _write_reports(spec, out)
    _write_workflows(spec, out)
    _write_roles(spec, out)
    _write_integrations(spec, out)
    _write_deployment(spec, out)


def check_markdown_target(path: pathlib.Path) -> None:
    """Check before a CLI stream or library call opens a file for writing."""
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError("Unsafe Markdown target")
    if path.exists():
        with path.open("rb") as stream:
            first = stream.readline(512).removeprefix(b"\xef\xbb\xbf").lstrip()
        if first.startswith(b"<!-- GENERATED"):
            raise ValueError("Managed Markdown. Edit README.template.md or the formal manifest.")


def export_markdown_file(spec: DoqlSpec, path: pathlib.Path) -> None:
    """Write DoqlSpec as Markdown to a file."""
    check_markdown_target(pathlib.Path(path))
    with open(path, "w", encoding="utf-8") as f:
        export_markdown(spec, f)
