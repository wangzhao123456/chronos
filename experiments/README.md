# ChronosScaler Experiments (Directly Runnable)

## Quick one-command run

```bash
python experiments/src/run_all.py
```

This will automatically run:
1. synthetic unified dataset build
2. runnable Chronos baseline train/infer
3. forecast benchmark table (table5)
4. autoscaling replay table (table6)
5. ablation summary table (table7)

## Optional isolated workspace

```bash
python experiments/src/run_all.py --workdir /tmp/chronos_run
```

## Manual steps (if needed)

```bash
python experiments/src/build_dataset.py --source bytedance --input /path/to/bytedance.csv --output experiments/data/bytedance_unified.csv
python experiments/src/chronos_templates/train_chronos2.py --train_csv experiments/data/bytedance_unified.csv --val_csv experiments/data/bytedance_unified.csv --output_dir experiments/artifacts/chronos_baseline
python experiments/src/chronos_templates/infer_chronos2.py --model_dir experiments/artifacts/chronos_baseline --test_csv experiments/data/bytedance_unified.csv --output_csv experiments/results/chronos_predictions.csv
python experiments/src/run_forecast.py --config experiments/configs/forecast/bytedance_paas_cpu.json
python experiments/src/run_autoscaling_replay.py --config experiments/configs/autoscaling/worldcup_chronos.json
python experiments/src/run_ablation_grid.py --config experiments/configs/ablation/grid.json
```


## 6) Autoscaling parameter sweep

```bash
python experiments/src/sweep_autoscaling.py --data_path experiments/data/bytedance_paas_cpu.csv --output_csv experiments/results/tables/autoscaling_sweep.csv
```
