"""Text DSL → dict."""

from __future__ import annotations

import shlex
from collections.abc import Callable
from typing import Any


def split_command(line: str) -> list[str]:
    line = line.strip()
    if not line or line.startswith("#"):
        return []
    try:
        return shlex.split(line, posix=True)
    except ValueError:
        return line.split()


def pick_flag(tokens: list[str], flag: str) -> str | None:
    if flag in tokens:
        idx = tokens.index(flag)
        if idx + 1 < len(tokens):
            return tokens[idx + 1]
    return None


def _set_flag(
    cmd: dict[str, Any],
    rest: list[str],
    *flags: str,
    key: str,
    lower: bool = False,
) -> None:
    for flag in flags:
        value = pick_flag(rest, flag)
        if value:
            cmd[key] = value.lower() if lower else value
            return


def _parse_query(rest: list[str]) -> dict[str, Any]:
    cmd: dict[str, Any] = {"target": rest[0] if rest else ""}
    _set_flag(cmd, rest, "FILE", key="file")
    _set_flag(cmd, rest, "FORMAT", key="format", lower=True)
    return cmd


def _parse_validate(rest: list[str]) -> dict[str, Any]:
    return {"path": rest[0] if rest else ""}


def _parse_resolve(rest: list[str]) -> dict[str, Any]:
    cmd: dict[str, Any] = {"text": " ".join(rest)}
    _set_flag(cmd, rest, "FILE", key="file")
    return cmd


def _parse_patch_or_append(rest: list[str]) -> dict[str, Any]:
    cmd: dict[str, Any] = {"target": rest[0] if rest else ""}
    _set_flag(cmd, rest, "WITH", key="with_path")
    _set_flag(cmd, rest, "FILE", key="file")
    return cmd


def _parse_materialize(rest: list[str]) -> dict[str, Any]:
    cmd: dict[str, Any] = {"target": rest[0] if rest else ""}
    _set_flag(cmd, rest, "TO", "DEST", key="dest")
    _set_flag(cmd, rest, "FILE", key="file")
    return cmd


def _parse_apply(rest: list[str]) -> dict[str, Any]:
    cmd: dict[str, Any] = {"target": rest[0] if rest else ""}
    _set_flag(cmd, rest, "MODE", key="mode", lower=True)
    _set_flag(cmd, rest, "TO", "DEST", key="dest")
    _set_flag(cmd, rest, "WITH", key="with_path")
    _set_flag(cmd, rest, "FILE", key="file")
    return cmd


def _parse_generate(rest: list[str]) -> dict[str, Any]:
    cmd: dict[str, Any] = {"text": rest[0].strip('"').strip("'") if rest else ""}
    _set_flag(cmd, rest, "OUT", key="out")
    return cmd


def _parse_convert(rest: list[str]) -> dict[str, Any]:
    cmd: dict[str, Any] = {"source": rest[0] if rest else ""}
    _set_flag(cmd, rest, "OUT", key="out")
    return cmd


def _parse_adopt(rest: list[str]) -> dict[str, Any]:
    cmd: dict[str, Any] = {"root": rest[0] if rest else "."}
    _set_flag(cmd, rest, "OUT", key="out")
    return cmd


_VERB_PARSERS: dict[str, Callable[[list[str]], dict[str, Any]]] = {
    "QUERY": _parse_query,
    "VALIDATE": _parse_validate,
    "RESOLVE": _parse_resolve,
    "PATCH": _parse_patch_or_append,
    "UPDATE": _parse_patch_or_append,
    "REPLACE": _parse_patch_or_append,
    "APPEND": _parse_patch_or_append,
    "MATERIALIZE": _parse_materialize,
    "APPLY": _parse_apply,
    "GENERATE": _parse_generate,
    "CONVERT": _parse_convert,
    "ADOPT": _parse_adopt,
}


def parse_line(line: str) -> dict[str, Any] | None:
    tokens = split_command(line)
    if not tokens:
        return None
    verb = tokens[0].upper()
    rest = tokens[1:]
    cmd: dict[str, Any] = {"verb": verb}
    parser = _VERB_PARSERS.get(verb)
    if parser is not None:
        cmd.update(parser(rest))
    else:
        cmd["args"] = rest
    return cmd


def to_text(cmd: dict[str, Any]) -> str:
    verb = str(cmd.get("verb", "")).upper()
    parts = [verb]
    for key, flag in (
        ("target", None),
        ("path", None),
        ("text", None),
        ("source", None),
        ("root", None),
    ):
        if val := cmd.get(key):
            parts.append(f'"{val}"' if " " in str(val) else str(val))
    for key, flag in (("file", "FILE"), ("format", "FORMAT"), ("with_path", "WITH"), ("dest", "TO"), ("out", "OUT"), ("mode", "MODE")):
        if val := cmd.get(key):
            parts.extend([flag or key.upper(), str(val)])
    return " ".join(parts)
