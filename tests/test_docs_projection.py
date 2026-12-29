"""Contract tests for the existing DOQL documentation producer."""

from __future__ import annotations

import sys

import pytest

from doql import autoupdate
from doql.cli.main import main
from doql.exporters.markdown import export_markdown_file
from doql.generators import docs_gen
from doql.parsers import parse_text

APP = 'APP: "Demo"\nVERSION: "0.1.0"\n\nENTITY Thing:\n  id: uuid! auto\n  name: string! unique\n'
EXPECTED = (
    b"# Demo\n\nAuto-generated documentation.\n\n## Entities\n\n- **Thing**\n\n## Interfaces\n\n\n"
)
NOTICE = "<!-- GENERATED — edytuj README.template.md, źródła w docs/ lub formalny manifest -->\n"


@pytest.fixture
def project(tmp_path, monkeypatch):
    folder = tmp_path / "demo"
    folder.mkdir()
    (folder / "app.doql").write_text(APP, encoding="utf-8")
    monkeypatch.setattr(autoupdate, "check_for_updates", lambda *_: pytest.fail("update check"))
    return folder


def run(folder, *args):
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(sys, "argv", ["doql", "-d", str(folder), *map(str, args)])
        return main()


def test_legacy_bytes_changed_input_and_no_extra_outputs(project, capsys):
    index = project / "docs" / "index.md"
    assert run(project, "docs", "--check") == 1
    assert "app.doql" in capsys.readouterr().err
    assert not index.parent.exists()
    assert run(project, "docs") == 0
    assert index.read_bytes() == EXPECTED
    stamp = index.stat().st_mtime_ns
    assert run(project, "docs", "--check") == run(project, "docs") == 0
    assert index.stat().st_mtime_ns == stamp
    (project / "app.doql").write_text(APP.replace("Demo", "Next"), encoding="utf-8")
    assert run(project, "docs", "--check") == 1
    assert index.read_bytes() == EXPECTED
    assert run(project, "docs") == 0
    assert index.read_bytes() == EXPECTED.replace(b"Demo", b"Next")
    assert set(project.rglob("*")) == {project / "app.doql", index.parent, index}


def test_drift_points_to_selected_source(project, capsys):
    (project / "app.doql").rename(project / "other.doql")
    args = ("-f", "other.doql", "docs")
    assert run(project, *args) == 0
    index = project / "docs" / "index.md"
    index.write_bytes(EXPECTED + b"manual")
    assert run(project, *args, "--check") == 1
    assert index.read_bytes() == EXPECTED + b"manual"
    message = capsys.readouterr().err
    assert "other.doql" in message and "index.md" in message


def test_partial_or_missing_source_does_not_replace_index(project):
    assert run(project, "docs") == 0
    source = project / "app.doql"
    source.unlink()
    assert run(project, "docs") == 1
    source.write_text("invalid", encoding="utf-8")
    assert run(project, "docs") == 1
    spec = parse_text(APP)
    spec.parse_errors.append(object())
    with pytest.raises(ValueError):
        docs_gen.generate(spec, project / "docs")
    assert (project / "docs/index.md").read_bytes() == EXPECTED


@pytest.mark.parametrize("target", ["docs", "docs/index.md", "app.doql"])
def test_no_symlink_read_or_write(project, target):
    external = project.parent / "outside"
    local = project / target
    local.parent.mkdir(exist_ok=True)
    if target == "docs":
        external.mkdir()
    else:
        external.write_text(APP, encoding="utf-8")
        local.unlink(missing_ok=True)
    local.symlink_to(external)
    assert run(project, "docs") == 1
    assert run(project, "docs", "--check") == 1
    assert local.is_symlink()
    if external.is_dir():
        assert not list(external.iterdir())
    else:
        assert external.read_text(encoding="utf-8") == APP


def test_no_parent_escape(project):
    (project.parent / "outside.doql").write_text(APP, encoding="utf-8")
    assert run(project, "-f", "../outside.doql", "docs") == 1
    assert not (project / "docs").exists()


def test_owned_markdown_export_is_rejected_before_truncation(project, capsys):
    path = project / "README.md"
    path.write_text(NOTICE + "# Kept\n", encoding="utf-8")
    with pytest.raises(ValueError, match="README.template.md"):
        export_markdown_file(parse_text(APP), path)
    assert run(project, "export", "--format", "markdown", "-o", path) == 1
    assert "README.template.md" in capsys.readouterr().err
    assert path.read_text(encoding="utf-8") == NOTICE + "# Kept\n"


def test_plain_export_still_works_and_rejects_link(project):
    path = project / "guide.md"
    export_markdown_file(parse_text(APP), path)
    assert b"Demo" in path.read_bytes()
    link = project / "alias.md"
    link.symlink_to(path)
    with pytest.raises(ValueError):
        export_markdown_file(parse_text(APP), link)


def test_unmanaged_index_survives_render(project):
    index = project / "docs" / "index.md"
    index.parent.mkdir()
    index.write_bytes(b"# Original\n")
    assert run(project, "docs") == 1
    assert index.read_bytes() == b"# Original\n"


def test_other_export_format_cannot_erase_owned_readme(project):
    path = project / "README.md"
    path.write_text(NOTICE, encoding="utf-8")
    assert run(project, "export", "--format", "yaml", "-o", path) == 1
    assert path.read_text(encoding="utf-8") == NOTICE


def test_replace_failure_leaves_old_bytes_and_no_debris(project, monkeypatch):
    assert run(project, "docs") == 0
    index = project / "docs" / "index.md"
    (project / "app.doql").write_text(APP.replace("Demo", "Next"), encoding="utf-8")

    def unavailable(*_):
        raise OSError("read only")

    monkeypatch.setattr(type(index), "replace", unavailable)
    assert run(project, "docs") == 1
    assert list(index.parent.iterdir()) == [index]
    assert index.read_bytes() == EXPECTED
