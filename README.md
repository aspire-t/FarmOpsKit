# FarmOpsKit

[中文](README.zh-CN.md)

Learning project. The goal is to practice the full loop of **perception → decision → execution → verification → governance**, not to earn in-app rewards.

## Safety boundaries

- Default is read-only (`dry_run: true` in `config/settings.yaml`). Real taps require an explicit `--live` flag in later phases.
- No captcha handling: detection halts the run and hands control back to a human.
- No order / cart / follow / invite / authorization / payment actions.
- Use a throwaway account only. `runs/` and fixture screenshots are gitignored.

This project does not condone violating the terms of service of any app. It exists as an engineering exercise; keep frequency low and stop on any verification prompt.

## Layout

- `config/rules.yaml` — ordered task classification rules; first match wins, unmatched is skipped.
- `config/settings.yaml` — budgets, limits and safety switches.
- `src/farmops/device/` — `DeviceAdapter` protocol plus `uiautomator2` and replay implementations.
- `scripts/record_fixture.py` — records one screen as XML + screenshot + metadata, without tapping anything.

## Install

```bash
python3 -m pip install -e .
python3 -m pip install -e '.[device]'   # only when connecting a real device
python3 -m pip install -e '.[test]'
```

## Usage

```bash
# replay a recorded fixture (no device, no taps)
PYTHONPATH=src python3 -m farmops.cli --fixture fixtures/farm_list --rounds 2

# record a fixture: navigate by hand first, then run (read-only)
python3 scripts/record_fixture.py --name farm_list

# real device, defaults to dry run (no taps)
PYTHONPATH=src python3 -m farmops.cli --serial <serial> --rounds 3

# explicit live mode
PYTHONPATH=src python3 -m farmops.cli --serial <serial> --live --rounds 1
```

## Phases

| Phase | Status | Content |
|---|---|---|
| 0 | done | Skeleton, config, device adapters, read-only fixture recorder |
| 1 | done | Offline parser / scanner / classifier with fixture-based tests |
| 2 | code done | Orchestrator + CLI in replay mode; real-device validation pending |
| 3 | done | One browse executor + numeric-anchor verification |
| 4 | done | Budget, blacklist, safety halt and run reports |
| 5 | code done | Alipay navigator + OCR fallback; entry markers need real-device calibration |
