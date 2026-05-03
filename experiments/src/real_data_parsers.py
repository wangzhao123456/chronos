#!/usr/bin/env python3
from __future__ import annotations
import csv, datetime, gzip
from pathlib import Path

UNIFIED_FIELDS = ['timestamp','series_id','target','cpu','mem','qps','latency','replicas','hour','weekday','is_holiday','split']

def _to_iso(ts: str) -> str:
    try:
        return datetime.datetime.utcfromtimestamp(float(ts)).isoformat()
    except Exception:
        return ts

def _write_rows(rows, out_csv: str):
    out = Path(out_csv); out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=UNIFIED_FIELDS); w.writeheader(); w.writerows(rows)

def _add_time_features(row):
    dt = datetime.datetime.fromisoformat(row['timestamp'])
    row['hour'], row['weekday'], row['is_holiday'] = dt.hour, dt.weekday(), 0
    return row

def _split(rows, train=0.7, val=0.15):
    n = len(rows)
    for i, r in enumerate(rows):
        r['split'] = 'train' if i < int(n*train) else ('val' if i < int(n*(train+val)) else 'test')
    return rows

def parse_bytedance_cloudtimeseries(input_csv: str, out_csv: str, series_id='bytedance', target_col='cpu'):
    rows=[]
    with open(input_csv, encoding='utf-8') as f:
        for r in csv.DictReader(f):
            row={'timestamp': _to_iso(r.get('timestamp') or r.get('ts') or r.get('time')), 'series_id': r.get('series_id', series_id),
                 'cpu': float(r.get('cpu', r.get('CPU', 0)) or 0), 'mem': float(r.get('mem', r.get('memory', 0)) or 0),
                 'qps': float(r.get('qps', r.get('request_count', 0)) or 0), 'latency': float(r.get('latency', r.get('rt', 0)) or 0),
                 'replicas': int(float(r.get('replicas', 1) or 1))}
            row['target']=row.get(target_col,row['cpu']); rows.append(_add_time_features(row))
    _write_rows(_split(rows), out_csv)

def parse_worldcup98(input_log: str, out_csv: str, interval_sec=60, series_id='worldcup98'):
    buckets={}; opener = gzip.open if input_log.endswith('.gz') else open
    with opener(input_log, 'rt', encoding='latin-1', errors='ignore') as f:
        for line in f:
            parts=line.strip().split()
            if len(parts)<4: continue
            try: ts=int(parts[3])
            except Exception: continue
            b=ts-(ts%interval_sec); buckets[b]=buckets.get(b,0)+1
    rows=[]
    for ts,count in sorted(buckets.items()):
        row={'timestamp':datetime.datetime.utcfromtimestamp(ts).isoformat(),'series_id':series_id,'cpu':0.0,'mem':0.0,'qps':float(count/interval_sec),'latency':0.0,'replicas':1,'target':float(count/interval_sec)}
        rows.append(_add_time_features(row))
    _write_rows(_split(rows), out_csv)

def parse_azure_vm(input_csv: str, out_csv: str, series_col='vmid', cpu_col='cpu', ts_col='timestamp'):
    rows=[]
    with open(input_csv, encoding='utf-8') as f:
        for r in csv.DictReader(f):
            cpu=float(r.get(cpu_col,0) or 0)
            row={'timestamp':_to_iso(r.get(ts_col,'')), 'series_id':r.get(series_col,'azure_vm'), 'cpu':cpu,'mem':0.0,'qps':0.0,'latency':0.0,'replicas':1,'target':cpu}
            rows.append(_add_time_features(row))
    _write_rows(_split(rows), out_csv)

def parse_alibaba_cluster_trace(input_csv: str, out_csv: str):
    rows=[]
    with open(input_csv, encoding='utf-8') as f:
        for r in csv.DictReader(f):
            cpu=float(r.get('cpu_utilization', r.get('cpu', 0)) or 0); qps=float(r.get('qps', r.get('request_rate', 0)) or 0)
            row={'timestamp':_to_iso(r.get('timestamp', r.get('time', ''))), 'series_id':r.get('service', 'alibaba'), 'cpu':cpu,'mem':float(r.get('mem',0) or 0),'qps':qps,'latency':float(r.get('latency',0) or 0),'replicas':int(float(r.get('replicas',1) or 1)),'target':cpu if cpu>0 else qps}
            rows.append(_add_time_features(row))
    _write_rows(_split(rows), out_csv)
