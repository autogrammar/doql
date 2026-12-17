"""Regression test: the Vite generator must not shadow the slug() helper."""
from __future__ import annotations

from doql.generators import vite_gen
from doql.parsers.models import DoqlSpec


def test_vite_generate_writes_config_tsconfig_and_index(tmp_path) -> None:
    spec = DoqlSpec(app_name="Demo Shop")

    vite_gen.generate(spec, {"VITE_PORT": "5199"}, tmp_path)

    written = {p.relative_to(tmp_path).as_posix() for p in tmp_path.rglob("*") if p.is_file()}
    assert any(name.endswith("vite.config.ts") for name in written)
    assert any(name.endswith("tsconfig.json") for name in written)
    assert any(name.endswith("index.html") for name in written)
    config = next(p for p in tmp_path.rglob("vite.config.ts"))
    assert "5199" in config.read_text()
