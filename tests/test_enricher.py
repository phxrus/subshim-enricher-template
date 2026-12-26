"""Unit tests for the example enricher's contract and behaviour."""

from __future__ import annotations

import pytest

from subshim.core.enricher import ENRICHER_FEATURES, EnricherProvider, MetadataPatch
from subshim.core.models import Track
from subshim_enricher_template.enricher import ExampleEnricher


def _track(
    *,
    title: str = "Untitled",
    artist: str = "Unknown Artist",
    album: str | None = None,
) -> Track:
    return Track(
        id="example:track-1",
        provider="example",
        title=title,
        artist=artist,
        album=album,
    )


def test_enricher_declares_contract_attributes() -> None:
    assert issubclass(ExampleEnricher, EnricherProvider)
    assert isinstance(ExampleEnricher.id, str) and ExampleEnricher.id.strip()
    assert isinstance(ExampleEnricher.name, str) and ExampleEnricher.name.strip()
    assert isinstance(ExampleEnricher.priority, int)
    assert not isinstance(ExampleEnricher.priority, bool)
    assert ExampleEnricher.requires_audio is False
    assert isinstance(ExampleEnricher.capabilities, frozenset)
    assert ExampleEnricher.capabilities
    assert ExampleEnricher.capabilities <= ENRICHER_FEATURES


@pytest.mark.asyncio
async def test_enrich_returns_patch_for_matching_mood_and_genre() -> None:
    enricher = ExampleEnricher()
    track = _track(title="Rainy Lullaby", artist="Synth Quartet")
    patch = await enricher.enrich(track, audio=None)
    assert isinstance(patch, MetadataPatch)
    assert patch.mood == "calm"
    assert patch.genre == "Electronic"


@pytest.mark.asyncio
async def test_enrich_matches_artist_metadata() -> None:
    enricher = ExampleEnricher()
    patch = await enricher.enrich(_track(artist="Jazz Bebop Trio"), audio=None)
    assert isinstance(patch, MetadataPatch)
    assert patch.genre == "Jazz"


@pytest.mark.asyncio
async def test_enrich_returns_empty_patch_for_unmatched_track() -> None:
    enricher = ExampleEnricher()
    patch = await enricher.enrich(_track(title="Untitled"), audio=None)
    assert isinstance(patch, MetadataPatch)
    assert patch.mood is None
    assert patch.genre is None


@pytest.mark.asyncio
async def test_enrich_does_not_mutate_track() -> None:
    enricher = ExampleEnricher()
    track = _track(title="Dance Beat", artist="House Collective", album="Party")
    before = track.model_dump()
    await enricher.enrich(track, audio=None)
    assert track.model_dump() == before


@pytest.mark.asyncio
async def test_close_is_optional_and_idempotent() -> None:
    enricher = ExampleEnricher()
    await enricher.close()
    await enricher.close()
