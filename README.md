<p align="center"><img src="docs/assets/hero.svg" alt="Smart A-Roll 5 — review speech, cut with confidence" width="100%"></p>

# Smart A-Roll 5

**Local-first talking-head rough cuts for DaVinci Resolve.** A single entry point for MAW-assisted transcription and semantic cleanup, reviewed timeline exchange, and the existing v4 editor when needed.

[繁體中文使用手冊](docs/README.zh-TW.md) · [Downloads](https://github.com/juhjuhx/Davinci-AI-edit-plugins/releases) · [Architecture](docs/ARCHITECTURE.md) · [Licensing](NOTICE.md)

> **5.0.0-beta.1 — preview.** The bridge and launcher have automated tests; real MAW + Resolve import, frame accuracy, BRAW/proxy relinking and GPU acceleration are not certified. Existing v4 remains available. This is a source-based distribution, not a native Resolve OFX or an embedded MAW editor.

## What changes

| Task | MAW workflow (recommended) | Legacy v4 |
| --- | --- | --- |
| Transcribe | Upstream local ASR; FireRed CPU baseline | faster-whisper + rules |
| Review | MAW waveform, transcript, AI cleanup and gap editing | Existing Web UI and rules |
| Handoff | Reviewed OTIO + SRT, new timeline | EDL/SRT/markers and rendered export |
| Media safety | Source SHA256, path and interval checks, import receipt | Existing behavior |
| Installation | Python stdlib bridge + separate MAW/Resolve | Separate Python dependencies |

![Workflow: record, transcribe, review, validate, import](docs/assets/workflow.svg)

## Get started

Download `Smart-A-Roll-5.0.0-beta.1-maw-bridge.zip` from Releases when published, or use the repository's preview branch. The ZIP contains the bridge, launcher, documentation and tests; it does not bundle MAW, Resolve, ASR models or the legacy Web UI.

```sh
python3 smart_aroll.py doctor
python3 smart_aroll.py maw download
python3 smart_aroll.py maw install --maw "$HOME/.smart-aroll-maw/upstream/MAW-Linux-x86_64-v1.13.0.AppImage"
python3 smart_aroll.py maw launch
```

On Windows use `py -3` or `python` in PowerShell. Windows x64 and Apple Silicon macOS download a ZIP; extract the upstream archive and use its actual executable path with `--maw`. On macOS an `.app` works for GUI launch; CLI requires the executable. Linux AppImage may need FUSE and desktop runtime libraries. Use Python 3.10+ with Tkinter accessible to Resolve for the script menu. MAW source local ASR requires its own Python 3.11+ environment. Run `doctor` before installing. After setup, double-click `launch.bat` on Windows or run `sh launch.sh` on Linux/macOS.

### The edit

1. Open a disposable Resolve project and select one source clip. Launch `Workspace → Scripts → Smart A-Roll MAW`, then choose **Yes** to create a job and launch MAW. Select the original source in MAW.
2. Use MAW's local ASR (FireRed CPU is the baseline), review AI cleanup and silence cuts. Save the MOSP project in the job directory. Keep numbers, model names, negations and intentional emphasis.
3. Export the **remove-gaps** OTIO and matching compressed SRT from the same saved project; disable stickers/overlay tracks for this preview.
4. In Resolve run the script again, choose **No**, select the job and export files, and confirm creation of a new timeline. Import the saved SRT manually and align it with the new timeline start. Check picture, audio, relink and frame rate before continuing.

The bridge does not overwrite source media or the old timeline. A pending import receipt blocks automatic retries until you reconcile the result. The source hash may take time on large footage. MAW AI cleanup is performed in MAW; this bridge does not emulate its editor or silently send material to cloud APIs.

![Review boundary and source media preservation](docs/assets/architecture.svg)

### CLI and fallback

```sh
python3 smart_aroll.py maw new /path/to/source.mp4
python3 smart_aroll.py maw validate /path/to/job /path/to/cut.otio /path/to/cut.srt
python3 smart_aroll.py maw --help
```

For the original editor, use a full repository checkout and install `requirements.txt` in a separate virtual environment, then `python smart_aroll.py legacy`. The preview `launch.bat` opens configured MAW and never kills a listener. Do not expose the legacy local server publicly. See [v4 documentation](docs/LEGACY.md).

## Requirements and compatibility

| Platform | Candidate MAW asset | Status |
| --- | --- | --- |
| Linux x86_64 | AppImage | Python tests; desktop QA pending |
| Windows x64 | ZIP | Python tests via CI configuration; desktop QA pending |
| macOS arm64 | ZIP | Python tests via CI configuration; desktop QA pending |
| Other architectures | Manual upstream install | Not validated |

The bridge needs no third-party Python package. MAW and Resolve must be installed separately; models must be prepared before offline operation. CPU is the supported baseline plan. Intel Arc acceleration, NVIDIA CUDA and macOS MPS depend on upstream backend/model support; no benchmark or acceleration guarantee. MAW uses 60 Hz OTIO rational time; actual 23.976/25/29.97/60 fps import accuracy requires real testing.

## Engineering and release policy

```text
smart_aroll.py                    unified CLI
integrations/maw-bridge/          canonical bridge + workflow skill
  skills/smart-aroll-maw/scripts/bridge.py
core/ api/ ui/ workers/            v4 compatibility engine
scripts/package_preview.py         reproducible slim ZIP + SHA256
tests_v5/                        launcher / package tests
.github/workflows/ci.yml          read-only tests and release candidate build
```

See [architecture and branch policy](docs/ARCHITECTURE.md), [real workstation acceptance](integrations/maw-bridge/skills/smart-aroll-maw/references/ACCEPTANCE.md), [release notes](docs/RELEASE_NOTES.md) and [changelog](CHANGELOG.md). All artwork is original vector documentation, not a screenshot of a running application. GPL-3.0-or-later applies to this repository; MAW retains its separate AGPL-3.0-only license. [Full notices](NOTICE.md).
