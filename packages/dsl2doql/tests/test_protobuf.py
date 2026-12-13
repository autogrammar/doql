import json

import pytest
from dsl2doql.codec import decode_protobuf as decode_text_pb
from dsl2doql.codec import encode_protobuf as encode_text_pb
from dsl2doql.codec import roundtrip_text
from dsl2doql.pb_codec import (
    decode_protobuf,
    decode_protobuf_to_text,
    encode_protobuf,
    encode_result_protobuf,
    encode_text_to_protobuf,
    envelope_to_dict,
    result_to_pb,
)
from dsl2doql.result import DslResult
from dsl2doql.schema_registry import validate_schema_registry
from dsl2doql.v1 import command_pb2, result_pb2


def test_protobuf_roundtrip() -> None:
    line = "QUERY doql://block/app FORMAT json"
    assert "QUERY" in roundtrip_text(line)
    assert decode_text_pb(encode_text_pb(line)) == line


def test_schema_registry() -> None:
    assert validate_schema_registry() == []


@pytest.mark.parametrize(
    ("cmd", "expected"),
    [
        (
            {"verb": "query", "target": "doql://entity/User", "file": "app.doql.yaml", "format": "yaml"},
            {"verb": "QUERY", "target": "doql://entity/User", "file": "app.doql.yaml", "format": "yaml"},
        ),
        (
            {"verb": "QUERY", "target": "doql://block/app"},
            {"verb": "QUERY", "target": "doql://block/app", "format": "json"},
        ),
        (
            {"verb": "VALIDATE", "path": "app.doql.yaml"},
            {"verb": "VALIDATE", "path": "app.doql.yaml"},
        ),
        (
            {"verb": "RESOLVE", "text": "find orders", "file": "orders.doql.yaml"},
            {"verb": "RESOLVE", "text": "find orders", "file": "orders.doql.yaml"},
        ),
        (
            {"verb": "PATCH", "target": "doql://entity/User", "with_path": "patch.yaml", "file": "app.doql.yaml"},
            {"verb": "PATCH", "target": "doql://entity/User", "with_path": "patch.yaml", "file": "app.doql.yaml"},
        ),
        (
            {"verb": "UPDATE", "target": "doql://entity/User", "with_path": "upd.yaml"},
            {"verb": "UPDATE", "target": "doql://entity/User", "with_path": "upd.yaml"},
        ),
        (
            {"verb": "REPLACE", "target": "doql://entity/User", "file": "app.doql.yaml"},
            {"verb": "REPLACE", "target": "doql://entity/User", "file": "app.doql.yaml"},
        ),
        (
            {"verb": "GENERATE", "text": "add billing entity", "out": "gen.doql.yaml"},
            {"verb": "GENERATE", "text": "add billing entity", "out": "gen.doql.yaml"},
        ),
        (
            {"verb": "ADOPT", "root": "services/api", "out": "adopted.doql.yaml"},
            {"verb": "ADOPT", "root": "services/api", "out": "adopted.doql.yaml"},
        ),
        (
            {"verb": "ADOPT"},
            {"verb": "ADOPT", "root": "."},
        ),
        (
            {"verb": "MATERIALIZE", "target": "doql://block/app", "dest": "out/", "file": "app.doql.yaml"},
            {"verb": "MATERIALIZE", "target": "doql://block/app", "dest": "out/", "file": "app.doql.yaml"},
        ),
        (
            {"verb": "CONVERT", "source": "app.doql.md", "out": "app.doql.yaml"},
            {"verb": "CONVERT", "source": "app.doql.md", "out": "app.doql.yaml"},
        ),
    ],
)
def test_pb_codec_dict_roundtrip_all_verbs(cmd: dict[str, str], expected: dict[str, str]) -> None:
    payload = encode_protobuf(cmd, default_file="fallback.doql.yaml", correlation_id="corr-1")
    assert decode_protobuf(payload) == expected


def test_pb_codec_edge_cases() -> None:
    # Explicit empty query.format is omitted on decode, whereas adopt.root defaults to "."
    assert decode_protobuf(encode_protobuf({"verb": "QUERY", "format": ""})) == {"verb": "QUERY"}
    assert decode_protobuf(encode_protobuf({"verb": "ADOPT", "root": ""})) == {"verb": "ADOPT", "root": "."}

    # Unknown verb preserves verb only
    assert decode_protobuf(encode_protobuf({"verb": "unknown", "target": "ignored"})) == {"verb": "UNKNOWN"}

    # Mismatched body oneof returns verb only
    env = command_pb2.DslEnvelope()
    env.verb = "QUERY"
    env.validate.path = "app.doql.yaml"
    assert envelope_to_dict(env) == {"verb": "QUERY"}


def test_pb_codec_text_and_result_helpers() -> None:
    line = "VALIDATE app.doql.yaml"
    raw = encode_text_to_protobuf(line, default_file="app.doql.yaml", correlation_id="cid-2")
    assert decode_protobuf_to_text(raw) == roundtrip_text(line)

    with pytest.raises(ValueError, match="empty command"):
        encode_text_to_protobuf("   ")

    res = DslResult(
        ok=True,
        command="QUERY doql://block/app",
        action="query",
        output="ok — 1 item",
        data={"count": 1, "label": "zażółć"},
        error=None,
        event_id="evt-9",
    )
    pb = result_to_pb(res)
    assert pb.ok is True
    assert pb.verb == "QUERY"
    assert json.loads(pb.data_json.decode("utf-8")) == {"count": 1, "label": "zażółć"}

    parsed = result_pb2.DslResult()
    parsed.ParseFromString(encode_result_protobuf(res))
    assert parsed.event_id == "evt-9"
    assert parsed.command == "QUERY doql://block/app"
    assert parsed.action == "query"
    assert parsed.error == ""
