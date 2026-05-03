import unittest
import tempfile
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'src'

class E2ESmoke(unittest.TestCase):
    def test_train_infer_forecast_flow(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d)
            data=d/'unified.csv'
            model_dir=d/'model'
            pred=d/'pred.csv'
            cfg=d/'forecast.json'
            out=d/'table5.csv'

            subprocess.run(['python', str(SRC/'build_dataset.py'), '--source','synthetic','--output',str(data)], check=True)
            subprocess.run(['python', str(SRC/'chronos_templates'/'train_chronos2.py'), '--train_csv',str(data),'--val_csv',str(data),'--output_dir',str(model_dir)], check=True)
            subprocess.run(['python', str(SRC/'chronos_templates'/'infer_chronos2.py'), '--model_dir',str(model_dir),'--test_csv',str(data),'--output_csv',str(pred)], check=True)

            cfg.write_text('{"data_path":"'+str(data)+'","target_col":"target","predictions_csv":"'+str(pred)+'","models":["chronos2_finetuned"],"output_csv":"'+str(out)+'"}')
            subprocess.run(['python', str(SRC/'run_forecast.py'),'--config',str(cfg)], check=True)
            self.assertTrue(out.exists())

if __name__ == '__main__':
    unittest.main()
