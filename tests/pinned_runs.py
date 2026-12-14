"""Archived runs pinned by id for the tests that replay real runs (14 Dec 2026).

A test that replays real archived runs names the runs it needs here, by snapshot id (the folder name under
football_output_v2/performance/snapshots), and never reads "the latest" run, prediction or weekly output: those change
with every forecast run, so a test reading them passes or fails with whatever the last run happened to contain (a
UCL-only run, a run made under a new research view). Snapshots are committed and never pruned, so the pinned runs are
in every full checkout, CI's included.

A missing pinned run skips the test locally (a pruned or partial checkout) and fails it on CI (CI=true), so a run
removed by mistake can never turn a replay into a silent skip there.
"""
from __future__ import annotations

import os
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
OUTPUT = REPO / 'football_output_v2'
SNAPSHOTS = OUTPUT / 'performance' / 'snapshots'
REQUIRED = ('selection_summary.json', 'predictions.csv')


def on_ci() -> bool:
    return os.environ.get('CI', '').strip().lower() == 'true'


def missing(message: str):
    """Skip locally; fail on CI."""
    if on_ci():
        raise AssertionError(f'{message} (CI=true: a pinned run must be in the checkout)')
    raise unittest.SkipTest(message)


def snapshot(name: str, *files: str) -> Path:
    """The pinned archived run's folder, with its summary, predictions and any other ``files`` it needs."""
    folder = SNAPSHOTS / name
    absent = [f for f in (REQUIRED + files) if not (folder / f).exists()]
    if absent:
        missing(f'pinned archived run {name} is not in this checkout ({", ".join(absent)} missing)')
    return folder


def snapshots(*names: str) -> list[Path]:
    return [snapshot(name) for name in names]


def fixture(path: Path) -> Path:
    """A frozen copy a test pins in place of a live output (skip locally, fail on CI when absent)."""
    if not Path(path).exists():
        missing(f'pinned fixture {Path(path).name} is not in this checkout')
    return Path(path)
