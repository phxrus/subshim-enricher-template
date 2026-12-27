# subshim-enricher-template

Template scaffold for a community [subshim](https://github.com/phxrus/subshim)
metadata enricher. Copy this repository, rename the package, and replace the
example with calls to your metadata source.

The example enricher is **metadata-only and offline**: it derives `mood` and
`genre` labels from a small local keyword table applied to the track's own
metadata. It reads no audio files, makes no network calls, uses no credentials,
and adds no runtime dependencies beyond `subshim`. It is a working example of
the `EnricherProvider` contract, not a real metadata service.

## What's in this template

| File | Purpose |
|------|---------|
| `pyproject.toml` | setuptools backend, `src/` layout, `subshim>=1.2.0` dependency, `subshim.enrichers` entry point, `subshim-plugin-api-1` extra |
| `src/subshim_enricher_template/__init__.py` | Package marker with `__version__` |
| `src/subshim_enricher_template/enricher.py` | `ExampleEnricher` (`EnricherProvider` subclass) returning a `MetadataPatch` |
| `tests/` | Entry-point/metadata smoke tests and behavioural tests for the example enricher |
| `.github/workflows/ci.yml` | CI: ruff check, ruff format --check, mypy, pytest, `pytest --conformance`, build + twine check, clean-venv install of the built wheel with `subshim[testkit]` from PyPI and conformance + `subshim plugins list` |

## What "working" means here

`ExampleEnricher` declares `ProviderFeature.MOOD` and `ProviderFeature.GENRE`
(both are enricher features from `ENRICHER_FEATURES`), `priority = 100`,
`requires_audio = False`, and implements:

- `enrich(track, *, audio=None) -> MetadataPatch` — matches lowercase keywords
  from `track.title`, `track.artist`, and `track.album` against a small table:
  `mood` is `calm` (`lullaby`, `sleep`, `calm`, `rain`) or `energetic`
  (`dance`, `party`, `remix`, `beat`); `genre` is `Electronic` (`synth`,
  `electronic`, `techno`, `house`) or `Jazz` (`jazz`, `swing`, `bebop`). A
  track matching no keyword gets an empty `MetadataPatch` (fields stay `None`).
  The track is never mutated and `audio` is ignored.
- `close()` — optional cleanup hook; safe to call more than once.

Discoverable capabilities are a `frozenset` class attribute; the entry point is
`example = "subshim_enricher_template.enricher:ExampleEnricher"` in the
`subshim.enrichers` group.

## How to copy and rename the template

```bash
git clone https://github.com/phxrus/subshim-enricher-template.git my-enricher
cd my-enricher
```

Then:

1. Rename `src/subshim_enricher_template/` to `src/subshim_enricher_<name>/`
   and rename the class in `enricher.py`.
2. Update `name`, `version`, and the `[project.entry-points."subshim.enrichers"]`
   target in `pyproject.toml`, plus `__version__` in `__init__.py`.
3. Set a unique `id` and human-readable `name` on the class; `id` is the config
   key under `enrichment.enrichers.<id>` and the provenance key in the stored
   enrichment patch.
4. Declare only the capabilities you honestly supply in `capabilities`
   (a subset of `ProviderFeature.ACOUSTID`, `BPM`, `MOOD`, `GENRE`), and return
   only the matching fields in `MetadataPatch`. Set `requires_audio = True` if
   you read the supplied `AudioSource`; metadata-only enrichers keep it `False`.
5. Update `tests/` imports and assertions for your enricher.
6. Keep the `subshim-plugin-api-1` extra in packaging metadata. Discovery reads
   `Provides-Extra` before importing your code; a missing, duplicate, or
   mismatched extra skips the enricher without importing it. If core's
   `PLUGIN_API_VERSION` changes, bump the extra name accordingly.

The template package `subshim-enricher-template` is not published on PyPI.
After you rename it, publish your own distribution to PyPI or another package
index; `subshim plugins sync` installs that renamed package, not this scaffold.

The full enricher authoring guide is authoritative:
https://github.com/phxrus/subshim/blob/main/docs/plugin-api/enricher.md
(see also
[ADR-0025](https://github.com/phxrus/subshim/blob/main/docs/adr/0025-enricher-plugin-type.md)).

## Install for development

`subshim` is on PyPI. Install it with the testkit extra, then this package in
editable mode:

```bash
pip install "subshim[testkit]>=1.2.0"
pip install -e ".[testkit]"
```

or with uv:

```bash
uv sync --all-extras
```

## Run the tests locally

```bash
uv sync --all-extras
uv run pytest -q -o addopts=''
```

Run the conformance suite with:

```bash
pytest --conformance -v -o addopts=''
```

The suite discovers every installed `subshim.enrichers` entry point. Enricher
conformance cases ship in `subshim[testkit]` 1.6.0+ (A1): `EnricherProvider`
subclass, non-empty `id`/`name`, int `priority`, bool `requires_audio`,
capability subset and mapped methods, `enrich` returning `MetadataPatch`,
`requires_audio` skip without audio, and optional idempotent `close()`. On
older 1.5.x releases the testkit runs provider conformance only; because this
template installs no provider, those cases are skipped and the run still
passes. CI installs `subshim[testkit]` from PyPI, so after the 1.6.0 release
the same workflow exercises the enricher cases without a template change.

## What CI checks

CI (`.github/workflows/ci.yml`) runs, on every push and PR, in a single `check`
job:

- `uv sync --all-extras` — sync dependencies (installs `subshim[testkit]` from PyPI so conformance can run)
- `uv run ruff check .`
- `uv run ruff format --check .`
- `uv run mypy .`
- `uv run pytest -q -o addopts=''` — template unit tests
- `uv run pytest --conformance -v -o addopts=''` — testkit conformance suite (discovers the example enricher entry point)
- `uv run python -m build --outdir dist/` — build sdist + wheel
- `uv run twine check dist/*`
- Install the built wheel into a clean venv with `subshim[testkit]` from PyPI, run
  `pytest --conformance -v -o addopts=''` from an empty directory, and run
  `subshim plugins list` — proves discovery from an installed distribution, not
  from an editable checkout

All actions are pinned (`actions/checkout@v4`, `astral-sh/setup-uv@v5`) and no
secrets are used.

## Configure in subshim

The example enricher id is `example` (after copying and renaming the template,
use your own id and replace `example`/`EXAMPLE` in the snippets below). Enable
enrichment globally and (optionally) tune the enricher in `config.yaml`:

```yaml
enrichment:
  enabled: true
  enrichers:
    example:
      enabled: true
      priority: 100   # optional override; lower wins, default 100
```

or via environment variables:

```shell
SUBSHIM_ENRICHMENT__ENABLED=true
SUBSHIM_ENRICHMENT__ENRICHERS__EXAMPLE__ENABLED=true
```

Confirm registration:

```bash
subshim plugins list
```

The `Enrichers` table lists the entry point, package version, plugin API
declared/expected (`1 / 1`), status `loaded` (or `failed`/`skipped` with a
reason), capabilities, priority, and enabled flag. Run one enrichment pass for
an indexed track with `subshim enrich <track-id>` (honours
`enrichment.enabled` and per-enricher settings).

## Install via `subshim plugins sync` and `/plugins`

Plugin **installation** is driven by a separate manifest, `/config/plugins.yaml`
(not `config.yaml`). Once you have copied, renamed, and published your own
enricher package to PyPI or a package index, pin the exact `name==version` in
the manifest. The template itself is not published on PyPI; the name below is
a placeholder:

```yaml
plugins:
  - your-enricher==1.0.0
```

Then fill the plugin target:

```bash
subshim plugins sync --manifest /config/plugins.yaml --target /plugins
```

- `--target` defaults to `SUBSHIM_PLUGINS_DIR`.
- Only exact `name==version` pins are accepted. Unpinned names, version ranges
  (`>=`, `~=`, `==1.2.*`), extras, markers, direct URLs (including git URLs),
  duplicate names, unknown top-level keys, and entries naming core `subshim`
  are rejected and leave the target untouched. Publish a release artifact and
  pin that version — never pin a VCS revision.
- Sync is idempotent and offline when the manifest and installed state already
  match, checks the plugin's `Requires-Dist` against core, never installs
  `subshim` into the target, and stages/rolls back on failure.
- Enrichers are installed and discovered through the same manifest and
  mechanism as providers.

In the Docker setup the plugin directory is the mounted volume `/plugins` and
core sets `SUBSHIM_PLUGINS_DIR=/plugins` (baked into the image). Before
discovery, `SUBSHIM_PLUGINS_DIR` is appended to the end of `sys.path` for both
`subshim.providers` and `subshim.enrichers`, so an enricher installed into
`/plugins` registers its `subshim.enrichers` entry point exactly like one
installed into site-packages. For example, in `docker-compose.yml`:

```yaml
volumes:
  - ./plugins:/plugins
  - ./config:/config:ro
```

Fill `/plugins` with `docker compose run --rm --entrypoint subshim subshim
plugins sync --manifest /config/plugins.yaml`. Discovery runs once at startup:
after syncing or editing a pin, restart the container. No image rebuild is
needed. `subshim plugins list` remains the status check (it honours
`SUBSHIM_PLUGINS_DIR` too).

Outside Docker (or for local development), install with pip instead:

```bash
pip install "subshim[testkit]>=1.2.0"
pip install -e ".[testkit]"
```

## Disable or uninstall

- **Disable without uninstalling**: set `enrichment.enabled: false` (master
  switch) or `enrichment.enrichers.<id>.enabled: false` for your enricher id
  (for the scaffold example: `enrichment.enrichers.example.enabled: false` or
  `SUBSHIM_ENRICHMENT__ENRICHERS__EXAMPLE__ENABLED=false`) and restart the
  container. `subshim plugins list` then shows `enabled=false`.
- **Uninstall from `/plugins`**: remove your package pin (for example
  `your-enricher==1.0.0`) from `/config/plugins.yaml`, run
  `subshim plugins sync --manifest /config/plugins.yaml --target /plugins`
  again (the removed manifest-managed distribution is deleted), and restart
  the container.
- **Uninstall from a local environment**: `pip uninstall your-enricher`, using
  your renamed distribution name from `pyproject.toml` (the scaffold's
  metadata name is `subshim-enricher-template`, version `0.1.0`).

## License

MIT — see [LICENSE](LICENSE). The template follows the subshim project
convention (`license = {text = "MIT"}` in package metadata).
