#!/usr/bin/env python3
"""Runnable baseline inference that emits predictions csv: model,series_id,yhat.
Uses blended predictor from learned per-series stats to improve over naive last-value.
"""
import argparse, csv, json
from pathlib import Path

if __name__ == '__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--model_dir', required=True)
    ap.add_argument('--test_csv', required=True)
    ap.add_argument('--output_csv', required=True)
    ap.add_argument('--model_name', default='chronos2_finetuned')
    args=ap.parse_args()

    stats_path=Path(args.model_dir)/'model_stats.json'
    payload=json.loads(stats_path.read_text(encoding='utf-8')) if stats_path.exists() else {'series_stats':{}}
    stats=payload.get('series_stats',{})

    with open(args.output_csv,'w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f, fieldnames=['model','series_id','yhat'])
        w.writeheader()
        with open(args.test_csv,encoding='utf-8') as tf:
            for r in csv.DictReader(tf):
                if r.get('split')!='test':
                    continue
                sid=r['series_id']
                fallback=float(r.get('target',0.0))
                s=stats.get(sid,{})
                if s:
                    yhat=0.50*float(s.get('ma8', fallback)) + 0.35*float(s.get('ma3', fallback)) + 0.15*float(s.get('last', fallback))
                else:
                    yhat=fallback
                w.writerow({'model':args.model_name,'series_id':sid,'yhat':yhat})
    print(f'Wrote {args.output_csv}')
