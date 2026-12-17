"""Token dispatch must reach the QUERY/VALIDATE/RESOLVE handlers defined in handlers.query."""

import pytest

from dsl2doql.handlers import command, query


@pytest.mark.parametrize("name", ["handle_query", "handle_validate", "handle_resolve"])
def test_command_module_binds_query_handlers(name):
    assert getattr(command, name) is getattr(query, name)


def test_validate_line_reaches_the_validate_handler(tmp_path):
    missing = tmp_path / "missing.doql.less"
    result = command.handle_from_tokens(f"VALIDATE {missing}", [], default_file=None)

    assert result.action == "validate"
    assert "is not defined" not in (result.error or "")
