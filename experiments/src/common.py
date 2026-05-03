#!/usr/bin/env python3
from __future__ import annotations
import json
from pathlib import Path


def load_config(path: str) -> dict:
    p = Path(path)
    text = p.read_text(encoding='utf-8')
    if p.suffix.lower() == '.json':
        return json.loads(text)
    if p.suffix.lower() in {'.yaml', '.yml'}:
        try:
            import yaml  # type: ignore
        except Exception as e:
            raise RuntimeError('YAML config requires PyYAML; install or use JSON config.') from e
        return yaml.safe_load(text)
    raise ValueError(f'Unsupported config extension: {p.suffix}')


def ensure_parent(path: str):
    Path(path).parent.mkdir(parents=True, exist_ok=True)


def write_csv(path: str, fieldnames: list[str], rows: list[dict]):
    import csv
    ensure_parent(path)
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)
