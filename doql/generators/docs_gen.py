"""Generate the DOQL documentation index, or check it without writing."""

from __future__ import annotations

import pathlib
import tempfile

from ..parsers import DoqlSpec, validate


def render(spec: DoqlSpec) -> str:
    """Preserve the established index bytes, refusing partial parser output."""
    if spec.parse_errors or any(issue.severity == "error" for issue in validate(spec, {})):
        raise ValueError("Invalid or incomplete DOQL input")
    return (
        f"# {spec.app_name}\n\n"
        "Auto-generated documentation.\n\n"
        "## Entities\n\n"
        + "\n".join(f"- **{e.name}**" for e in spec.entities)
        + "\n\n## Interfaces\n\n"
        + "\n".join(f"- **{i.name}** ({i.type})" for i in spec.interfaces)
        + "\n"
    )


def generate(spec: DoqlSpec, out: pathlib.Path, *, check: bool = False) -> None:
    """Compare exact bytes and replace only a changed DOQL index."""
    index = out / "index.md"
    if out.is_symlink() or index.is_symlink() or (index.exists() and not index.is_file()):
        raise ValueError("Unsafe documentation target docs/index.md")
    expected = render(spec).encode("utf-8")
    current = index.read_bytes() if index.exists() else None
    if current == expected:
        return
    if check:
        raise ValueError("Missing or drifted docs/index.md")
    if current is not None and current.splitlines()[1:3] != [b"", b"Auto-generated documentation."]:
        raise ValueError("Refusing to overwrite an unrecognized docs/index.md")
    out.mkdir(parents=True, exist_ok=True)
    pending = None
    try:
        with tempfile.NamedTemporaryFile(dir=out, delete=False) as handle:
            pending = pathlib.Path(handle.name)
            handle.write(expected)
        if current is not None:
            pending.chmod(index.stat().st_mode & 0o777)
        pending.replace(index)
    finally:
        if pending is not None:
            pending.unlink(missing_ok=True)
    print(f"    → {index.relative_to(out.parent)}")
