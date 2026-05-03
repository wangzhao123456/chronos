#!/usr/bin/env python3
from __future__ import annotations
import argparse, csv, itertools, json, subprocess, tempfile
from pathlib import Path


def run(cmd):
    subprocess.run(cmd, check=True)


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--data_path', required=True)
    ap.add_argument('--output_csv', required=True)
    args=ap.parse_args()

    cooldowns=[1,2,3,4,5]
    targets=[0.55,0.6,0.65]
    p90_factors=[1.05,1.10,1.15,1.20]

    rows=[]
    for cd,tg,p90 in itertools.product(cooldowns,targets,p90_factors):
        with tempfile.TemporaryDirectory() as d:
            cfg=Path(d)/'cfg.json'
            out=Path(d)/'out.csv'
            cfg.write_text(json.dumps({
                'data_path': args.data_path,
                'qps_col': 'qps',
                'policies':[
                    {'name':'chronos_scaler','target':tg,'cooldown':cd,'p90_factor':p90,'p50_factor':0.95}
                ],
                'output_csv': str(out)
            }))
            run(['python','experiments/src/run_autoscaling_replay.py','--config',str(cfg)])
            r=list(csv.DictReader(open(out,encoding='utf-8')))[0]
            r['cooldown']=cd; r['target']=tg; r['p90_factor']=p90
            rows.append(r)

    rows.sort(key=lambda x: (float(x['P95 Latency']), float(x['Error Rate']), int(float(x['Scaling Times']))))
    Path(args.output_csv).parent.mkdir(parents=True, exist_ok=True)
    with open(args.output_csv,'w',newline='',encoding='utf-8') as f:
        fields=['policy','cooldown','target','p90_factor','Avg Latency','P95 Latency','Error Rate','Avg Replicas','Scaling Times']
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
    print(f'Wrote {args.output_csv}. Best config: {rows[0] if rows else {}}')

if __name__=='__main__':
    main()
