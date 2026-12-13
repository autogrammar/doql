"""Dict ↔ protobuf DslEnvelope / DslResult."""

from __future__ import annotations

import json
from typing import Any, NamedTuple

from dsl2doql.grammar import parse_line, to_text
from dsl2doql.result import DslResult
from dsl2doql.v1 import command_pb2, result_pb2

_BODY_MAP = {
    "QUERY": "query",
    "VALIDATE": "validate",
    "RESOLVE": "resolve",
    "PATCH": "patch",
    "UPDATE": "patch",
    "REPLACE": "patch",
    "GENERATE": "generate",
    "ADOPT": "adopt",
    "MATERIALIZE": "materialize",
    "CONVERT": "convert",
}


class _FieldSpec(NamedTuple):
    name: str
    encode_default: str = ""
    decode_default: str | None = None


_BODY_SPECS: dict[str, tuple[_FieldSpec, ...]] = {
    "query": (
        _FieldSpec("target"),
        _FieldSpec("file"),
        _FieldSpec("format", encode_default="json"),
    ),
    "validate": (_FieldSpec("path"),),
    "resolve": (_FieldSpec("text"), _FieldSpec("file")),
    "patch": (
        _FieldSpec("target"),
        _FieldSpec("with_path"),
        _FieldSpec("file"),
    ),
    "generate": (_FieldSpec("text"), _FieldSpec("out")),
    "adopt": (
        _FieldSpec("root", encode_default=".", decode_default="."),
        _FieldSpec("out"),
    ),
    "materialize": (
        _FieldSpec("target"),
        _FieldSpec("dest"),
        _FieldSpec("file"),
    ),
    "convert": (_FieldSpec("source"), _FieldSpec("out")),
}


def _populate_message(msg: Any, cmd: dict[str, Any], specs: tuple[_FieldSpec, ...]) -> None:
    for spec in specs:
        setattr(msg, spec.name, str(cmd.get(spec.name, spec.encode_default)))


def _extract_message(msg: Any, specs: tuple[_FieldSpec, ...]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for spec in specs:
        value = getattr(msg, spec.name)
        if spec.decode_default is not None:
            out[spec.name] = value or spec.decode_default
        elif value:
            out[spec.name] = value
    return out


def _set_body(envelope: command_pb2.DslEnvelope, cmd: dict[str, Any]) -> None:
    verb = str(cmd.get("verb", "")).upper()
    field = _BODY_MAP.get(verb)
    if not field:
        return
    _populate_message(getattr(envelope, field), cmd, _BODY_SPECS[field])


def envelope_to_dict(envelope: command_pb2.DslEnvelope) -> dict[str, Any]:
    verb = envelope.verb.upper()
    cmd: dict[str, Any] = {"verb": verb}
    field = _BODY_MAP.get(verb)
    if not field or envelope.WhichOneof("body") != field:
        return cmd
    cmd.update(_extract_message(getattr(envelope, field), _BODY_SPECS[field]))
    return cmd


def encode_protobuf(cmd: dict[str, Any], *, default_file: str = "", correlation_id: str = "") -> bytes:
    envelope = command_pb2.DslEnvelope()
    envelope.verb = str(cmd.get("verb", "")).upper()
    _set_body(envelope, cmd)
    envelope.default_file = default_file
    envelope.correlation_id = correlation_id
    return envelope.SerializeToString()


def decode_protobuf(data: bytes) -> dict[str, Any]:
    envelope = command_pb2.DslEnvelope()
    envelope.ParseFromString(data)
    return envelope_to_dict(envelope)


def encode_text_to_protobuf(line: str, *, default_file: str = "", correlation_id: str = "") -> bytes:
    cmd = parse_line(line)
    if cmd is None:
        raise ValueError("empty command")
    return encode_protobuf(cmd, default_file=default_file, correlation_id=correlation_id)


def decode_protobuf_to_text(data: bytes) -> str:
    return to_text(decode_protobuf(data))


def result_to_pb(result: DslResult) -> result_pb2.DslResult:
    pb = result_pb2.DslResult()
    pb.ok = result.ok
    pb.verb = (result.action or "").upper()
    pb.output = result.output
    pb.data_json = json.dumps(result.data, ensure_ascii=False).encode("utf-8")
    pb.error = result.error or ""
    pb.event_id = result.event_id or ""
    pb.command = result.command
    pb.action = result.action
    return pb


def encode_result_protobuf(result: DslResult) -> bytes:
    return result_to_pb(result).SerializeToString()
