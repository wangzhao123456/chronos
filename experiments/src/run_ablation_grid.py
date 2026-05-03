#!/usr/bin/env python3
from __future__ import annotations
import argparse, csv
from common import load_config, write_csv


def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--config',required=True); args=ap.parse_args()
    cfg=load_config(args.config)
    rows=[]
    for item in cfg['runs']:
        # each run points to a produced metrics csv with a selected objective column
        metric_csv=item['metric_csv']; objective=item.get('objective','MAE')
        with open(metric_csv, encoding='utf-8') as f:
            r=list(csv.DictReader(f))
        best=min(r, key=lambda x: float(x[objective]))
        rows.append({
            'name': item['name'],
            'finetune': item['finetune'],
            'inputs': item['inputs'],
            'policy': item['policy'],
            objective: best[objective],
            'best_model': best.get('model','n/a')
        })
    fieldnames=list(rows[0].keys()) if rows else ['name']
    write_csv(cfg['output_csv'], fieldnames, rows)
    print(f"Wrote {cfg['output_csv']}")

if __name__=='__main__':
    main()
