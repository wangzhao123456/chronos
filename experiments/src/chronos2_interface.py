#!/usr/bin/env python3
from __future__ import annotations
import json, subprocess
from pathlib import Path

class Chronos2Runner:
    """Thin adapter around external Chronos-2 training/inference scripts."""

    def __init__(self, python_bin='python'):
        self.python_bin = python_bin

    def finetune(self, train_csv: str, val_csv: str, output_dir: str, script: str, extra_args: list[str] | None = None):
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        cmd=[self.python_bin, script, '--train_csv', train_csv, '--val_csv', val_csv, '--output_dir', output_dir]
        if extra_args:
            cmd.extend(extra_args)
        return subprocess.run(cmd, check=True)

    def predict(self, model_dir: str, test_csv: str, output_csv: str, script: str, extra_args: list[str] | None = None):
        cmd=[self.python_bin, script, '--model_dir', model_dir, '--test_csv', test_csv, '--output_csv', output_csv]
        if extra_args:
            cmd.extend(extra_args)
        return subprocess.run(cmd, check=True)
