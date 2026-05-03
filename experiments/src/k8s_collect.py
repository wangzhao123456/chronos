#!/usr/bin/env python3
from __future__ import annotations
import argparse, csv, json, subprocess, time
from pathlib import Path


def kubectl_json(args: list[str]):
    p = subprocess.run(['kubectl'] + args + ['-o', 'json'], capture_output=True, text=True, check=True)
    return json.loads(p.stdout)


def collect_pod_replicas(namespace: str, deployment: str) -> int:
    j = kubectl_json(['-n', namespace, 'get', 'deploy', deployment])
    return int(j.get('status', {}).get('replicas', 0) or 0)


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--namespace', required=True)
    ap.add_argument('--deployment', required=True)
    ap.add_argument('--output_csv', required=True)
    ap.add_argument('--duration_sec', type=int, default=300)
    ap.add_argument('--step_sec', type=int, default=15)
    args=ap.parse_args()

    out=Path(args.output_csv); out.parent.mkdir(parents=True, exist_ok=True)
    end=time.time()+args.duration_sec
    with open(out,'w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f, fieldnames=['ts','replicas'])
        w.writeheader()
        while time.time()<end:
            ts=int(time.time())
            replicas=collect_pod_replicas(args.namespace,args.deployment)
            w.writerow({'ts':ts,'replicas':replicas})
            f.flush()
            time.sleep(args.step_sec)

if __name__=='__main__':
    main()
