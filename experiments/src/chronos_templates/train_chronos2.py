#!/usr/bin/env python3
"""Runnable baseline trainer with simple autoregressive feature stats.
Stores per-series last value and moving-average windows used by inference.
"""
import argparse, csv, json, pathlib
from collections import defaultdict


def moving_avg(vals, w):
    if not vals:
        return 0.0
    tail = vals[-w:] if len(vals) >= w else vals
    return sum(tail)/len(tail)

if __name__ == '__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--train_csv', required=True)
    ap.add_argument('--val_csv', required=True)
    ap.add_argument('--output_dir', required=True)
    args=ap.parse_args()

    by_series=defaultdict(list)
    with open(args.train_csv, encoding='utf-8') as f:
        for r in csv.DictReader(f):
            if r.get('split') != 'train':
                continue
            by_series[r['series_id']].append(float(r.get('target', 0.0)))

    stats={}
    for sid, vals in by_series.items():
        if not vals:
            continue
        stats[sid]={
            'last': vals[-1],
            'ma3': moving_avg(vals, 3),
            'ma8': moving_avg(vals, 8),
            'mean': sum(vals)/len(vals)
        }

    out=pathlib.Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out/'model_stats.json').write_text(json.dumps({'series_stats':stats}, indent=2), encoding='utf-8')
    print(json.dumps({'status':'ok','series':len(stats),'output_dir':str(out)}))
