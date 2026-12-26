"""Example metadata-only enricher for subshim.

Copy this package and rename it to start a new community enricher. The example
derives ``mood`` and ``genre`` labels from a small local keyword table applied
to the track's existing metadata. It reads no audio files, makes no network
calls, and uses no credentials.
"""

from __future__ import annotations

from typing import ClassVar

from subshim.core.enricher import AudioSource, EnricherProvider, MetadataPatch
from subshim.core.models import Track
from subshim.core.provider import ProviderFeature

_MOOD_KEYWORDS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("calm", ("lullaby", "sleep", "calm", "rain")),
    ("energetic", ("dance", "party", "remix", "beat")),
)

_GENRE_KEYWORDS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("Electronic", ("synth", "electronic", "techno", "house")),
    ("Jazz", ("jazz", "swing", "bebop")),
)


def _match_label(
    text: str, table: tuple[tuple[str, tuple[str, ...]], ...]
) -> str | None:
    for label, keywords in table:
        if any(keyword in text for keyword in keywords):
            return label
    return None


class ExampleEnricher(EnricherProvider):
    """Metadata-only enricher that labels a track from its own metadata."""

    id: ClassVar[str] = "example"
    name: ClassVar[str] = "Example Enricher"
    capabilities: ClassVar[frozenset[ProviderFeature]] = frozenset(
        {ProviderFeature.MOOD, ProviderFeature.GENRE}
    )
    priority: ClassVar[int] = 100
    requires_audio: ClassVar[bool] = False

    def __init__(self) -> None:
        self._closed = False

    async def enrich(
        self,
        track: Track,
        *,
        audio: AudioSource | None = None,
    ) -> MetadataPatch:
        """Return mood/genre labels inferred from the track metadata.

        Tracks that match no keyword get an empty patch. ``track`` is never
        mutated and ``audio`` is ignored because this enricher is
        metadata-only.
        """
        del audio
        text = " ".join(
            part.lower()
            for part in (track.title, track.artist, track.album or "")
            if part
        )
        mood = _match_label(text, _MOOD_KEYWORDS)
        genre = _match_label(text, _GENRE_KEYWORDS)
        return MetadataPatch(mood=mood, genre=genre)

    async def close(self) -> None:
        """Release resources; safe to call more than once."""
        self._closed = True
