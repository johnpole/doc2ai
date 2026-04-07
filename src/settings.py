"""Runtime conversion settings shared across converters."""

from __future__ import annotations

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class RuntimeSettings:
    include_analysis: bool = True
    max_pages: int | None = None
    max_rows: int | None = None
    chunk_size: int | None = None


_CURRENT_SETTINGS = RuntimeSettings()


def get_runtime_settings() -> RuntimeSettings:
    return _CURRENT_SETTINGS


def set_runtime_settings(settings: RuntimeSettings) -> None:
    global _CURRENT_SETTINGS
    _CURRENT_SETTINGS = settings


def reset_runtime_settings() -> None:
    set_runtime_settings(RuntimeSettings())


def update_runtime_settings(**changes) -> RuntimeSettings:
    settings = replace(_CURRENT_SETTINGS, **changes)
    set_runtime_settings(settings)
    return settings
