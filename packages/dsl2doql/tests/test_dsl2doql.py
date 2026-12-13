from pathlib import Path

from dsl2doql.cli import main as cli_main
from dsl2doql.engine import execute_dsl_line
from dsl2doql.grammar import parse_line, to_text

from doql.importers.oql_converter import convert_dsl_to_doql


def test_convert_via_dsl_engine(tmp_path: Path) -> None:
    oql = tmp_path / "test.oql"
    oql.write_text("SET NAME 'My test'\nSET pompa_1 1\n", encoding="utf-8")
    out = tmp_path / "workflow.less"
    result = execute_dsl_line(f"CONVERT {oql} OUT {out}")
    assert result.ok is True
    assert out.is_file()
    assert 'workflow[name="my_test"]' in out.read_text(encoding="utf-8")


def test_convert_oql_importer() -> None:
    doql = convert_dsl_to_doql("SET NAME 'My test'\nSET pompa_1 1\n")
    assert 'workflow[name="my_test"]' in doql


def test_cli_convert(tmp_path: Path) -> None:
    oql = tmp_path / "test.oql"
    oql.write_text("SET NAME 'My test'\n", encoding="utf-8")
    out = tmp_path / "workflow.less"
    code = cli_main(["-c", f"CONVERT {oql} OUT {out}"])
    assert code == 0
    assert out.is_file()


def test_grammar_parse_line_all_verbs_and_to_text() -> None:
    assert parse_line("") is None
    assert parse_line("   # comment") is None

    assert parse_line("query doql://block/app FILE app.less FORMAT YAML") == {
        "verb": "QUERY",
        "target": "doql://block/app",
        "file": "app.less",
        "format": "yaml",
    }
    assert parse_line("VALIDATE app.doql.less") == {"verb": "VALIDATE", "path": "app.doql.less"}
    assert parse_line("RESOLVE find contacts FILE crm.less") == {
        "verb": "RESOLVE",
        "text": "find contacts FILE crm.less",
        "file": "crm.less",
    }

    for alias in ("PATCH", "UPDATE", "REPLACE", "APPEND"):
        parsed = parse_line(f"{alias} blk WITH next.less FILE app.less")
        assert parsed == {
            "verb": alias,
            "target": "blk",
            "with_path": "next.less",
            "file": "app.less",
        }

    assert parse_line("MATERIALIZE blk DEST out.py FILE app.less") == {
        "verb": "MATERIALIZE",
        "target": "blk",
        "dest": "out.py",
        "file": "app.less",
    }
    assert parse_line("APPLY blk MODE PATCH TO out.less WITH blk.less FILE app.less") == {
        "verb": "APPLY",
        "target": "blk",
        "mode": "patch",
        "dest": "out.less",
        "with_path": "blk.less",
        "file": "app.less",
    }
    assert parse_line('GENERATE "crm app" OUT crm.less') == {
        "verb": "GENERATE",
        "text": "crm app",
        "out": "crm.less",
    }
    assert parse_line("ADOPT") == {"verb": "ADOPT", "root": "."}
    assert parse_line("ADOPT ./svc OUT svc.less") == {
        "verb": "ADOPT",
        "root": "./svc",
        "out": "svc.less",
    }
    assert parse_line("CUSTOM x y") == {"verb": "CUSTOM", "args": ["x", "y"]}

    cmd = parse_line("CONVERT in.oql OUT out.less")
    assert cmd == {"verb": "CONVERT", "source": "in.oql", "out": "out.less"}
    assert to_text(cmd) == "CONVERT in.oql OUT out.less"
