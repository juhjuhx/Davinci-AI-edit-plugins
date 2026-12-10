# Architecture and maintenance

![Component boundaries](assets/architecture.svg)

## Ownership

- `smart_aroll.py`: thin stdlib router and prerequisite check; default help, explicit `maw` and `legacy` entry points. No duplicated ASR engine.
- `integrations/maw-bridge/skills/smart-aroll-maw/scripts/bridge.py`: canonical source identity, fixed upstream asset download, job creation, validation, Resolve script install and import receipt. Preserve version 1.13.0 upstream coordinate.
- MAW owns speech recognition, text review, gaps and semantic decisions. It runs in a separate process. Bridge keeps the source reference and time ranges; it does not parse or validate the MOSP data itself.
- Resolve owns timeline, media management, audio, colour and final render. `ImportTimelineFromFile` success is not evidence that the timeline is correct. Subtitle placement is manual.
- `core/`, `api/`, `workers/`, `ui/`: v4 compatibility route. Keep `core.__version__` at 4.0.0 and do not silently change the legacy JSON schema.
- GPT plugin is a separate private workflow surface. The public repository holds the reusable bridge, not private account credentials or runtime access.

## Branch and release strategy

`main` is the reviewed default branch. `maw-bridge-v0.1.0` preserves the original integration checkpoint. `release/v5.0.0-beta.1` is the isolated preview candidate and its prerelease target; future features use short `feat/*` or `fix/*` branches and pull requests. Release candidates are immutable by tag once published; fixes increment the beta suffix. CI must pass before publishing; real-workstation acceptance gates stable v5.0.0. No force pushes, no auto-format commits, no fake test evidence. Revert a failed feature PR or use existing v4 checkout, without rewriting history.

## Distribution

Slim bridge ZIP includes Python entry, canonical bridge skill, docs, license, test sources and original SVG artwork. No cached models, private credentials, original media, MAW/Resolve binaries or duplicated v4 build folders. Full repository source remains available for legacy users. Release checksums are SHA256 over the ZIP. Build using `python scripts/package_preview.py` from the repository. CI runs bridge/launcher/packaging checks on Linux, Windows and macOS and legacy smoke tests separately on Windows. Desktop UI and runtime checks remain external acceptance gates.

## Known evidence gaps

Resolve SDK/UI, real MAW local models, BRAW, multi-source, proxy relink, subtitle sync and acceleration not verified here. Do not mark them supported without recorded actual runtime receipt. No data transfer to external ASR without explicit opt-in; configure MAW LLM provider separately. Source SHA256 protects identity; it cannot validate meaning or actual media decoding.
