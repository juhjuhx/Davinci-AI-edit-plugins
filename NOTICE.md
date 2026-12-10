# Licensing and third-party notices

Smart A-Roll, copyright (C) 2025–2026 juhjuhx and contributors, is distributed under GNU GPL version 3 or (at your option) any later version (`GPL-3.0-or-later`). The full, unmodified GPL v3 text is in [LICENSE](LICENSE). Original v4.0 notices remain in Git history. This program is provided without warranty.

The MAW bridge invokes [Moyf/moys-asr-workflow](https://github.com/Moyf/moys-asr-workflow) as a separate process and exchanges local files. MAW v1.13.0 is `AGPL-3.0-only`; obtain its source and license from the [upstream release](https://github.com/Moyf/moys-asr-workflow/releases/tag/v1.13.0). MAW is not relicensed or bundled in Smart A-Roll's ZIP. Its downloader fetches the upstream release directly and checks the published SHA256 digest. Future redistribution or combined derivative work requires separate GPL/AGPL compliance review.

DaVinci Resolve is proprietary software from Blackmagic Design. No Resolve binaries or SDK are shipped; users supply their licensed installation. Product names identify interoperability, not affiliation. Model weights, FFmpeg and other dependencies have their own terms; none ship in the MAW bridge distribution. Legacy optional dependencies are installed separately: faster-whisper, Flask, librosa, NumPy, pydub, edge-tts, and llama-cpp-python. Review their upstream licenses and model terms before redistribution. Network-dependent TTS, downloads and cloud ASR/LLM are not guaranteed offline.

Original vector diagrams in `docs/assets/` are part of this project's GPL-3.0-or-later source distribution. They depict workflow and architecture, not screenshots or endorsement by upstream projects.
