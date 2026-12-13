from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from nlp2doql.apply import apply_nl


def test_apply_validate_intent(tmp_path: Path) -> None:
    doc = tmp_path / "app.doql.less"
    doc.write_text('app { name: "Demo"; version: 1.0.0; }\n', encoding="utf-8")
    result = apply_nl(f"validate {doc}", file=str(doc))
    assert result.action == "validate"
    assert result.ok is True


def test_apply_query_intent(tmp_path: Path) -> None:
    doc = tmp_path / "app.doql.less"
    doc.write_text('app { name: "Demo"; version: 1.0.0; }\n', encoding="utf-8")
    with patch("uri2doql.query.resolve_doql_file", return_value=doc):
        result = apply_nl("show app metadata", file=str(doc))
    assert result.action == "query"
    assert result.ok is True


def test_apply_generate_intent(tmp_path: Path) -> None:
    out = tmp_path / "out.doql.less"
    fake = SimpleNamespace(
        ok=True,
        doql='app { name: "CRM"; }',
        output_path=str(out),
        plan=SimpleNamespace(planner="rules"),
        validation={"ok": True},
        error=None,
    )
    with patch("nlp2doql.pipeline.generate_spec", return_value=fake) as mock_gen:
        result = apply_nl("generate CRM app", dest=str(out))
    assert result.ok is True
    assert result.action == "generate"
    assert result.uri == "doql://generate"
    assert result.data["planner"] == "rules"
    mock_gen.assert_called_once_with("generate CRM app", out_path=str(out), validate=True)


def test_apply_patch_requires_content_and_dispatches_modes() -> None:
    hit = SimpleNamespace(uri="doql://block/app")
    with patch("nlp2doql.apply.best_uri", return_value=hit):
        missing = apply_nl("update app metadata")
    assert missing.ok is False
    assert missing.action == "patch"
    assert missing.error == "patch/edit requires content (use --with or content=)"

    patch_res = SimpleNamespace(ok=True, error=None, to_dict=lambda: {"ok": True, "mode": "patch"})
    append_res = SimpleNamespace(ok=True, error=None, to_dict=lambda: {"ok": True, "mode": "append"})
    with patch("nlp2doql.apply.best_uri", return_value=hit), \
         patch("uri2doql.patch.apply_uri", side_effect=[patch_res, append_res]) as mock_apply:
        res_patch = apply_nl("edit app block", content='app { name: "X"; }', file="a.doql.less")
        res_append = apply_nl("append app block", content='entity[name="Y"] {}', file="a.doql.less")
    assert res_patch.ok is True
    assert res_append.ok is True
    assert mock_apply.call_args_list[0].kwargs["mode"] == "patch"
    assert mock_apply.call_args_list[1].kwargs["mode"] == "append"


def test_apply_materialize_intent(tmp_path: Path) -> None:
    hit = SimpleNamespace(uri="doql://block/app")
    mat = SimpleNamespace(ok=True, error=None, to_dict=lambda: {"ok": True, "dest": str(tmp_path)})
    with patch("nlp2doql.apply.best_uri", return_value=hit), \
         patch("uri2doql.materialize.materialize_uri", return_value=mat) as mock_mat:
        result = apply_nl("export app block", dest=str(tmp_path))
    assert result.ok is True
    assert result.action == "materialize"
    assert result.uri == "doql://block/app"
    mock_mat.assert_called_once_with("doql://block/app", dest=str(tmp_path))


def test_apply_unresolved_uri_and_exception_fallback() -> None:
    with patch("nlp2doql.apply.best_uri", return_value=None):
        unresolved = apply_nl("show unknown thing")
    assert unresolved.ok is False
    assert unresolved.action == "query"
    assert unresolved.error == "could not resolve NL to doql:// URI"

    with patch("nlp2doql.apply.best_uri", side_effect=RuntimeError("boom")):
        errored = apply_nl("show app")
    assert errored.ok is False
    assert errored.action == "query"
    assert errored.error == "boom"
