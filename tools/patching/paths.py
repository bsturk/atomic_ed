"""Shared locations for patch sources and the original D-Day executable."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PATCHES = ROOT / 'game/orig/waw/patches'


def original_executable():
    source = ROOT / 'game/orig/waw/dday/orig/INVADE.EXE'
    if not source.is_file():
        source = ROOT / 'game/orig/waw/dday/INVADE.EXE'
    return source
