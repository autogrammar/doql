import json
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest
import yaml

from uri2doql import (
    uri_for_block,
    uri_for_file,
    uri_for_generate,
    is_doql_uri,
    query_uri,
    materialize_uri,
    resolve_prompt_to_doql_uri,
)
from uri2doql.cli import main as cli_main


def test_uri_builders() -> None:
    assert uri_for_file("app.doql.less") == "doql://file/app.doql.less"
    assert uri_for_block("app") == "doql://block/app"
    assert uri_for_block("entity", "Contact") == "doql://block/entity/Contact"
    assert uri_for_generate("CRM") == "doql://generate?prompt=CRM"
    assert is_doql_uri("doql://block/app") is True
    assert is_doql_uri("http://example.com") is False


def test_query_and_materialize_file(tmp_path: Path) -> None:
    # Prepare dummy app.doql.less file
    doc_path = tmp_path / "app.doql.less"
    doc_path.write_text(
        """
        app {
          name: "Test App";
        }
        entity[name="Contact"] {
          first_name: string;
        }
        workflow[name="install"] {
          trigger: manual;
        }
        """,
        encoding="utf-8",
    )

    # We need to resolve the file name in uri2doql.files.resolve_doql_file.
    # We will mock resolve_doql_file to return our dummy path.
    with patch("uri2doql.query.resolve_doql_file", return_value=doc_path), \
         patch("uri2doql.materialize.resolve_doql_file", return_value=doc_path):

        # Query app block
        res = query_uri("doql://block/app", file=str(doc_path))
        assert res.ok is True
        assert res.data["name"] == "Test App"

        # Query entity block
        res = query_uri("doql://block/entity/Contact", file=str(doc_path))
        assert res.ok is True
        assert "Contact" in res.rendered

        # Materialize entity block to a separate file
        out_path = tmp_path / "contact.less"
        mat = materialize_uri("doql://block/entity/Contact", dest=str(out_path))
        assert mat.ok is True
        assert out_path.is_file()
        assert "Contact" in out_path.read_text(encoding="utf-8")


def test_resolve_prompt_e2e_toon() -> None:
    # Parse our TestTOON file
    toon_path = Path(__file__).parent / "uri2doql.testql.toon.yaml"
    assert toon_path.is_file()

    # Simple parser for the PROMPTS table in the TestTOON
    lines = toon_path.read_text(encoding="utf-8").splitlines()
    rows = []
    in_prompts = False
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("PROMPTS"):
            in_prompts = True
            continue
        if in_prompts:
            if line.endswith(":") or (("{" in line or "}" in line) and not ("\"" in line or "'" in line)):
                # header or another block
                in_prompts = False
                continue
            # split by comma
            parts = [p.strip().strip('"').strip("'") for p in line.split(",")]
            if len(parts) >= 4:
                rows.append({"id": parts[0], "nl": parts[2], "expect_uri": parts[3]})

    assert len(rows) > 0

    # Execute and assert each prompt resolution
    for r in rows:
        hits = resolve_prompt_to_doql_uri(r["nl"])
        assert len(hits) > 0, f"Failed to resolve: {r['nl']}"
        # The best match (highest confidence) should be the first one
        best_hit = hits[0]
        assert best_hit.uri == r["expect_uri"], f"Prompt '{r['nl']}' resolved to {best_hit.uri}, expected {r['expect_uri']}"


def test_cli_query(tmp_path: Path) -> None:
    doc_path = tmp_path / "app.doql.less"
    doc_path.write_text("app { name: \"Test\"; }", encoding="utf-8")
    with patch("uri2doql.query.resolve_doql_file", return_value=doc_path):
        code = cli_main(["query", "--uri", "doql://block/app", "--file", str(doc_path)])
        assert code == 0


def test_cli_resolve() -> None:
    with patch("sys.stdout") as mock_stdout:
        code = cli_main(["resolve", "read app metadata"])
        assert code == 0


def test_materialize_file_copies_to_dest(tmp_path: Path) -> None:
    src = tmp_path / "source.doql.less"
    src.write_text('app { name: "Demo"; }\n', encoding="utf-8")
    dest = tmp_path / "nested" / "copied.doql.less"
    with patch("uri2doql.materialize.resolve_doql_file", return_value=src):
        res = materialize_uri(f"doql://file/{src.name}", dest=str(dest))
    assert res.ok is True
    assert res.dest == str(dest.resolve())
    assert res.selector == str(src)
    assert res.source == f"file:{src}"
    assert dest.read_text(encoding="utf-8") == 'app { name: "Demo"; }\n'


def test_materialize_file_without_dest_returns_source(tmp_path: Path) -> None:
    src = tmp_path / "source.doql.less"
    src.write_text('app { name: "Demo"; }\n', encoding="utf-8")
    with patch("uri2doql.materialize.resolve_doql_file", return_value=src):
        res = materialize_uri(f"doql://file/{src.name}")
    assert res.ok is True
    assert res.dest == str(src)
    assert res.selector == str(src)


def test_materialize_block_requires_dest() -> None:
    res = materialize_uri("doql://block/app")
    assert res.ok is False
    assert res.dest == ""
    assert res.error == "block materialize requires --dest or ?dest="


def test_materialize_unsupported_source() -> None:
    res = materialize_uri("doql://unknown/x")
    assert res.ok is False
    assert res.error == "unsupported doql source: unknown"


def test_materialize_generate_success_and_error_fallback(tmp_path: Path) -> None:
    dest = tmp_path / "gen.doql.less"
    ok_result = MagicMock(ok=True, error=None)
    with patch("nlp2doql.pipeline.generate_spec", return_value=ok_result) as mock_gen:
        res = materialize_uri("doql://generate?prompt=CRM", dest=str(dest))
    assert res.ok is True
    assert res.dest == str(dest.resolve())
    assert res.selector == "generate"
    assert res.keys == ["prompt"]
    assert res.source == "nlp2doql"
    mock_gen.assert_called_once_with("CRM", out_path=str(dest), validate=True)

    fail_result = MagicMock(ok=False, error="bad prompt")
    with patch("nlp2doql.pipeline.generate_spec", return_value=fail_result):
        err_res = materialize_uri("doql://generate?prompt=CRM")
    assert err_res.ok is False
    assert err_res.dest == "app.doql.less"
    assert err_res.error == "bad prompt"


def test_resolve_prompt_empty_returns_empty() -> None:
    assert resolve_prompt_to_doql_uri("") == []
    assert resolve_prompt_to_doql_uri("   ") == []


def test_resolve_prompt_generate_file_and_dedupe() -> None:
    hits = resolve_prompt_to_doql_uri(
        "generate app contact kontakt from app.doql",
        file="custom.doql.less",
        dest="out.doql.less",
    )
    uris = [h.uri for h in hits]
    assert hits[0].match_reason == "nlp2doql:generate"
    assert hits[0].confidence == 0.85
    assert "dest=out.doql.less" in hits[0].uri
    assert [h.confidence for h in hits] == sorted((h.confidence for h in hits), reverse=True)
    assert len(uris) == len(set(uris))
    assert any(h.match_reason == "file:doql_manifest" and "custom.doql.less" in h.uri for h in hits)
    assert sum(1 for h in hits if h.match_reason == "block:contact") == 1


def test_resolve_prompt_entity_workflow_and_cli_with_file() -> None:
    plain = resolve_prompt_to_doql_uri("install test cli contact")
    assert {h.uri for h in plain} == {
        "doql://block/workflow/install",
        "doql://block/workflow/test",
        "doql://block/interface/cli/page/doql",
        "doql://block/entity/Contact",
    }
    scoped = resolve_prompt_to_doql_uri("workflow cli contact", file="app.doql.less")
    assert {h.uri for h in scoped} == {
        "doql://block/workflow/install?file=app.doql.less",
        "doql://block/interface/cli/page/doql?file=app.doql.less",
        "doql://block/entity/Contact?file=app.doql.less",
    }


def test_cli_dispatch_query_resolve_patch_update_append_apply(
    tmp_path: Path, capsys
) -> None:
    manifest = tmp_path / "app.doql.less"
    manifest.write_text('app {\n  name: "Start";\n}\n', encoding="utf-8")

    assert cli_main(["query", "--uri", f"doql://block/app?file={manifest}", "--json"]) == 0
    q_payload = json.loads(capsys.readouterr().out)
    assert q_payload["ok"] is True

    assert cli_main(["resolve", "generate crm", "--json"]) == 0
    r_payload = json.loads(capsys.readouterr().out)
    assert isinstance(r_payload, list) and len(r_payload) >= 1

    blk = tmp_path / "blk.less"
    blk.write_text('app {\n  name: "Patched";\n}\n', encoding="utf-8")
    assert cli_main(["patch", "--uri", f"doql://block/app?file={manifest}", "--with", str(blk)]) == 0
    p_payload = json.loads(capsys.readouterr().out)
    assert p_payload["ok"] is True

    blk.write_text('app {\n  name: "Updated";\n}\n', encoding="utf-8")
    assert cli_main(["update", "--uri", f"doql://block/app?file={manifest}", "--with", str(blk)]) == 0
    u_payload = json.loads(capsys.readouterr().out)
    assert u_payload["ok"] is True

    extra = tmp_path / "extra.less"
    extra.write_text('\nentity[name="Note"] {\n  text: string;\n}\n', encoding="utf-8")
    assert cli_main(["append", "--file", str(manifest), "--with", str(extra)]) == 0
    a_payload = json.loads(capsys.readouterr().out)
    assert a_payload["ok"] is True

    blk.write_text('app {\n  name: "Applied";\n}\n', encoding="utf-8")
    assert cli_main([
        "apply", "--uri", f"doql://block/app?file={manifest}", "--mode", "patch", "--with", str(blk), "--file", str(manifest),
    ]) == 0
    m_payload = json.loads(capsys.readouterr().out)
    assert m_payload["ok"] is True
    assert 'name: "Applied"' in manifest.read_text(encoding="utf-8")
