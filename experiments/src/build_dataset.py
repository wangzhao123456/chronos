#!/usr/bin/env python3
from __future__ import annotations
import argparse, csv, math, random, datetime
from pathlib import Path
from real_data_parsers import parse_bytedance_cloudtimeseries, parse_worldcup98, parse_alibaba_cluster_trace, parse_azure_vm


def build_synthetic(out_csv: str, seed=42, n=3000):
    random.seed(seed)
    out=Path(out_csv); out.parent.mkdir(parents=True, exist_ok=True)
    start=datetime.datetime(2024,1,1,0,0,0)
    with open(out,'w',newline='',encoding='utf-8') as f:
        w=csv.writer(f)
        w.writerow(['timestamp','series_id','target','cpu','mem','qps','latency','replicas','hour','weekday','is_holiday','split'])
        for t in range(n):
            ts=start+datetime.timedelta(minutes=t)
            qps=max(1.0,120+40*math.sin(2*math.pi*t/1440)+15*math.sin(2*math.pi*t/120)+random.gauss(0,5))
            cpu=min(1.0,max(0.0,qps/300+random.gauss(0,0.03)))
            mem=min(1.0,max(0.0,0.45+0.2*math.sin(2*math.pi*t/1440+1.3)+random.gauss(0,0.02)))
            latency=max(10,30+qps*0.3+random.gauss(0,8)); replicas=max(1, round(qps/80))
            split='train' if t<int(n*0.7) else ('val' if t<int(n*0.85) else 'test')
            w.writerow([ts.isoformat(),'synthetic',cpu,cpu,mem,qps,latency,replicas,ts.hour,ts.weekday(),0,split])


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--source', choices=['synthetic','bytedance','alibaba','azure','worldcup98'], default='synthetic')
    ap.add_argument('--input', help='path to raw dataset file')
    ap.add_argument('--output', required=True)
    args=ap.parse_args()

    if args.source=='synthetic':
        build_synthetic(args.output)
    elif args.source=='bytedance':
        parse_bytedance_cloudtimeseries(args.input, args.output)
    elif args.source=='alibaba':
        parse_alibaba_cluster_trace(args.input, args.output)
    elif args.source=='azure':
        parse_azure_vm(args.input, args.output)
    elif args.source=='worldcup98':
        parse_worldcup98(args.input, args.output)
    print(f'Wrote unified dataset to {args.output}')

if __name__=='__main__':
    main()
