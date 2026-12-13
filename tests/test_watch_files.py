"""Unit tests for doql.cli.build._watch_files strategies."""
from __future__ import annotations

import builtins
import os
import sys
import time
import types
from pathlib import Path
from typing import Any
from unittest import mock

from doql.cli import build as build_mod


def test_watch_with_watchfiles_invokes_callback(tmp_path: Path) -> None:
    target = tmp_path / "app.doql.less"
    target.write_text("app { name: 'demo'; }\n", encoding="utf-8")
    fake_mod = types.ModuleType("watchfiles")
    fake_mod.watch = lambda *paths, recursive=False: iter([{(1, str(target))}, {(2, str(target))}])  # type: ignore[attr-defined]
    calls = 0

    def _cb() -> None:
        nonlocal calls
        calls += 1

    with mock.patch.dict(sys.modules, {"watchfiles": fake_mod}):
        handled = build_mod._watch_with_watchfiles([target], _cb)
    assert handled is True
    assert calls == 2


def test_watch_with_watchdog_filters_dirs_debounces_and_handles_interrupt(tmp_path: Path) -> None:
    target = tmp_path / "app.doql.less"
    target.write_text("app {}\n", encoding="utf-8")

    class _BaseHandler:
        pass

    scheduled: list[tuple[object, str, bool]] = []
    lifecycle: list[str] = []

    class _FakeObserver:
        def schedule(self, handler: object, path: str, recursive: bool = False) -> None:
            scheduled.append((handler, path, recursive))

        def start(self) -> None:
            lifecycle.append("start")

        def stop(self) -> None:
            lifecycle.append("stop")

        def join(self) -> None:
            lifecycle.append("join")

    calls = 0

    def _cb() -> None:
        nonlocal calls
        calls += 1

    fake_watchdog = types.ModuleType("watchdog")
    fake_observers = types.ModuleType("watchdog.observers")
    fake_events = types.ModuleType("watchdog.events")
    fake_observers.Observer = _FakeObserver  # type: ignore[attr-defined]
    fake_events.FileSystemEventHandler = _BaseHandler  # type: ignore[attr-defined]

    with mock.patch.dict(
        sys.modules,
        {"watchdog": fake_watchdog, "watchdog.observers": fake_observers, "watchdog.events": fake_events},
    ), mock.patch.object(time, "sleep", side_effect=KeyboardInterrupt):
        handled = build_mod._watch_with_watchdog([target], _cb)

    assert handled is True
    assert lifecycle == ["start", "stop", "join"]
    assert len(scheduled) == 1
    handler, watched_dir, recursive = scheduled[0]
    assert watched_dir == str(tmp_path)
    assert recursive is False

    dir_evt = types.SimpleNamespace(is_directory=True)
    file_evt = types.SimpleNamespace(is_directory=False)
    with mock.patch.object(time, "time", side_effect=[10.0, 10.2, 10.6]):
        handler.on_modified(dir_evt)  # type: ignore[attr-defined]
        handler.on_modified(file_evt)  # type: ignore[attr-defined]
        handler.on_modified(file_evt)  # type: ignore[attr-defined]
        handler.on_modified(file_evt)  # type: ignore[attr-defined]
    assert calls == 2


def test_poll_paths_once_and_polling_fallback(tmp_path: Path) -> None:
    present = tmp_path / "app.doql.less"
    present.write_text("v1\n", encoding="utf-8")
    os.utime(present, (1000.0, 1000.0))
    missing = tmp_path / "missing.env"
    mtimes = {str(present): present.stat().st_mtime}

    assert build_mod._poll_paths_once([present, missing], mtimes) is False
    os.utime(present, (1005.0, 1005.0))
    assert build_mod._poll_paths_once([present, missing], mtimes) is True
    assert build_mod._poll_paths_once([present, missing], mtimes) is False

    calls = 0

    def _cb() -> None:
        nonlocal calls
        calls += 1

    sleep_calls = 0

    def _fake_sleep(_sec: float) -> None:
        nonlocal sleep_calls
        sleep_calls += 1
        if sleep_calls == 2:
            os.utime(present, (1010.0, 1010.0))
        elif sleep_calls >= 3:
            raise KeyboardInterrupt

    with mock.patch.object(time, "sleep", side_effect=_fake_sleep):
        try:
            build_mod._watch_with_polling([present, missing], _cb)
        except KeyboardInterrupt:
            pass
    assert calls == 1


def test_watch_files_dispatch_order(tmp_path: Path) -> None:
    p = tmp_path / "app.doql.less"

    def _cb() -> None:
        return None

    real_import = builtins.__import__

    def _deny_watchers(name: str, *args: Any, **kwargs: Any) -> Any:
        if name.startswith(("watchfiles", "watchdog")):
            raise ImportError(name)
        return real_import(name, *args, **kwargs)

    with mock.patch.object(builtins, "__import__", side_effect=_deny_watchers), \
            mock.patch.object(build_mod, "_watch_with_polling") as poll_mock:
        build_mod._watch_files([p], _cb)
    poll_mock.assert_called_once_with([p], _cb)

    with mock.patch.object(build_mod, "_watch_with_watchfiles", return_value=True) as wf_mock, \
            mock.patch.object(build_mod, "_watch_with_watchdog") as wd_mock, \
            mock.patch.object(build_mod, "_watch_with_polling") as poll_mock2:
        build_mod._watch_files([p], _cb)
    wf_mock.assert_called_once_with([p], _cb)
    wd_mock.assert_not_called()
    poll_mock2.assert_not_called()
