#!/usr/bin/env python3
"""Zip plugin/ exactly as it is -> dist/cdi-audit-<version>.zip"""
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def build(out: Path = ROOT / "dist") -> Path:
    version = json.loads((ROOT / "plugin/.claude-plugin/plugin.json").read_text())["version"]
    stage = out / "cdi-audit"
    shutil.rmtree(stage, ignore_errors=True)
    shutil.copytree(ROOT / "plugin", stage, ignore=shutil.ignore_patterns("__pycache__"))
    return Path(shutil.make_archive(str(out / f"cdi-audit-{version}"), "zip", out, "cdi-audit"))


if __name__ == "__main__":
    print(build())
