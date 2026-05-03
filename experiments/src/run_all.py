#!/usr/bin/env python3
"""One-command runnable pipeline for ChronosScaler experiments."""
from __future__ import annotations
import argparse, json, subprocess, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'src'
CFG = ROOT / 'configs'
DATA = ROOT / 'data'
RES = ROOT / 'results' / 'tables'


def run(cmd):
    print('+', ' '.join(cmd))
    subprocess.run(cmd, check=True)


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--workdir', default=None, help='optional isolated workspace dir')
    args=ap.parse_args()

    if args.workdir:
        base=Path(args.workdir); base.mkdir(parents=True, exist_ok=True)
    else:
        base=ROOT

    data=base/'data'/'bytedance_paas_cpu.csv'
    model=base/'artifacts'/'chronos_baseline'
    pred=base/'results'/'chronos_predictions.csv'
    table5=base/'results'/'tables'/'table5_forecast.csv'
    table6=base/'results'/'tables'/'table6_autoscaling.csv'
    table7=base/'results'/'tables'/'table7_ablation.csv'
    sweep=base/'results'/'tables'/'autoscaling_sweep.csv'
    for p in [data.parent, model, pred.parent, table5.parent]:
        p.mkdir(parents=True, exist_ok=True)

    run(['python', str(SRC/'build_dataset.py'), '--source','synthetic','--output',str(data)])
    run(['python', str(SRC/'chronos_templates'/'train_chronos2.py'), '--train_csv',str(data), '--val_csv',str(data), '--output_dir',str(model)])
    run(['python', str(SRC/'chronos_templates'/'infer_chronos2.py'), '--model_dir',str(model), '--test_csv',str(data), '--output_csv',str(pred), '--model_name','chronos2_finetuned'])

    forecast_cfg=base/'forecast.json'
    forecast_cfg.write_text(json.dumps({
        'data_path': str(data), 'target_col':'target', 'predictions_csv': str(pred),
        'models':['arima','lstm','gru','patchtst','chronos2_zeroshot','chronos2_finetuned'],
        'output_csv': str(table5)
    }))
    run(['python', str(SRC/'run_forecast.py'), '--config', str(forecast_cfg)])

    autoscaling_cfg=base/'autoscaling.json'
    autoscaling_cfg.write_text(json.dumps({
        'data_path': str(data), 'qps_col':'qps',
        'policies':[
            {'name':'static','init_replicas':3}, {'name':'default_hpa','target':0.6},
            {'name':'lstm_hpa','target':0.6}, {'name':'gru_hpa','target':0.6},
            {'name':'chronos2_zeroshot_hpa','target':0.6}, {'name':'chronos_scaler','target':0.6,'cooldown':3,'p90_factor':1.15,'p50_factor':0.95}
        ],
        'output_csv': str(table6)
    }))
    run(['python', str(SRC/'run_autoscaling_replay.py'), '--config', str(autoscaling_cfg)])

    ablation_cfg=base/'ablation.json'
    ablation_cfg.write_text(json.dumps({
        'runs':[{'name':'baseline','finetune':'peft','inputs':'multivariate+covariates','policy':'p90+cooldown','metric_csv':str(table5),'objective':'MAE'}],
        'output_csv': str(table7)
    }))
    run(['python', str(SRC/'run_ablation_grid.py'), '--config', str(ablation_cfg)])
    run(['python', str(SRC/'sweep_autoscaling.py'), '--data_path', str(data), '--output_csv', str(sweep)])
    print(f'All done. Results at: {table5}, {table6}, {table7}, {sweep}')


if __name__=='__main__':
    main()
