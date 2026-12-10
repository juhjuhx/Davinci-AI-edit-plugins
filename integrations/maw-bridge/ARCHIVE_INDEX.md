# Smart A-Roll MAW Bridge 0.1.0 — archive index

- Upstream: [MAW v1.13.0](https://github.com/Moyf/moys-asr-workflow/releases/tag/v1.13.0).
- Base of existing Smart A-Roll: `55e47fd2950df69190e2d9ced133342453a25446`.
- Source archive: `Smart-A-Roll-MAW-0.1.0.zip`, SHA256 `3b34a84bf48bd27ef9f6dc5a269e753f1253f8c56db75e21f60a2573dee1f29a`. Ten source files retained unpacked; public manifest author metadata sanitized, ZIP container metadata not versioned.
- [Installation and workflow](skills/smart-aroll-maw/references/README.md), [acceptance gates](skills/smart-aroll-maw/references/ACCEPTANCE.md), [original test receipt](skills/smart-aroll-maw/references/TEST_RECEIPT.txt), [bridge](skills/smart-aroll-maw/scripts/bridge.py), [tests](skills/smart-aroll-maw/tests/test_bridge.py).
- Re-run on 2026-12-10: `python -m unittest discover -s tests -v` from `skills/smart-aroll-maw`: 14 tests, 0 failures (sandbox, Resolve API mocked). Real MAW/Resolve/Arc hardware integration not executed; not production-ready.
- Preserve existing v4.0; isolated source archive, no upstream binaries, model weights, user media, credentials or private account metadata. Bundled STATE.json is a historical receipt predating this Git import.
- Next: execute actual workstation acceptance checklist. No merge or release implied.
