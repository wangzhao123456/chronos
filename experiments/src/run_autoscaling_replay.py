#!/usr/bin/env python3
from __future__ import annotations
import argparse, csv, math, random
from common import load_config, write_csv

def mean(a): return sum(a)/len(a) if a else 0.0
def q95(a): return sorted(a)[int(0.95*(len(a)-1))] if a else 0.0

def simulate(qps, policy_cfg):
    policy=policy_cfg['name']
    target=policy_cfg.get('target',0.6)
    cooldown=policy_cfg.get('cooldown',2)
    replicas=policy_cfg.get('init_replicas',2)
    min_r=policy_cfg.get('min_replicas',1)
    max_r=policy_cfg.get('max_replicas',50)
    last=-999; lat=[]; err=[]; reps=[]; scales=0
    for t,load in enumerate(qps):
        cpu=min(1.5, load/(max(replicas,1)*policy_cfg.get('capacity_per_pod',120)))
        p90=cpu*policy_cfg.get('p90_factor',1.15); p50=cpu*policy_cfg.get('p50_factor',0.95)
        new=replicas
        if policy=='static':
            new=replicas
        elif policy in ('default_hpa','lstm_hpa','gru_hpa','chronos2_zeroshot_hpa'):
            if cpu>target: new=math.ceil(replicas*cpu/target)
            elif cpu<target*0.6: new=max(min_r,replicas-1)
        elif policy=='chronos_scaler':
            if p90>target: new=math.ceil(replicas*p90/target)
            elif p50<target*0.6 and t-last>=cooldown: new=max(min_r,replicas-1)
        if new!=replicas: scales+=1; last=t
        replicas=max(min_r,min(max_r,new)); reps.append(replicas)
        ov=max(0,cpu-target); lat.append(policy_cfg.get('base_latency',80)+policy_cfg.get('latency_gain',200)*ov+random.gauss(0,3)); err.append(max(0,ov-0.2)*0.1)
    return {'Avg Latency':mean(lat),'P95 Latency':q95(lat),'Error Rate':mean(err),'Avg Replicas':mean(reps),'Scaling Times':scales}

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--config',required=True); args=ap.parse_args(); cfg=load_config(args.config)
    qps=[float(r[cfg.get('qps_col','qps')]) for r in csv.DictReader(open(cfg['data_path'],encoding='utf-8')) if r.get('split','test')=='test']
    rows=[]
    for p in cfg['policies']:
        m=simulate(qps,p); m['policy']=p['name']; rows.append(m)
    write_csv(cfg['output_csv'], ['policy','Avg Latency','P95 Latency','Error Rate','Avg Replicas','Scaling Times'], rows)
    print(f"Wrote {cfg['output_csv']}")

if __name__=='__main__': main()
