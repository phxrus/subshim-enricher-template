"""Smoke tests: package imports and entry point declared in built metadata."""

from __future__ import annotations

import importlib.metadata

import pytest


def _distribution_available() -> bool:
    """True when ``subshim-enricher-template`` is installed as a distribution."""
    try:
        importlib.metadata.distribution("subshim-enricher-template")
    except importlib.metadata.PackageNotFoundError:
        return False
    return True


pytestmark = pytest.mark.skipif(
    not _distribution_available(),
    reason=(
        "subshim-enricher-template is not installed; run `uv sync --all-extras` "
        "first so package metadata and entry points are available"
    ),
)


def test_package_imports() -> None:
    """The enricher package can be imported."""
    import subshim_enricher_template

    assert subshim_enricher_template.__version__ == "0.1.0"


def test_entry_point_declared() -> None:
    """The subshim.enrichers entry point is declared in package metadata."""
    dist = importlib.metadata.distribution("subshim-enricher-template")
    example_eps = [
        ep
        for ep in dist.entry_points
        if ep.group == "subshim.enrichers" and ep.name == "example"
    ]
    assert example_eps, f"example entry point missing in {dist.metadata['Name']}"
    assert example_eps[0].value == "subshim_enricher_template.enricher:ExampleEnricher"


def test_plugin_api_extra_declared() -> None:
    """Exactly one subshim-plugin-api-* extra is declared in package metadata."""
    dist = importlib.metadata.distribution("subshim-enricher-template")
    extras = [
        extra
        for extra in (dist.metadata.get_all("Provides-Extra") or [])
        if extra.startswith("subshim-plugin-api-")
    ]
    assert extras == ["subshim-plugin-api-1"]
